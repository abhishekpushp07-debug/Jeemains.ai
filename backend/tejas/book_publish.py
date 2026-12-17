import asyncio, copy, json, re, time
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool
from .db import db, sets, files, now, audit
from .canonical import database_now
from .book_models import BookMock, MockRules
from .book_store import identity, normalized, save_mock, pages_for, mocks_for, fence, renew, digest, principal
from .book_reader import infer_rules, extra_subjects
from .book_pdf import inspect_many
from .book_cutter import CUT_VERSION
from .book_cuts import cut_mock, cut_summary, SECONDS, SHOWN, slot
from .book_replace import swap_in
from .png_small import shrink_many
from .step_guard import beat
from .content import valid_rules, question_issues, publish_validated
from .exam_profile import mcq_only, MCQ_ONLY_REASON, key_reason
from . import syllabus as SY
DEFAULT_NOTE='Default time and marks'   # rules from the mock type, not the PDF (the chapter rates apply only to these)
from .chapter_reader import book_subjects, match_subject, syllabus_subject, resolve_subject, bookmark_title
from .picture_proof import checked, unproven, remember
from tejas_storage import put_object, configured, inner
from tejas_core import without_source, printed_address
from .chapter_name import own_chapters


HARD=('missing or conflicting supplied key','incomplete options or key','unsupported exact-integer key','response type is unresolved','original key region required','NEET UG is MCQ only','NEET UG answer keys are A, B, C or D')
SOURCE=re.compile(r'(?im)^[ \t]*Source[ \t]*:[ \t]*(\S[^\n]{0,80}?)[ \t]*$')


def printed_sources(rows):
    """'Source: AITS Mock 04 / Q68' lines printed in these regions, spacing and case ignored."""
    return {re.sub(r'\s+',' ',m).strip().upper() for _,r in rows for m in SOURCE.findall(r.text)}


def overlap(a,b):
    return min(a[2],b[2])-max(a[0],b[0])>.001 and min(a[3],b[3])-max(a[1],b[1])>.001


def question_identity(r):return (normalized(r.subject),normalized(r.section or r.subject),r.number)


def name_subjects(relevant):
    """A paper that prints no subject on its question pages names it where its own solutions or keys are headed, and its extra
    questions' subjects in its instructions. Those name the question (and passage) regions that have none, in this pass only.
    Returns the page numbers whose every question region is now named."""
    named={}
    for _,r in relevant:
        if r.role in ('key','solution') and r.number and r.subject:named.setdefault(r.number,set()).add(r.subject)
    asked={r.number for _,r in relevant if r.role=='question' and r.number}
    extra=extra_subjects('\n'.join(r.text for _,r in relevant if r.role=='instructions'),asked)
    pick=lambda n:extra.get(n) or (next(iter(named[n])) if len(named.get(n,()))==1 else '')
    filled,left=set(),set()
    for p,r in relevant:
        if r.role=='question' and not r.subject and r.number:
            s=pick(r.number)
            if s:r.subject=r.section=s;filled.add(p.number)
            else:left.add(p.number)
        elif r.role=='shared' and not r.subject and r.shared_for and len(found:={pick(n) for n in r.shared_for})==1 and '' not in found:
            r.subject=r.section=found.pop()
    return filled-left


async def chapter_context(book, pages):
    """What the pages say about each chapter (number, title, subject), plus the book's single subject if it names one."""
    info,found={},set()
    for p in pages:
        for label,record in (p.context.get('chapter_info') or {}).items():
            current=info.setdefault(normalized(label),{})
            for k,v in record.items():
                if v and not current.get(k):current[k]=v
        found|=set(p.context.get('book_subjects') or [])
    pl=book.payload;dest=pl.get('destination') or {}
    allowed=(await db.tejas_catalog_exams.find_one({'_id':dest.get('exam_slug')},{'_id':0,'subjects':1}) or {}).get('subjects') or []
    named={s for s in found|book_subjects(pl.get('title',''))|book_subjects(pl.get('filename','')) if match_subject(s,allowed)}
    return {'info':info,'allowed':allowed,'book':next(iter(named)) if len(named)==1 else '','marks':pl.get('bookmarks') or []}


def chapter_record(book, mock, label, relevant, ctx, order):
    record=ctx['info'].get(label,{});override=(book.payload.get('chapter_overrides') or {}).get(label,{})
    pages=sorted({p.number for p,r in relevant if r.role=='question'}) or sorted({p.number for p,_ in relevant})
    title=override.get('title') or record.get('title') or bookmark_title(ctx['marks'],pages[0] if pages else 0) or mock.label
    marked=book.payload.get('plan_source')=='owner'
    subject,source=resolve_subject([(override.get('subject'),'you'),(record.get('subject') if marked else '','you'),(book.payload.get('subject'),'upload'),(record.get('subject'),'pdf'),(ctx['book'],'book'),(syllabus_subject(title),'name')],ctx['allowed'])
    return {'number':record.get('number') or order,'title':title[:120],'subject':subject,'subject_from':source,'start_page':pages[0] if pages else None}


async def type_defaults(book):
    """Time and marks of the mock type this PDF was uploaded to. An older upload that did not carry them reads its mock type."""
    dest=book.payload.get('destination') or {}
    if dest.get('defaults') or not dest.get('section_id'):return dest.get('defaults')
    from .structure import sections, default_rules
    s=await sections.find_one({'_id':dest['section_id']},{'_id':0,'defaults':1,'kind':1}) or {}
    return s.get('defaults') or default_rules(dest.get('exam_key'),s.get('kind') or ('chapters' if dest.get('layout')=='chapters' else 'mocks'))


async def rebuild(book, token, source=None):
    """Rebuilds every unpublished mock from its pages. True while questions are still being cut: the caller runs again."""
    engine=bool(source and book.payload.get('cut_engine'));cutting=False;deadline=time.monotonic()+SECONDS
    pages=await pages_for(book); known={normalized(m.label):m for m in await mocks_for(book)}
    chapters=await chapter_context(book,pages) if book.payload.get('chapters') else None
    defaults=await type_defaults(book)
    labels=list(dict.fromkeys(normalized(r.mock) for p in pages for r in p.regions if r.mock and r.role not in ('ignore','instructions')))
    by_label={}
    for p in pages:
        for r in p.regions:
            if r.mock and r.role!='ignore':by_label.setdefault(normalized(r.mock),[]).append((p,r))
    unknown=[p.number for p in pages if p.classification=='unresolved' or (p.issues and not any(r.mock for r in p.regions))]
    spans={}
    for p in pages:
        for r in p.regions:
            if r.mock and r.role!='ignore':
                key=normalized(r.mock);bounds=spans.setdefault(key,[p.number,p.number]);bounds[1]=p.number
    affected={}
    for number in unknown:
        containing={label for label,(first,last) in spans.items() if first<=number<=last}
        if not containing:
            before=[p for p in pages if p.number<number and any(r.mock for r in p.regions)]
            after=[p for p in pages if p.number>number and any(r.mock for r in p.regions)]
            neighbours=(before[-1:] if before else [])+(after[:1] if after else [])
            containing={normalized(r.mock) for p in neighbours for r in p.regions if r.mock}
        affected[number]=containing
    for order,label in enumerate(labels,1):
        relevant=by_label[label]
        mock=known.get(label) or BookMock(id=identity(book.id,label),book_id=book.id,label=relevant[0][1].mock,order=order)
        if mock.published_generation==mock.generation:continue
        mock.order=order;issues=[];question_groups={};key_groups={};solution_groups={};targets={}
        local_unknown=[number for number,affected_labels in affected.items() if label in affected_labels]
        if local_unknown:issues.append('Unmapped pages in or beside this mock’s source ranges need review: '+', '.join(map(str,local_unknown[:30])))
        printed=[]
        named_pages=name_subjects(relevant)
        for p,r in relevant:
            if p.issues:issues.extend(f'Page {p.number}: {x}' for x in p.issues if not (p.number in named_pages and x=='Subject/section identity needs confirmation.'))
            if r.role=='instructions':continue
            if not r.checked:issues.append(f'Page {p.number}, Q{r.number}: source region needs review.')
            if r.role in ('question','key','solution') and (not r.number or (r.role=='question' and not r.subject)):issues.append(f'Page {p.number}: subject and printed question number are required.')
            if not r.complete:issues.append(f'Page {p.number}, Q{r.number}: unresolved continuation.')
            if r.role=='shared':
                if not r.shared_for:issues.append(f'Page {p.number}: shared passage must name its printed questions.')
                if r.answer or re.search(r'(?im)^\s*(?:answer|ans\.|solution|correct option)\s*[:=]',r.text) or any(other.role in ('key','solution') and overlap(r.rect,other.rect) for other in p.regions):
                    issues.append(f'Page {p.number}: shared passage exposes a key or solution.')
                continue
            if r.role!='question':
                printed.append((p,r));continue
            question_groups.setdefault(question_identity(r),[]).append((p,r))
            if r.role=='question':
                for other in p.regions:
                    if other is not r and other.role in ('key','solution','question') and overlap(r.rect,other.rect):
                        issues.append(f'Page {p.number}, Q{r.number}: question overlaps another question, key or solution.')
                # Printed keys sit at the start of a line; 'oxalate solution: white ppt' is chemistry, not a leaked answer.
                if r.answer or re.search(r'(?im)^\s*(?:answer|ans\.|solution|correct option)\s*[:=]',r.text):
                    issues.append(f'Page {p.number}, Q{r.number}: answer or solution visible in question region.')
        by_number={}
        for key in question_groups:by_number.setdefault(key[2],[]).append(key)
        for p,r in printed:
            # Keys and solutions printed by question number alone bind to the one question carrying that number.
            ident=question_identity(r)
            if ident not in question_groups and len(by_number.get(r.number,[]))==1:ident=by_number[r.number][0]
            (key_groups if r.role=='key' else solution_groups).setdefault(ident,[]).append((p,r))
        instructions=[(p,r) for p,r in relevant if r.role=='instructions']
        # A book that itself promises worked solutions never drops them silently; the owner decides per question in Fix.
        promised=bool(re.search(r'\b(?:worked|detailed)\s+solutions?\s+(?:follow|provided|included|for\s+(?:all|every))','\n'.join(r.text for _,r in instructions),re.I))
        if not mock.rules:
            inferred=infer_rules('\n'.join(r.text for _,r in instructions))
            if inferred:
                inferred['source_pages']=sorted({p.number for p,_ in instructions})[:30]
                if not solution_groups and any(re.search(r'\bquestions\s+only\b',p.text,re.I) for p,_ in relevant):inferred['solution_policy']='key_only'
                mock.rules=MockRules.model_validate(inferred).model_dump()
            elif question_groups and defaults and not (not book.payload.get('chapters') and re.search(r'\b(?:bonus|extra)\s+questions?\b','\n'.join(r.text for _,r in instructions),re.I)):
                # Nothing printed: the mock type's own time and marks apply, as the owner set them. Printed bonus / extra questions
                # that could not be read are confirmed by the owner instead of being replaced by them.
                d=defaults;nums=[k[2] for k in question_groups]
                mock.rules=MockRules.model_validate({'exam':'Custom','minutes':d['minutes'],'expected_questions':len(question_groups),'correct':d['correct'],'wrong':d['wrong'],
                    'mechanic':'all_compulsory','numbering':'per_section' if len(set(nums))<len(nums) else 'continuous','first_number':max(1,min(nums)),
                    'solution_policy':'mixed','source_pages':[relevant[0][0].number],'note':DEFAULT_NOTE+' of this mock type; the PDF prints none.'}).model_dump()
        if mock.rules and mock.rules.get('note','').startswith(DEFAULT_NOTE) and question_groups:
            nums=[k[2] for k in question_groups]
            mock.rules.update(expected_questions=len(nums),numbering='per_section' if len(set(nums))<len(nums) else 'continuous',first_number=max(1,min(nums)))
        # Asked only when the paper has questions and neither the PDF nor its mock type gives the time and marks.
        if not mock.rules and question_groups:issues.append('Confirm printed examination rules, count, duration, marking and solution coverage.')
        if mock.rules and book.payload.get('destination'):
            from .structure import rule_exam
            mock.rules['exam']=rule_exam(book.payload['destination'])
        rules=mock.rules
        if rules:
            if rules.get('unsupported') or rules['mechanic']=='unsupported':issues.append('Printed test mechanics are unsupported; this mock cannot publish.')
            if rules['mechanic']=='bitsat_bonus':
                if rules['exam']!='BITSAT' or rules['bonus_count']!=12 or rules['expected_questions']<=12:issues.append('Only the existing 12-question BITSAT bonus mechanic is supported.')
            elif rules['bonus_count']:issues.append('Bonus questions require the supported BITSAT bonus mechanic.')
            raw_instructions='\n'.join(r.text for _,r in instructions)
            if re.search(r'\b(?:worked|detailed)\s+solutions?\s+(?:follow|provided|included|for\s+(?:all|every))',raw_instructions,re.I) and rules.get('solution_policy')!='original_expected':
                issues.append('Printed instructions promise original worked solutions. Failed capture cannot be relabelled key-only.')
            # '75 questions: 25 Mathematics, 25 Physics…' prints a per-subject count after the colon, not the paper's total.
            declared_counts={int(n) for n in re.findall(r'(?:total\s+(?:number\s+of\s+)?questions|questions)\s*[:=]\s*(\d+)\b(?!\s*(?:physics|chemistry|math\w*|biology|botany|zoology|english|logical|single|multiple|numerical|integer|mcqs?)\b)',raw_instructions,re.I)}
            if declared_counts and declared_counts!={rules['expected_questions']}:
                issues.append('Printed question count conflicts with the proposed count; a missing source question cannot be waived.')
            section_ids=[(normalized(s['subject']),normalized(s['section'])) for s in rules.get('section_scoring',[])]
            if len(section_ids)!=len(set(section_ids)) or any(key not in {k[:2] for k in question_groups} for key in section_ids):
                issues.append('Section marking has duplicate or unmapped section identities.')
            checked_text=re.sub(r'\boptional\s+bonus\b','bonus',raw_instructions,flags=re.I) if rules['mechanic']=='bitsat_bonus' else raw_instructions
            if chapters is not None:checked_text=re.sub(r'\boptional\s+(?:enrichment\s+)?(?:practice|reading|exercise)\b','practice',checked_text,flags=re.I)
            if re.search(r'\b(optional|attempt\s+any|round(?:ed|ing)|decimal|multiple\s+correct)\b',checked_text,re.I):
                issues.append('Printed optional/rounding/multiple-answer instructions cannot be converted to attempt-all or exact integers.')
            if len(question_groups)!=rules['expected_questions']:issues.append(f'Printed count {rules["expected_questions"]}; detected {len(question_groups)} distinct questions.')
            groups={}
            for key in question_groups:groups.setdefault(key[:2] if rules['numbering']=='per_section' else ('all',),[]).append(key[2])
            for nums in groups.values():
                if sorted(nums)!=list(range(rules['first_number'],rules['first_number']+len(nums))):issues.append('Unexplained missing or duplicate printed question numbers.')
        for p,r in relevant:
            if r.role=='shared' and any((normalized(r.subject),normalized(r.section or r.subject),n) not in question_groups for n in r.shared_for):
                issues.append(f'Page {p.number}: shared passage references a missing question.')
        questions=[]
        for position,(key,entries) in enumerate(question_groups.items(),1):
            first=entries[0][1];keys=key_groups.get(key,[]);solutions=solution_groups.get(key,[])
            if sum(not r.continuation for _,r in entries)!=1:issues.append(f'{first.subject} Q{first.number}: duplicate question or missing starting region.')
            if solutions and sum(not r.continuation for _,r in solutions)!=1:issues.append(f'{first.subject} Q{first.number}: ambiguous worked-solution start/continuations.')
            asked,solved=printed_sources(entries),printed_sources(solutions)
            if asked and solved and not asked&solved:
                # The question and its worked solution both print where they come from: they must say the same, or the solution is someone else's.
                issues.append(f'{first.subject} Q{first.number}: solution kisi aur sawaal ka lagta hai. Sawaal par "Source: {sorted(asked)[0]}" chhapa hai, solution par "Source: {sorted(solved)[0]}".')
            answers={r.answer.strip() for _,r in keys+solutions if r.answer.strip()}
            answer=next(iter(answers)) if len(answers)==1 else ''
            if not answer:issues.append(f'{first.subject} Q{first.number}: missing or conflicting supplied key.')
            labels_for_options=list(dict.fromkeys(x for _,r in entries for x in r.option_labels))
            typed={x:t for _,r in entries for x,t in r.option_texts.items() if x in labels_for_options and t}
            kind=first.response_type if first.response_type!='unresolved' or len(labels_for_options)<2 else 'mcq'
            neet=mcq_only(rules.get('exam'))
            # NEET prints options (1)–(4): they are A–D (Phase 26 MCQ rule); the printed labels stay for the cutter.
            digits=neet and labels_for_options==['1','2','3','4']
            if digits:
                letter=dict(zip('1234','ABCD'));labels_for_options=list('ABCD');typed={letter[x]:t for x,t in typed.items()};answer=letter.get(answer,answer)
                if kind=='integer' and answer in labels_for_options:kind='mcq'
            if neet and kind=='unresolved' and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',answer):kind='integer'   # no options and a number for its key: a numerical row
            if kind=='unresolved':issues.append(f'{first.subject} Q{first.number}: response type is unresolved.')
            if neet and kind=='integer':issues.append(f'{first.subject} Q{first.number}: {MCQ_ONLY_REASON}')
            elif neet and kind=='mcq' and answer and answer not in ('A','B','C','D'):issues.append(f'{first.subject} Q{first.number}: {key_reason(answer)}')
            elif kind=='mcq' and (len(labels_for_options)<2 or answer not in labels_for_options):issues.append(f'{first.subject} Q{first.number}: incomplete options or key does not match printed labels.')
            if kind=='integer' and not neet and not re.fullmatch(r'[+-]?\d{1,20}',answer):issues.append(f'{first.subject} Q{first.number}: unsupported exact-integer key.')
            coverage_key=f'{first.subject}|{first.section or first.subject}|{first.number}'
            source_expects=coverage_key in mock.original_solution_identities or bool(solutions)
            if solutions and coverage_key not in mock.original_solution_identities:mock.original_solution_identities.append(coverage_key)
            # An answer key is enough; a worked solution is optional unless this book printed one for the question.
            no_solution=not source_expects and ((bool(keys) and not promised and not solution_groups) or rules.get('solution_policy')=='key_only' or (rules.get('solution_policy')=='mixed' and coverage_key in rules.get('key_only',[])))
            if not solutions and not no_solution:issues.append(f'{first.subject} Q{first.number}: original solution expected but not captured; attach its regions.')
            if not solutions and not keys:issues.append(f'{first.subject} Q{first.number}: original key region required.')
            shared=[(p,r) for p,r in relevant if r.role=='shared' and normalized(r.subject)==key[0] and normalized(r.section or r.subject)==key[1] and key[2] in r.shared_for]
            qid=identity(mock.id,mock.generation,*key)
            targets[qid]=[(p.number,r.rect,bool(r.option_labels)) for p,r in shared+entries]
            questions.append({'id':qid,'number':position,'original_number':first.number,'subject':first.subject,'section':first.section or first.subject,
                'type':kind,'answer':answer,'options':{x:'Original option '+x for x in labels_for_options},**({'printed_labels':list('1234')} if digits else {}),**({'typed_options':typed} if typed and kind=='mcq' else {}),
                'text':'\n'.join(r.text for _,r in entries) or f'Original question {first.number}; image transcription unavailable.',
                'solution_kind':'supplied_worked' if solutions else 'answer_key_only',
                'solution':'Original book worked solution.' if solutions else f'Supplied answer key: {answer}. This book does not contain a worked solution.',
                'source_regions':{'question':[{'page':p.number,'rect':r.rect} for p,r in shared+entries],
                                  'solution':[{'page':p.number,'rect':r.rect} for p,r in solutions or keys],
                                  'key':[{'page':p.number,'rect':r.rect,'printed_answer':r.answer} for p,r in keys+solutions if r.answer]},
                'coverage_key':coverage_key})
        for orphan in (set(solution_groups)|set(key_groups))-set(question_groups):issues.append('Key/solution has no matching question: '+str(orphan))
        if engine:
            # Every question is cut into its question and its options. A mock arrives once all of its questions are cut.
            if not await cut_mock(book,mock,questions,targets,source,deadline,lambda:renew(book,token)):
                cutting=True;continue
            issues.extend(f"{q['subject']} Q{q['original_number']}: options saaf nahi kate. {q['cut']['reason']}" for q in questions if q['cut']['status']=='held')
            book.payload['cutter_version']=CUT_VERSION   # the cutter that cut this book's latest mocks (a later re-cut moves it)
        # Holds placed at publication time must survive the next rebuild; only an owner action clears them.
        if mock.missed_release and not mock.release_override:issues.append('Missed scheduled release. Choose a new release decision; it will not launch late automatically.')
        if mock.publish_hold:issues.append(mock.publish_hold)
        confirmed=set(mock.confirmed)
        for q in questions:
            if q['coverage_key'] not in confirmed:continue
            # The owner checked this question by eye: the reader's warnings about it no longer hold the mock; a usable answer still does.
            n=q['original_number'];qp=[r['page'] for r in q['source_regions']['question']]
            own_pages={r['page'] for v in q['source_regions'].values() for r in v}|({max(qp)+1} if qp else set())
            def owned(x):
                m=re.match(r'Page (\d+)(?:, |: )Q(\d+)\b',x)
                return bool(m and int(m[2])==n and int(m[1]) in own_pages) or (x.startswith(f"{q['subject']} Q{n}:") and not any(h in x for h in HARD))
            issues=[x for x in issues if not owned(x)]
        if chapters is not None:
            mock.chapter=chapter_record(book,mock,label,relevant,chapters,order)
            if not mock.chapter['subject']:issues.append('Choose the subject for this chapter.')
            elif SY.chapters():   # NEET: the pack's chapter (subject + name; aliases map), its number for Class 11 / 12; else held with the closest names
                hit=SY.resolve(mock.chapter['title'],mock.chapter['subject'])
                if hit:mock.chapter.update(title=hit['name'],number=hit['number'],syllabus=hit['key'])
                else:issues.append(SY.held_reason(mock.chapter['title'],mock.chapter['subject']))
                # Phase 28 / 36: a chapter without a printed time takes the rates a question (P 1.4 / C 1.0 / B 0.8 / Z 0.8), not the type's flat 60
                if hit and mock.rules and mock.rules.get('note','').startswith(DEFAULT_NOTE):
                    from .chapter_time import chapter_minutes
                    from .choice import rates
                    mock.rules['minutes']=chapter_minutes(hit['subject'],len(questions),await rates()) or mock.rules['minutes']
        mock.pages={role:sorted({p.number for p,r in relevant if r.role==role}) for role in ('question','key','solution','instructions')}
        mock.questions=questions;mock.issues=list(dict.fromkeys(issues))[:500]
        mock.cut_summary=cut_summary(questions,set(mock.confirmed)) if engine else {}
        if not questions:mock.issues.append('No complete questions found.')
        mock.state='held' if mock.issues else 'ready';mock.revision+=1
        if mock.state=='held':mock.publish_requested=False
        if book.payload.get('release_at') and await database_now()>=book.payload['release_at'] and mock.state=='held':mock.missed_release=True
        await fence(book,token);await save_mock(mock)
    for label,mock in known.items():
        if label not in labels and mock.published_generation!=mock.generation:
            mock.state='held';mock.questions=[];mock.issues=['All mapped regions were removed. Restore the mock boundaries.'];await save_mock(mock)
    return cutting


async def shrink_new(book, pairs, again=()):
    """Pictures not saved yet are made smaller without changing a pixel. Each keeps the fingerprint of its original,
    so a picture that is already saved is neither shrunk nor sent again (unless it is one of `again`)."""
    todo=[]
    for crop,role in pairs:
        if crop.get('error') or not crop.get('image_bytes'):continue
        crop['raw_sha']=digest(crop['image_bytes']);todo.append((identity(book.id,crop['raw_sha'],role),crop))
    if not todo:return
    have=set(await files.distinct('id',{'id':{'$in':[fid for fid,_ in todo]}}))-set(again)
    new=[crop for fid,crop in todo if fid not in have]
    for crop,small in zip(new,await run_in_threadpool(shrink_many,[crop['image_bytes'] for crop in new])):crop['image_bytes']=small


async def crop_ref(book,mock,crop,region,role,again=None):
    if crop.get('error'):raise ValueError(f"Page {region['page']}: {crop['error']}")
    png=crop['image_bytes'];fid=identity(book.id,crop.get('raw_sha') or digest(png),role)
    redo=bool(again) and fid in again
    if redo:again.discard(fid)  # saved once more, once: a picture used twice in the mock is not sent twice
    known=await files.find_one({'id':fid},{'_id':1})
    if redo or not known:
        path=await run_in_threadpool(put_object,inner(f'books/{book.id}/crops/{fid}.png'),png,'image/png')
        held={'path':path,'sha256':digest(png),'size':len(png)}  # the size is what the picture proof compares with Supabase's own list
        if known:
            await files.update_one({'id':fid},{'$set':held})  # the record says what storage holds now
        else:
            try:
                await files.update_one({'id':fid},{'$setOnInsert':{'id':fid,'set_id':mock.set_id or identity(mock.id,mock.generation),
                    **held,'kind':'rendered_png','source_sha256':book.payload['sha256'],'source_mask':{'state':'cut'},  # cut with the printed address already hidden
                    'original_page':region['page'],'original_rect':region['rect'],'book_import_id':book.id,'created_at':now()}},upsert=True)
            except DuplicateKeyError:
                pass  # the same picture saved at the same moment by a sibling crop: one record is enough
    return {'file_id':fid,'page':region['page'],'rect':region['rect'],'prerendered':True}


async def proven(book, mock, raw, guard, questions):
    """Before a mock becomes a test: every picture of it is proven in storage, all in one store. A picture that is not there
    (or is not what was saved) is saved once more, then all are checked again. Still not proven: only this mock waits, as Draft."""
    target='supabase' if configured() else 'emergent'
    def alive():beat(book.id,'picture proof')
    await guard('renew')
    proof=await checked({'questions':questions},alive)
    if proof['bad'] and proof['store'] in (target,''):
        questions,_=await source_questions(book,mock,raw,guard,again=set(proof['bad']))
        proof=await checked({'questions':questions},alive)
    if not proof['ok']:raise unproven(proof)
    return questions,proof


async def source_questions(book, mock, raw, guard=None, strict=True, again=None):
    """The mock's questions with original page crops, exactly as students receive them. Not strict: incomplete questions are left out and listed.
    `again`: pictures (file ids) that are saved once more although their records exist."""
    rules=mock.rules;chapter=mock.chapter or {}
    wanted=[(q['id'],role,region) for q in mock.questions for role in ('question','solution') for region in q['source_regions'][role]]
    # mask: a question's printed address ('Source: AITS Mock 04 / Q68') is never in a picture students get (the Draft keeps it in its words).
    rendered=await run_in_threadpool(inspect_many,raw,[{'action':'crop','page':r['page'],'rect':r['rect'],'mask':'source'} for _,_,r in wanted],10,lambda:beat(book.id,'picture cut'))
    crops={}
    for (qid,role,_),crop in zip(wanted,rendered):crops.setdefault((qid,role),[]).append(crop)
    # New look: the question picture and one picture per option, all at the same zoom.
    parts=[(q['id'],part) for q in mock.questions if (q.get('cut') or {}).get('status') in SHOWN for part in q['cut']['parts']]
    painted=await run_in_threadpool(inspect_many,raw,[{'action':'piece','page':p['page'],'rect':p['rect'],'scale':2,'erase':p.get('erase',[])} for _,p in parts],20,lambda:beat(book.id,'picture cut')) if parts else []
    pieces={}
    for (qid,part),crop in zip(parts,painted):pieces.setdefault(qid,[]).append((part,crop))
    if guard:await guard('renew')
    await shrink_new(book,[(crop,role) for (_,role,_),crop in zip(wanted,rendered)]+[(crop,'piece') for crop in painted],again or ())
    if guard:await guard('renew')
    # Every picture of the mock is saved first, 8 at a time, so publishing waits for the slowest picture, not for all of them one by one.
    gate=asyncio.Semaphore(8)
    progress={'done':0,'total':0,'at':0.0}
    async def tell():
        # Super Admin sees "180/300 pictures saved" while a mock goes Live (its own small record, never the mock itself).
        progress['at']=time.time()
        await db.tejas_publish_progress.update_one({'_id':mock.id},{'$set':{'done':progress['done'],'total':progress['total'],'at':now()}},upsert=True)
    async def save(key,crop,region,role):
        async with gate:
            try:out=key,await crop_ref(book,mock,crop,region,role,again)
            except ValueError as exc:out=key,exc
        progress['done']+=1;beat(book.id,'picture saved')
        if progress['done']==progress['total'] or time.time()-progress['at']>=1.5:await tell()
        return out
    jobs=[]
    for q in mock.questions:
        for role in ('question','solution'):
            jobs+=[save((q['id'],role,n),crop,region,role) for n,(region,crop) in enumerate(zip(q['source_regions'][role],crops.get((q['id'],role),[])))]
        jobs+=[save((q['id'],'piece',n),crop,part,'piece') for n,(part,crop) in enumerate(pieces.get(q['id'],[]))]
    if guard:await guard('fence')
    progress['total']=len(jobs);await tell()
    tasks=[asyncio.ensure_future(j) for j in jobs]
    try:saved=dict(await asyncio.gather(*tasks))
    finally:
        await asyncio.gather(*tasks,return_exceptions=True)   # after a failed save its siblings end first, so none writes the count again
        await db.tejas_publish_progress.delete_one({'_id':mock.id})  # done or failed: never a stale count
    if guard:await guard('fence')
    def ref(key):
        r=saved[key]
        if isinstance(r,Exception):raise r
        return r
    questions,left=[],[]
    # A test of several chapters ('Organic Mix 1'): each question keeps the chapter printed under its address, for the analysis, Misfire and tags.
    mixed=own_chapters(mock.questions) if chapter else {}
    for original_q in mock.questions:
        q=copy.deepcopy(original_q);source=q.pop('source_regions');q.pop('coverage_key',None);q.pop('cut',None)
        # Where the question was printed from stays with the paper for the Super Admin (never in a student's pack); its words go on without that line.
        address=printed_address(q['text']);words=without_source(q['text'])
        if words.strip():q['text']=words
        if address:q['printed_source']=address
        q.update(render_mode='source',solution_number=q['number'],approved=True,issues=[],q_refs=[],s_refs=[],
            accessible_text=q['text'],solution_accessible_text=q['solution'],review_note='Source-mapping checks passed; supplied key preserved, not independently academically certified.',
            source_evidence={'book_sha256':book.payload['sha256'],'edition':book.payload.get('edition',''),'mock':mock.label,'regions':source},
            source_warning='Original page images preserve notation. A fully accessible transcription is not available.')
        for section in rules.get('section_scoring',[]):
            if normalized(section['subject'])==normalized(q['subject']) and normalized(section['section'])==normalized(q['section']):
                q['scoring']={k:section[k] for k in ('correct','wrong','skipped')}
        if rules['mechanic']=='bitsat_bonus':q['bonus']=q['number']>rules['expected_questions']-rules['bonus_count']
        if chapter:
            # A chapter test carries its chapter's subject; Exercise / Level headings stay as its sections.
            subject=chapter.get('subject') or 'General'
            q['section']=subject if normalized(q['section']) in ('questions',normalized(q['subject'])) else q['section']
            q['subject']=subject
            if q['id'] in mixed:q['topic']=mixed[q['id']]
        try:
            for role,key in (('question','q_refs'),('solution','s_refs')):
                q[key]+=[ref((q['id'],role,n)) for n in range(len(list(zip(source[role],crops.get((q['id'],role),[])))))]
            if q['id'] in pieces:
                refs=[ref((q['id'],'piece',n)) for n in range(len(pieces[q['id']]))]
                q['c_refs']=[{**r,'part':part['part'],'w':round(crop['width']/2,1),'h':round(crop['height']/2,1)} for r,(part,crop) in zip(refs,pieces[q['id']])]
            swap_in(q,(mock.replaced or {}).get(slot(original_q['coverage_key'])) or {})  # pictures the owner replaced in Fix
            errors=question_issues(q,rules['exam'])
        except ValueError as exc:
            if strict:raise
            errors=[str(exc)]
        if errors:
            if strict:raise ValueError('; '.join(errors))
            left.append({'number':original_q['original_number'],'subject':original_q['subject'],'reason':errors[0]});continue
        questions.append(q)
    if len(json.dumps(questions).encode())>5*1024*1024:raise ValueError('This mock exceeds the safe content budget.')
    return questions,left


def base_set(book, mock, questions, dest, suffix=''):
    """The test record students get; publishing adds its id, timing and place."""
    rules=mock.rules;chapter=mock.chapter or {}
    title=chapter.get('title') or mock.label if chapter else mock.label if dest else book.payload['title']+' · '+mock.label
    data={'book_series_title':book.payload['title'],'mock_number':mock.order,'title':title+suffix,
        'exam':dest['exam_key'] if dest else rules['exam'],'test_kind':'mock','full_length':True,'profile_mode':'practice','rules':valid_rules({'minutes':rules['minutes'],'correct':rules['correct'],'wrong':rules['wrong'],'skipped':0}),
        'questions':questions,'file_ids':sorted({r['file_id'] for q in questions for k in ('q_refs','s_refs','c_refs') for r in q.get(k,[])}),
        'status':'draft','version':0,'revision':1,'source':'Owner-uploaded '+book.payload['filename'],'attribution':'Original book source; owner-confirmed content-use rights.',
        'rights_upload':True,'rights_publish':True,'rights_report':True,'audience':'all','allowed_emails':[],'allowed_phones':[],'expires':'','created_at':now(),'created_by':book.owner_id}
    if chapter:
        kinds={q['solution_kind'] for q in questions}
        data.update(test_kind='chapter',full_length=False,chapter_subject=chapter.get('subject') or 'General',chapter_number=chapter.get('number') or mock.order,chapter_title=chapter.get('title') or mock.label)
        if len({q.get('topic') for q in questions if q.get('topic')})>1:data['chapter_mix']=True
        if len(kinds)==1:data['solution_kind']=kinds.pop()
    if rules['mechanic']=='bitsat_bonus':data['rules']['bonus_rule']='answer_all_main_then_lock'
    return data


async def missed_time(book,token,mock,series):
    """A mock the owner scheduled for a time, whose paper is still not made when that time has passed (it waited for storage or for its
    pictures), never opens late: it stays Draft without a time and says so on its row, until the owner chooses Live or a new time.
    Not this rule: an All India paper (its day has its own), a book-level release time, a time the owner let go on purpose (release now)."""
    if series or not mock.publish_requested or not mock.release_at or mock.release_override or await database_now()<mock.release_at:return False
    await fence(book,token)
    mock.missed_at=mock.release_at;mock.release_at=None;mock.publish_requested=False;await save_mock(mock)
    await audit(book.owner_id,'Book mock missed its time',mock.id,'Its chosen time passed before its paper could be made. It stays Draft and does not open late.')
    return True


async def publish_ready(book,token,raw,only_mid=None):
    if book.paused:return
    dest=book.payload.get('destination')
    series=bool(dest and dest.get('series'))
    for mock in await mocks_for(book):
        if only_mid and mock.id!=only_mid:continue
        if not (book.payload.get('auto_publish') or mock.publish_requested):continue
        if mock.state!='ready' or mock.issues or mock.published_generation==mock.generation:continue
        if series and not mock.series_date:continue
        if book.payload.get('release_at') and await database_now()>=book.payload['release_at'] and not mock.release_override:
            mock.missed_release=True
        if mock.missed_release and not mock.release_override:
            mock.state='held';mock.issues=['Missed scheduled release. Choose a new release decision; it will not launch late automatically.'];await save_mock(mock);continue
        await renew(book,token)
        sid=identity(mock.id,mock.generation);existing=await sets.find_one({'id':sid})
        if existing and existing.get('status')=='published':
            mock.set_id=sid;mock.published_generation=mock.generation;mock.state='published';await save_mock(mock);continue
        if await missed_time(book,token,mock,series):continue  # checked before any picture is cut: nothing is saved for a paper that will not open
        if series:
            from .live_series import window as day_window
            from .series_admin import series_cfg
            cfg=await series_cfg(dest.get('series_id'))
            opens=day_window(mock.series_date,cfg)['opens_at']
            if await database_now()>=opens or await sets.find_one({'series_id':cfg['id'],'series_date':mock.series_date,'id':{'$ne':sid}},{'_id':1}):
                # Its day opened or was taken before the paper was built: it waits, unassigned, for a new day.
                mock.series_date=None;mock.publish_requested=False;mock.release_at=None;await save_mock(mock);continue
        rules=mock.rules
        async def guard(kind):
            await (renew(book,token) if kind=='renew' else fence(book,token))
        questions,_=await source_questions(book,mock,raw,guard)
        questions,proof=await proven(book,mock,raw,guard,questions)
        if await missed_time(book,token,mock,series):continue  # saving and proving its pictures took until after its time; the saved pictures are kept
        stamp=await database_now();start=stamp if mock.release_override else mock.release_at or book.payload.get('release_at') or stamp
        suffix=f' · v{mock.generation}' if mock.generation>1 else ''
        data={'id':sid,'book_import_id':book.id,**base_set(book,mock,questions,dest,suffix),'live_enabled':True,'start_at':start,'competition':book.payload.get('competitive',False) or mock.live_exam}
        if series:
            w=day_window(mock.series_date,cfg);start=w['opens_at']
            data.update(series_id=cfg['id'],series_date=mock.series_date,series_window=w,series_import=True,start_at=start,end_at=w['closes_at'],competition=False)
            if cfg.get('pattern'):data['series_pattern']={**cfg['pattern'],'count':len(questions)}
        elif dest and dest.get('high_chance'):
            # High Chance's own PDF: a private test only the owner can open, in no section and no list; its questions join High Chance on the owner's tap.
            actor=await principal(book)
            data.update(high_chance_upload=dest['high_chance'],qa_only=True,audience='restricted',competition=False,
                        allowed_phones=[actor['phone']] if actor.get('phone') else [],allowed_emails=[actor['email']] if actor.get('email') else [])
        elif dest:
            from .structure import next_order
            if 'catalog_base' not in book.payload:book.payload['catalog_base']=(dest.get('replace_order') or await next_order(dest['section_id']))-1
            data.update(catalog_section_id=dest['section_id'],catalog_order=book.payload['catalog_base']+mock.order)
            if dest.get('pyq'):
                from .structure import pyq_title
                data.update(test_kind='pyq',master_pyq=True,pyq_year=dest['year'],pyq_date='',pyq_shift=0)
                if not dest.get('attempt') and pyq_title(dest['exam_name'],dest['year']):data['display_title']=pyq_title(dest['exam_name'],dest['year'])
            if dest.get('attempt'):
                from .attempt_papers import paper_for_book,set_fields
                data.update(set_fields(await paper_for_book(book.id,dest)));data['title']=data['display_title']+suffix
        if data['competition']:
            if mock.release_override:raise ValueError('An expired competitive window needs a new edition and future schedule.')
            from .live_window import window as live_window
            data['last_start_at'],data['end_at']=live_window(start,rules['minutes'],book.payload.get('closes_at') if book.payload.get('competitive') else None)
        from .content_check import gate as content_gate
        await content_gate(data)  # Phase 102: a NeetLive NEET UG paper that fails the content check is held with its reasons; nothing is saved
        await fence(book,token)
        await sets.update_one({'id':sid},{'$setOnInsert':data},upsert=True)
        await publish_validated(sid,{'confirm':True},await principal(book))
        if mock.set_id and mock.set_id!=sid:
            await sets.update_one({'id':mock.set_id,'book_import_id':book.id},{'$set':{'status':'withdrawn','live_enabled':False}})
            if mock.set_id not in mock.history:mock.history.append(mock.set_id)
        mock.set_id=sid;mock.published_generation=mock.generation;mock.publish_requested=False;mock.state='scheduled' if start>stamp else 'published';await save_mock(mock)
        await remember(sid,proof)
        if dest and dest.get('replaces') and not book.payload.get('replaced_at'):
            from .structure import apply_replacement
            book.payload['replaced_at']=now()
            await db.tejas_books.update_one({'_id':book.id},{'$set':{'payload.replaced_at':book.payload['replaced_at']}})
            await apply_replacement(dest,book.owner_id,book.payload['title'])
        book.payload.setdefault('metrics',{}).setdefault('first_ready_seconds',max(0,now()-book.created_at))
        await audit(book.owner_id,'Book mock published',sid,'Original keys and source evidence retained; previous attempts unchanged.')
        if start<=stamp:
            from .media import warm_soon
            from .papers import HEADER
            head=await sets.find_one({'id':sid},HEADER)
            if head and head.get('status')=='published':warm_soon(head)  # pictures ready before the first student opens it
