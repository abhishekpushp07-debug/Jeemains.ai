"""Anonymous materialized peer statistics. Frozen scores are never modified."""
import hashlib,json,math,uuid
from fractions import Fraction
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,BackgroundTasks
from pydantic import BaseModel,Field,ConfigDict
from pymongo.errors import DuplicateKeyError
from .db import db,attempts,sets,now
from .auth import current
from .attempts import owned
from .canonical import clocked_one

def subject_rows(subjects):
    """summary.subjects ({name: {score, …}} or [{name, score}]) as [{name, score}] in the stored order."""
    if isinstance(subjects, dict):
        return [{'name': k, 'score': v.get('score')} for k, v in subjects.items() if isinstance(v, dict) and v.get('score') is not None]
    return [x for x in subjects or [] if isinstance(x, dict) and x.get('name') is not None and x.get('score') is not None]


router=APIRouter(prefix='/api/attempts',tags=['Peer comparison'])
MIN_SAMPLE=1
STABLE_SAMPLE=100
NTA_REFERENCE={'year':2026,'exam':'JEE Main Paper 1','unique_appeared':1538468,
 'notice_date':'2026-04-20','page':3,
 'url':'https://cdnbbsr.s3waas.gov.in/s3f8e59f4b2fe7c5705bf878bbd494ccdf/uploads/2026/04/20260420809492136.pdf',
 'scope':'Unique candidates who appeared across both 2026 sessions, not registrations.'}

class CohortResponse(BaseModel):
    state:str
    sample_size:int=0
    minimum_sample:int=MIN_SAMPLE
    rank:int|None=None
    percentile:float|None=None
    rank_formula:str='1 + number of eligible first-attempt profiles with a strictly higher score. Ties share rank.'
    percentile_formula:str='100 × profiles scoring at or below your first-attempt score / eligible profiles. Ties are included.'
    scope:str='First submitted original practice attempt per phone profile, same paper/content/key/rules snapshot. Profiles are not verified unique individuals; this is not an official percentile.'
    provisional:bool=True
    reason:str=''
    compared_attempt_id:str|None=None
    compared_score:float|None=None
    viewing_retry:bool=False
    computed_at:float|None=None
    distribution:list[dict]=Field(default_factory=list)
    questions:list[dict]=Field(default_factory=list)
    average:float|None=None
    median:float|None=None
    top:float|None=None
    maximum:float|None=None
    sections:list[dict]=Field(default_factory=list)
    stable_sample:int=STABLE_SAMPLE

class RankScenario(BaseModel):
    model_config=ConfigDict(extra='forbid')
    percentile_low:float=Field(ge=0,le=100,allow_inf_nan=False)
    percentile_high:float=Field(ge=0,le=100,allow_inf_nan=False)

class AIRResponse(BaseModel):
    state:str='scenario_only'
    approximate_rank_low:int
    approximate_rank_high:int
    reference:dict
    method:str='For each user-supplied national-percentile endpoint: ceil((100 − percentile) × unique appeared / 100), bounded to 1..N.'
    limitation:str='Illustrative rank range, not an official AIR or calibrated mock-score prediction. Ties, shifts, best-session normalization and current-year participation can change actual rank. Platform percentile is never substituted for NTA percentile.'


def basis(a):
    """The paper version an attempt is scored on: the latest key version it was regraded to, else the version it was sat on."""
    return a.get('graded_version') or a.get('key_version') or a.get('version')

def same_basis(v):
    return {'$or':[{'graded_version':v},{'graded_version':{'$exists':False},'version':v}]}

def identity(a):
    # One class per paper and scoring basis: attempts sat on an older key join the latest key's class once regraded (root G5 check, iteration_6).
    data={'set_id':a.get('set_id'),'version':basis(a),'rules':a.get('rules'),'basis':2}
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'jeemains-cohort:'+json.dumps(data,sort_keys=True,default=str)))

async def on_latest_key(a):
    """A regraded attempt is counted on its latest key version; its original ledger stays untouched."""
    if not a.get('current_score_version') or a.get('key_version'):return a
    g=await db.tejas_score_versions.find_one({'id':a['current_score_version'],'attempt_id':a['id']},{'_id':0,'ledger':1,'key_version':1})
    return {**a,'ledger':g['ledger'],'key_version':g['key_version'],'graded_version':g['key_version']} if g else a

async def record(a,ledger,replace=False):
    if a.get('current_score_version') and not a.get('key_version'):
        a=await on_latest_key(a);ledger=a.get('ledger') or ledger
    if a.get('mode')!='practice' or a.get('status')!='completed' or not ledger or a.get('test_kind') in ('choice','misfire','high_chance','matched','score200'):return False
    # Owner and reviewer practice runs are checks, not students: they never enter student statistics.
    if await db.tejas_users.find_one({'id':a['user_id']},{'_id':1}):return False
    if a.get('competition_end'):
        stamp = await clocked_one(attempts, {'id': a['id'], 'user_id': a['user_id']}, {'_id': 0, 'competition_end': 1})
        if not stamp or stamp.get('competition_end', 0) > stamp['_database_now']: return False
    cohort=identity(a);qidmeta={q['id']:q for q in a.get('questions',[])}
    doc={'id':str(uuid.uuid5(uuid.NAMESPACE_URL,cohort+':'+a['user_id'])), 'cohort_id':cohort,'user_id':a['user_id'],
         'attempt_id':a['id'],'submitted_at':a['submitted_at'],'score':ledger['summary']['score'],
         'score_exact':ledger['summary'].get('score_exact',str(ledger['summary']['score'])),
         'maximum':ledger['summary']['maximum'],'updated_at':now(),
         'sections':[{'name':x['name'],'score':x['score']} for x in ledger['summary'].get('sections') or subject_rows(ledger['summary'].get('subjects'))],   # per subject (Phase 23: summary.subjects)
         'items':[{'id':r['id'],'number':qidmeta.get(r['id'],{}).get('number'),
                   'type':qidmeta.get(r['id'],{}).get('type','mcq'), 'outcome':r['outcome'],
                   'response':r.get('normalized_response','') if qidmeta.get(r['id'],{}).get('type')=='mcq' else '',
                   'option_keys':list(qidmeta.get(r['id'],{}).get('options',{}))} for r in ledger['rows']]}
    match={'cohort_id':cohort,'user_id':a['user_id']}
    try:await db.tejas_cohort_entries.update_one(match,{'$setOnInsert':doc},upsert=True)
    except DuplicateKeyError:pass
    await db.tejas_cohort_entries.update_one({**match,'$or':[{'submitted_at':{'$gt':doc['submitted_at']}},
        {'submitted_at':doc['submitted_at'],'attempt_id':{'$gt':a['id']}}]}, {'$set':doc})
    if replace:   # Phase 54 C1: a key correction re-scores this attempt's own row (same basis as rank and the board)
        await db.tejas_cohort_entries.update_one({**match,'attempt_id':a['id']},{'$set':doc})
    moved=await db.tejas_cohort_entries.distinct('cohort_id',{'attempt_id':a['id'],'cohort_id':{'$ne':cohort}})
    if moved:   # regraded onto the latest key: this attempt leaves its old class
        await db.tejas_cohort_entries.delete_many({'attempt_id':a['id'],'cohort_id':{'$in':moved}})
        await db.tejas_cohorts.update_many({'id':{'$in':moved}},{'$set':{'dirty':True,'generation':str(uuid.uuid4())}})
    await db.tejas_cohorts.update_one({'id':cohort},{'$set':{'dirty':True,'generation':str(uuid.uuid4()),'set_id':a['set_id'],'version':basis(a),'rules':a['rules'],'pack_id':a.get('pack_id')},'$setOnInsert':{'created_at':now()}},upsert=True)
    await attempts.update_one({'id':a['id']},{'$set':{'cohort_indexed':True}})
    return True

async def remove_staff_entries():
    """One-time clean-up: staff practice runs recorded before the rule above leave student statistics, which rebuild on their next read."""
    staff=await db.tejas_users.distinct('id')
    cohorts=await db.tejas_cohort_entries.distinct('cohort_id',{'user_id':{'$in':staff}})
    gone=(await db.tejas_cohort_entries.delete_many({'user_id':{'$in':staff}})).deleted_count
    if cohorts:
        await db.tejas_cohorts.update_many({'id':{'$in':cohorts}},{'$set':{'dirty':True,'generation':str(uuid.uuid4())}})
    return {'staff_entries_removed':gone,'statistics_rebuilt':len(cohorts)}

async def refresh(job):
    from .jobs import require_lease
    from .packs import hydrate
    cid=job['payload']['cohort_id'];scope=job['payload']['scope']
    # Bounded, resumable legacy backfill. Never scans all content or other exams.
    match={'set_id':scope['set_id'],**same_basis(scope['version']),'status':'completed','mode':'practice','cohort_indexed':{'$ne':True}}
    legacy=await attempts.find(match,{'_id':0,'command_receipts':0,'response_schema':0}).sort([('submitted_at',1),('id',1)]).limit(200).to_list(200)
    for a in legacy:
        await require_lease(job)
        ledger=await db.tejas_ledgers.find_one({'id':a['id']},{'_id':0})
        if ledger:await record(await hydrate(a),ledger)
    pending=await attempts.count_documents(match)
    state=await db.tejas_cohorts.find_one({'id':cid}) or {}
    pipeline=[{'$match':{'cohort_id':cid}}, {'$facet':{
        'meta':[{'$group':{'_id':None,'n':{'$sum':1},'maximum':{'$max':'$maximum'}}}],
        'scores':[{'$group':{'_id':'$score_exact','count':{'$sum':1}}}],
        'stats':[{'$group':{'_id':None,'avg':{'$avg':'$score'},'top':{'$max':'$score'}}}],
        'sections':[{'$unwind':'$sections'},{'$group':{'_id':'$sections.name','avg':{'$avg':'$sections.score'},'top':{'$max':'$sections.score'}}}],
        'outcomes':[{'$unwind':'$items'},{'$group':{'_id':{'q':'$items.id','outcome':'$items.outcome'},'count':{'$sum':1},'number':{'$first':'$items.number'},'type':{'$first':'$items.type'},'options':{'$first':'$items.option_keys'}}}],
        'choices':[{'$unwind':'$items'},{'$match':{'items.type':'mcq','items.response':{'$ne':''}}},{'$group':{'_id':{'q':'$items.id','choice':'$items.response'},'count':{'$sum':1}}}],
    }}]
    result=(await db.tejas_cohort_entries.aggregate(pipeline,allowDiskUse=True,maxTimeMS=120000).to_list(1))[0]
    n=result['meta'][0]['n'] if result['meta'] else 0;maximum=result['meta'][0]['maximum'] if result['meta'] else 0
    question_map={}
    for item in result['outcomes']:
        key=item['_id']['q'];q=question_map.setdefault(key,{'id':key,'number':item['number'],'type':item['type'],'correct':0,'incorrect':0,'skipped':0,'bonus':0,'dropped':0,'option_counts':{s:0 for s in item.get('options',[])}})
        q[item['_id']['outcome']]=item['count']
    for item in result['choices']:
        q=question_map.get(item['_id']['q'])
        if q and item['_id']['choice'] in q['option_counts']:q['option_counts'][item['_id']['choice']]=item['count']
    for q in question_map.values():
        q['denominator']=n;q['correct_percent']=round(100*q['correct']/n,2) if n else None
        q['incorrect_percent']=round(100*q['incorrect']/n,2) if n else None;q['skipped_percent']=round(100*q['skipped']/n,2) if n else None
    scores=[{'score_exact':x['_id'],'score':float(Fraction(x['_id'])),'count':x['count']} for x in result['scores']]
    scores.sort(key=lambda x:Fraction(x['score_exact']))
    distribution=[]
    if scores:
        lo=min(x['score'] for x in scores);hi=max(maximum,max(x['score'] for x in scores));width=max(1,(hi-lo)/10)
        for i in range(10):
            lower=lo+i*width;upper=lo+(i+1)*width
            count=sum(x['count'] for x in scores if lower<=x['score'] and (x['score']<upper or i==9 and x['score']<=upper))
            distribution.append({'lower':round(lower,2),'upper':round(upper,2),'label':f'{lower:g}–{upper:g}','count':count})
    stats=result['stats'][0] if result['stats'] else {}
    ordered=[x['score'] for x in scores for _ in range(x['count'])]
    median=(ordered[(len(ordered)-1)//2]+ordered[len(ordered)//2])/2 if ordered else None
    section_stats=[{'name':x['_id'],'average':round(x['avg'],2),'top':x['top']} for x in result['sections']]
    from .exam_profile import SUBJECTS
    order=[*SUBJECTS,*(x for x in ('Physics','Chemistry','English Proficiency','Logical Reasoning','Mathematics') if x not in SUBJECTS)]   # the home exam's order first
    section_stats.sort(key=lambda x:order.index(x['name']) if x['name'] in order else 99)
    await require_lease(job)
    await db.tejas_cohort_snapshots.update_one({'id':cid},{'$set':{'sample_size':n,'maximum':maximum,'scores':scores,'distribution':distribution,
        'average':round(stats['avg'],2) if stats else None,'top':stats.get('top'),'median':median,'sections':section_stats,
        'questions':sorted(question_map.values(),key=lambda x:x['number'] or 0),'computed_at':now(),'backfill_remaining':pending}},upsert=True)
    await db.tejas_cohorts.update_one({'id':cid,'generation':state.get('generation')},{'$set':{'dirty':bool(pending),'last_built_at':now()}})
    return f'Compared {n} eligible first-attempt profiles. Remaining legacy records: {pending}.'

async def _released(id,u):
    a=await owned(id,u)
    if a['status']!='completed':raise HTTPException(409,'Comparison becomes available after submission.')
    from .live_window import answers_sealed
    if answers_sealed(a,a['_database_now']):raise HTTPException(403,'Results are under embargo until the competition ends.')
    return a

@router.get('/{id}/cohort',response_model=CohortResponse)
async def read(id:str,bg:BackgroundTasks,score_version:str='latest',u=Depends(current)):
    a=await _released(id,u)
    from .corrections import resolve
    if await resolve(a,score_version)!=await resolve(a,'latest'):return CohortResponse(state='unavailable',reason='This comparison uses the latest key, the same as rank and the leaderboard. Select the latest key version.')
    retry=a.get('mode')=='retry'
    if retry:
        a=await owned(a['parent_attempt'],u)
    if a.get('mode')!='practice':return CohortResponse(state='unavailable',reason='This peer comparison is for original practice attempts; competition standings remain separate.')
    if a.get('test_kind') in ('choice','misfire','high_chance','matched','score200'):return CohortResponse(state='unavailable',reason='Is test par Rank nahi banta.')
    if u.get('access_type')!='unverified_phone':return CohortResponse(state='unavailable',reason='Staff practice attempts are kept out of student statistics, so they have no peer rank.')
    if not a.get('ledger'):return CohortResponse(state='preparing',reason='Your frozen scoring ledger is still being prepared.')
    if not a.get('cohort_indexed'):await record(a,a['ledger'])
    cid=identity(a);state=await db.tejas_cohorts.find_one({'id':cid}) or {}
    snap=await db.tejas_cohort_snapshots.find_one({'id':cid},{'_id':0})
    first=await db.tejas_cohort_entries.find_one({'cohort_id':cid,'user_id':u['id']},{'_id':0,'items':0})
    if not snap or state.get('dirty') or first and first.get('updated_at',0)>snap.get('computed_at',0):
        from .jobs import enqueue,run_job
        job=await enqueue('cohort',u['id'],a['set_id'],{'cohort_id':cid,'scope':{'set_id':a['set_id'],'version':basis(a)},'key':cid+'-'+str(int(now()//30))})
        if job['status'] in ('queued','running'):bg.add_task(run_job,job['id'])
        if not snap:return CohortResponse(state='preparing',reason='Preparing comparable first-attempt statistics. Your score is already sealed.')
    n=snap['sample_size'];common={'sample_size':n,'computed_at':snap['computed_at'],'viewing_retry':retry,
        'compared_attempt_id':first.get('attempt_id') if first else None,'compared_score':first.get('score') if first else None}
    paper=await sets.find_one({'id':a['set_id']},{'end_at':1}) or {}
    closed=bool(paper.get('end_at') and paper['end_at']<=a['_database_now'])
    pending=await attempts.count_documents({'set_id':a['set_id'],'version':a['version'],'status':'completed','grading_status':{'$ne':'ready'}}) if closed else 0
    common['provisional']=not closed or pending>0 or bool(snap.get('backfill_remaining')) or bool(state.get('dirty'))
    common.update(average=snap.get('average'),median=snap.get('median'),top=snap.get('top'),maximum=snap.get('maximum'),sections=snap.get('sections',[]))
    if n<MIN_SAMPLE:return CohortResponse(state='insufficient_sample',reason=f'Peer percentages and standings appear after {MIN_SAMPLE} comparable first-attempt profiles. Your own question review remains available.',**common)
    if not first or first.get('updated_at',0)>snap['computed_at']:return CohortResponse(state='preparing',reason='Updating your first-attempt comparison.',**common)
    score=Fraction(first['score_exact']);better=sum(x['count'] for x in snap['scores'] if Fraction(x['score_exact'])>score)
    below=sum(x['count'] for x in snap['scores'] if Fraction(x['score_exact'])<=score)
    return CohortResponse(state='available',rank=1+better,percentile=round(100*below/n,2),distribution=snap['distribution'],questions=snap['questions'],**common)

@router.post('/{id}/air-scenario',response_model=AIRResponse)
async def air_scenario(id:str,body:RankScenario,u=Depends(current)):
    a=await _released(id,u)
    if a.get('exam')!='JEE Main' or a.get('test_kind')!='mock':raise HTTPException(409,'National rank scenarios are only for full mock tests of this exam.')
    if body.percentile_low>body.percentile_high:raise HTTPException(400,'Lower percentile must not exceed upper percentile.')
    total=NTA_REFERENCE['unique_appeared']
    rank=lambda p:max(1,min(total,math.ceil((100-p)*total/100)))
    return AIRResponse(approximate_rank_low=rank(body.percentile_high),approximate_rank_high=rank(body.percentile_low),reference=NTA_REFERENCE)
