"""Allowlisted JSON request contracts for the current pilot API.

These protect HTTP ingress, not the later transactional live-cell repository.
No coercion of booleans, numbers or unknown fields is permitted.
"""
import math
from datetime import date
from typing import Annotated, Literal
from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from .timeline_models import Batch as TimeBatch

Text = Annotated[str, Field(max_length=30000)]
Short = Annotated[str, Field(max_length=300)]
Identity = Annotated[str, Field(min_length=1, max_length=100)]
RequestKey = Annotated[str, Field(min_length=8, max_length=100)]
ScoreVersion = Annotated[str, Field(min_length=1, max_length=100, pattern=r'^[A-Za-z0-9_-]+$')]


class Payload(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)


class EmptyPayload(Payload):
    pass


class MisfireCounts(Payload):
    Physics: int = Field(default=0, ge=-100000, le=100000)
    Chemistry: int = Field(default=0, ge=-100000, le=100000)
    Mathematics: int = Field(default=0, ge=-100000, le=100000)
    Botany: int = Field(default=0, ge=-100000, le=100000)     # NEET (Phase 23)
    Zoology: int = Field(default=0, ge=-100000, le=100000)


ChapterNames = list[Annotated[str, Field(max_length=200)]] | None


class MisfireChapters(Payload):
    Physics: ChapterNames = Field(default=None, max_length=100)
    Chemistry: ChapterNames = Field(default=None, max_length=100)
    Mathematics: ChapterNames = Field(default=None, max_length=100)
    Botany: ChapterNames = Field(default=None, max_length=100)
    Zoology: ChapterNames = Field(default=None, max_length=100)


ExactCounts = dict[Annotated[str, Field(max_length=120)], int] | None


class ChoiceExact(Payload):
    Physics: ExactCounts = Field(default=None, max_length=100)
    Chemistry: ExactCounts = Field(default=None, max_length=100)
    Mathematics: ExactCounts = Field(default=None, max_length=100)
    Botany: ExactCounts = Field(default=None, max_length=100)
    Zoology: ExactCounts = Field(default=None, max_length=100)


class ChoicePaperPayload(Payload):
    """Door C of Student Choice; the business checks (and their plain sentences) live in choice.make_paper.
    counts/chapters: modes "misfire" (misfire_mock.make) and "shuffle"; more: "shuffle" only (choice_shuffle)."""
    exam: str = Field(max_length=40)
    request_key: str = Field(min_length=1, max_length=200)
    mode: str = Field(max_length=20)
    question_ids: list[Annotated[str, Field(max_length=120)]] | None = Field(default=None, max_length=400)
    count: int | None = Field(default=None, ge=-100000, le=100000)
    counts: MisfireCounts | None = None
    chapters: MisfireChapters | None = None
    more: MisfireChapters | None = None
    exact: ChoiceExact | None = None


class ChoiceMinutes(Payload):   # the home exam's subjects must all be given (choice.save_settings checks)
    Physics: float | None = None
    Chemistry: float | None = None
    Mathematics: float | None = None
    Botany: float | None = None
    Zoology: float | None = None


class ChoiceSettingsPayload(Payload):
    expected_revision: int = Field(ge=0, le=2**62)
    pick: bool
    random: bool
    max_questions: int = Field(ge=-1000, le=1000)
    max_per_subject: int | None = Field(default=None, ge=-1000, le=1000)
    minutes_per_question: ChoiceMinutes
    daily_limit: int | None = Field(default=None, ge=-1000, le=1000)  # no longer used: Student Choice has no daily limit (owner, 30 Nov)
    misfire: bool | None = None
    misfire_daily_limit: int | None = Field(default=None, ge=-1000, le=1000)
    shuffle: bool | None = None
    shuffle_more: bool | None = None
    shuffle_exact: bool | None = None


class CompareAttemptsPayload(Payload):
    left: Identity
    right: Identity


class MisfireTry(Payload):
    value: str = Field(min_length=1, max_length=60)


class SolvePayload(Payload):
    request_id: RequestKey


class QuestionReportPayload(Payload):
    category: Literal['question', 'key', 'solution', 'display'] = 'question'
    context: Literal['attempt', 'results', 'solutions']
    note: str = Field(default='', max_length=600)


class QuestionReportReviewPayload(Payload):
    status: Literal['open', 'reviewing', 'resolved']
    note: str = Field(default='', max_length=600)


class AiReviewPayload(Payload):
    action: Literal['key_confirmed', 'key_wrong', 'reopen']
    note: str = Field(default='', max_length=600)


class PhonePayload(Payload):
    phone: str = Field(min_length=5, max_length=32)
    pin: str = Field(pattern=r'^[0-9]{4}$')


SourceWord = Annotated[str, Field(max_length=80, pattern=r'^[A-Za-z0-9 ._+-]+$')]


class SignupSource(Payload):
    """Where a new student came from (campaign words in the link they opened, and the site that sent them). Optional."""
    utm_source: SourceWord | None = None
    utm_medium: SourceWord | None = None
    utm_campaign: SourceWord | None = None
    referrer: str | None = Field(default=None, max_length=120, pattern=r'^[A-Za-z0-9.-]+$')
    landing: str | None = Field(default=None, max_length=80, pattern=r'^/[A-Za-z0-9/_-]*$')


class MarketingPick(Payload):
    """Sign-up: the four unticked boxes. Unknown keys are refused."""
    whatsapp: bool = False
    sms: bool = False
    call: bool = False
    email: bool = False


class PhoneSignupPayload(PhonePayload):
    confirm_pin: str = Field(pattern=r'^[0-9]{4}$')
    source: SignupSource | None = None
    ref: str | None = Field(default=None, max_length=64)  # a JLive Command invite code; one that does not look right is just dropped
    marketing_consent: MarketingPick | None = None

    @model_validator(mode='after')
    def matching_pins(self):
        if self.pin != self.confirm_pin:
            raise ValueError('PINs must match.')
        return self


class PinChangePayload(Payload):
    phone: str = Field(min_length=5, max_length=32)
    new_pin: str = Field(pattern=r'^[0-9]{4}$')
    confirm_pin: str = Field(pattern=r'^[0-9]{4}$')

    @model_validator(mode='after')
    def matching_pins(self):
        if self.new_pin != self.confirm_pin:
            raise ValueError('PINs must match.')
        return self


class OwnerPinResetPayload(PinChangePayload):
    phone: str = Field(min_length=5, max_length=32, pattern=r'^[+0-9 ()-]+$')
    expected_pin_version: int = Field(ge=0, le=2**63 - 2)


def _site_exam(value):
    from .structure import form_exams
    if value not in form_exams():
        raise ValueError('Use one of this site\'s exams: ' + ', '.join(form_exams()))
    return value


def _home_exam():
    from .structure import form_exams
    return form_exams()[0]


SiteExam = Annotated[str, Field(max_length=30), AfterValidator(_site_exam)]


class LoginPayload(Payload):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    # Explicitly accepted legacy form fields; never role/privilege inputs.
    name: str = Field(default='Reviewer', min_length=1, max_length=80)
    exam: SiteExam = Field(default_factory=_home_exam)
    consent: bool = False

    @field_validator('password')
    @classmethod
    def bcrypt_budget(cls, value):
        if len(value.encode('utf-8')) > 72:
            raise ValueError('Password exceeds the permitted byte budget')
        return value


class PreferencePayload(Payload):
    exam: SiteExam


class RulesPayload(Payload):
    minutes: float = Field(default=0, ge=0, le=1440)
    correct: float = Field(default=4, gt=0, le=100)
    wrong: float = Field(default=-1, ge=-100, le=0)
    skipped: Literal[0] = 0
    numeric_rule: str = Field(default='', max_length=500)
    navigation: Literal['free'] = 'free'
    numeric_policy: Literal['integer_exact'] = 'integer_exact'
    solution_release: Literal['after_submit'] = 'after_submit'

    @field_validator('minutes', 'correct', 'wrong', 'skipped', mode='before')
    @classmethod
    def real_number(cls, value):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError('Use a finite numeric mark or duration, not a boolean/string')
        return value


class SetPayload(Payload):
    expected_revision: int | None = Field(default=None, ge=1)
    title: str = Field(min_length=3, max_length=160)
    exam: SiteExam = Field(default_factory=_home_exam)
    year: str = Field(default='', max_length=10)
    source: str = Field(default='', max_length=500)
    attribution: Short = ''
    audience: Literal['all', 'restricted'] = 'all'
    allowed_emails: list[Annotated[str, Field(max_length=254)]] = Field(default_factory=list, max_length=1000)
    allowed_phones: list[Annotated[str, Field(max_length=32)]] = Field(default_factory=list, max_length=1000)
    profile_mode: Literal['practice'] = 'practice'
    expires: str | None = Field(default='', max_length=10)
    rights_upload: bool = False
    rights_publish: bool = False
    rights_report: bool = False
    rules: RulesPayload = Field(default_factory=RulesPayload)
    change_reason: str = Field(default='', max_length=1000)

    @field_validator('expires')
    @classmethod
    def expiry(cls, value):
        if value and date.fromisoformat(value).isoformat() != value:
            raise ValueError('Use YYYY-MM-DD or an empty expiry')
        return value


class RegionPayload(Payload):
    file_id: Identity
    page: int = Field(ge=1, le=10000)
    rect: list[float] = Field(min_length=4, max_length=4)

    @field_validator('rect', mode='before')
    @classmethod
    def coordinates(cls, values):
        if not isinstance(values, list) or any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
            raise ValueError('Source coordinates must be finite numbers')
        return values

    @model_validator(mode='after')
    def bounds(self):
        x0, y0, x1, y1 = self.rect
        if not 0 <= x0 < x1 <= 100000 or not 0 <= y0 < y1 <= 100000:
            raise ValueError('Source rectangle must have positive bounded dimensions')
        return self


class QuestionPayload(Payload):
    expected_revision: int | None = Field(default=None, ge=1)
    # This is a partial update. Missing fields are omitted, not null assignments.
    number: int = Field(default=1, ge=1, le=10000)
    solution_number: int | None = Field(default=None, ge=1, le=10000)
    subject: Short = ''
    section: Short = ''
    type: Literal['mcq', 'integer'] = 'mcq'
    text: Text = ''
    options: dict[Annotated[str, Field(min_length=1, max_length=16)], Annotated[str, Field(max_length=8192)]] = Field(default_factory=dict, max_length=8)
    answer: str = Field(default='', max_length=128)
    solution: Text = ''
    topic: Short = ''
    difficulty: Short = ''
    render_mode: Literal['source', 'typed'] = 'typed'
    q_refs: list[RegionPayload] = Field(default_factory=list, max_length=40)
    s_refs: list[RegionPayload] = Field(default_factory=list, max_length=40)
    accessible_text: Text = ''
    solution_accessible_text: Text = ''
    review_note: str = Field(default='', max_length=2000)
    disposition: Literal['standard', 'dropped', 'bonus_all', 'multiple_accepted', 'under_review'] = 'standard'
    accepted_answers: list[Annotated[str, Field(max_length=128)]] = Field(default_factory=list, max_length=20)


class ExtractPayload(Payload):
    replace_drafts: bool = False


class PublishPayload(Payload):
    confirm: bool


class WithdrawalPayload(Payload):
    reason: str = Field(min_length=1, max_length=2000)


class SubsetPayload(Payload):
    title: str = Field(default='Revision set', min_length=3, max_length=160)
    question_ids: list[Identity] = Field(min_length=1, max_length=1000)


class PreflightPayload(Payload):
    preview: bool = False
    test_response: str = Field(default='', max_length=30)


class StartPayload(Payload):
    start_key: RequestKey
    device_checked: bool = False
    preview: bool = False
    get_ready: bool = False


class VisitPayload(Payload):
    question_id: str = Field(min_length=36, max_length=36)


class AnswerPayload(Payload):
    confidence: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)
    value: str = Field(max_length=128)
    marked: bool = False
    revision: int = Field(ge=1, le=100000)
    request_id: RequestKey
    timeline: TimeBatch | None = None


class SubmitPayload(Payload):
    timeline: TimeBatch | None = None
    auto: bool = False   # an automatic submit at 00:00: refused (with the new end time) when the paper's time is not really up
    manual: bool = False   # the student's own Submit press: never mistaken for an old phone's 00:00


class NamePayload(Payload):
    name: str = Field(max_length=40)


class LearningsPayload(Payload):
    items: list[Annotated[str, Field(max_length=140)]] = Field(max_length=3)


class RetryPayload(Payload):
    start_key: RequestKey
    score_version: ScoreVersion | None = None


class ReportPayload(Payload):
    score_version: ScoreVersion = 'original'


class ReviewerPayload(Payload):
    email: EmailStr
    role: Literal['student', 'reviewer']
    initial_password: str = Field(default='', max_length=64)

    @field_validator('initial_password')
    @classmethod
    def password_budget(cls, value):
        if len(value.encode('utf-8')) > 72:
            raise ValueError('Password exceeds the permitted byte budget')
        return value


class RegradePayload(Payload):
    note: str = Field(min_length=8, max_length=2000)


class KeyChange(Payload):
    question_id: str = Field(min_length=1, max_length=120)
    disposition: Literal['standard', 'bonus_all', 'multiple_accepted', 'dropped']
    answer: str | None = Field(default=None, max_length=4)
    accepted_answers: list[str] = Field(default_factory=list, max_length=6)


class KeyCorrectionPayload(Payload):
    changes: list[KeyChange] = Field(min_length=1, max_length=50)
    note: str = Field(default='', max_length=300)


from .import_models import ScheduleInput, LiveInput

from .reviews import ReviewWrite, ProbabilityInput

from .chapter_books import ChapterAction, ChapterLive

class CronEnvelope(BaseModel):
    model_config = ConfigDict(extra='allow')
    event: Literal['schedule.triggered']
    run_id: str | None = Field(default=None, min_length=1, max_length=200)


from .cohorts import RankScenario
from .smart_models import Clarification, QuestionRepair, WorkBudget, DailyBudget

from .live_series import Assignment, Fill, Clear

from .book_models import UploadInput, PageRepair, RuleRepair, Control, Allowance, RangeMap, QuestionFix, MockConfirm, CutFix
from .structure import ExamInput, ExamPatch, SectionInput, SectionPatch, OrderInput, TestPatch, PublishInput
from .library import ArchiveInput, RestoreInput, DeleteInput
from .master import StatusInput
from .written import WrittenInput, WrittenPatch, QuestionInput, PasteInput
from .key_import import KeyInput, DecideInput
from .series_admin import SeriesConfig, SeriesAssign, SeriesUnassign, SeriesLive
from .chapter_split import ChapterNames, Starts
from .qa_cleanup import TestAccounts

MODELS = {
    'structure.create_exam': ExamInput, 'structure.update_exam': ExamPatch,
    'structure.create_section': SectionInput, 'structure.update_section': SectionPatch,
    'structure.order_sections': OrderInput, 'structure.order_tests': OrderInput, 'structure.update_test': TestPatch,
    'book_imports.create': UploadInput,
    'book_imports.map_range': RangeMap,
    'book_imports.repair_page': PageRepair,
    'book_imports.rules': RuleRepair,
    'book_imports.control': Control,
    'book_imports.allowance': Allowance,
    'live_series.assign': Assignment,
    'live_series.fill': Fill, 'live_series.clear': Clear,
    'structure.publish_ready_items': PublishInput,
    'book_imports.fix_question': QuestionFix,
    'book_imports.confirm_all': MockConfirm,
    'book_imports.cut_question': CutFix,
    'library.archive': ArchiveInput, 'library.restore': RestoreInput, 'library.delete': DeleteInput,
    'master.change_status': StatusInput,
    'written.create_written': WrittenInput, 'written.update_written': WrittenPatch,
    'written.save_question': QuestionInput, 'written.paste': PasteInput, 'written.delete_question': EmptyPayload,
    'key_import.import_key': KeyInput, 'key_import.decide': DecideInput,
    'series_admin.update_config': SeriesConfig, 'series_admin.assign': SeriesAssign, 'series_admin.unassign': SeriesUnassign, 'series_admin.paper_live': SeriesLive,
    'series_admin.fill': EmptyPayload, 'series_admin.clear': EmptyPayload,
    'chapter_split.save_details': ChapterNames, 'chapter_split.save_starts': Starts, 'chapter_split.clear_starts': EmptyPayload,
    'draft_preview.open_preview': EmptyPayload,
    'qa_cleanup.remove_test_accounts': TestAccounts,
    'pyq_import.import_step': EmptyPayload,
    'my_tests.save_paper': EmptyPayload,
    'my_tests.compare': CompareAttemptsPayload,
    'manual_solutions.request_solve': SolvePayload,
    'question_reports.report_wrong': QuestionReportPayload,
    'question_reports.review_report': QuestionReportReviewPayload,
    'mock_solutions.review_action': AiReviewPayload,
    'jobs.cron': CronEnvelope,
    'cohorts.air_scenario': RankScenario,
    'smart_imports.set_daily_budget': DailyBudget,
    'smart_imports.clarify': Clarification,
    'smart_imports.repair': QuestionRepair,
    'smart_imports.budget': WorkBudget,
    'chapter_books.publish_book': ChapterAction, 'chapter_books.chapter_live': ChapterLive,
    'reviews.save_review': ReviewWrite, 'reviews.expected_value': ProbabilityInput,
    'attempts.solution_consulted': EmptyPayload,
    'misfire.try_answer': MisfireTry, 'misfire.done': EmptyPayload, 'misfire.reopen': EmptyPayload,
    'attempts.submit': SubmitPayload, 'timeline.flush_timeline': TimeBatch,
    'names.set_display_name': NamePayload, 'analysis_api.save_learnings': LearningsPayload,
    'imports.schedule_import': ScheduleInput, 'imports.toggle_live': LiveInput,
    'auth.login': LoginPayload, 'phone.access': PhonePayload, 'auth.preferences': PreferencePayload,
    'phone.signup': PhoneSignupPayload, 'phone.change_pin': PinChangePayload, 'phone.reset_pin': PinChangePayload,
    'phone.owner_reset_pin': OwnerPinResetPayload,
    'content.create_set': SetPayload, 'content.update_set': SetPayload,
    'content.edit_question': QuestionPayload, 'content.extract': ExtractPayload,
    'content.publish': PublishPayload, 'content.withdraw': WithdrawalPayload, 'content.subset': SubsetPayload,
    'attempts.preflight': PreflightPayload, 'attempts.start': StartPayload,
    'attempts.visit_question': VisitPayload, 'answers.save_answer': AnswerPayload,
    'attempts.retry': RetryPayload, 'attempts.report': ReportPayload,
    'reviewers.update_access': ReviewerPayload, 'corrections.regrade': RegradePayload, 'corrections.save_key_corrections': KeyCorrectionPayload,
}


class ContactIn(Payload):
    name: str = Field(default='', max_length=120)
    tel: list[Annotated[str, Field(max_length=40)]] = Field(min_length=1, max_length=6)


class ContactsPayload(Payload):
    contacts: list[ContactIn] = Field(min_length=1, max_length=100)


class EventProps(Payload):
    page: str | None = Field(default=None, pattern=r'^[a-z_]{1,24}$')
    tool: str | None = Field(default=None, pattern=r'^[a-z_]{1,24}$')
    ref: str | None = Field(default=None, pattern=r'^[A-Za-z0-9_-]{1,64}$')


class EventPayload(Payload):
    name: Literal['page_open', 'rank_tool_open', 'mission_share', 'contacts_pick', 'pdf_download']
    vid: str | None = Field(default=None, pattern=r'^[A-Za-z0-9-]{8,40}$')
    props: EventProps | None = None


MODELS.update({'activity.record_event': EventPayload, 'contacts.save_contacts': ContactsPayload})
MODELS.update({'choice.make_paper': ChoicePaperPayload, 'choice.owner_save': ChoiceSettingsPayload})


class AnalyticsChoicePayload(Payload):
    share: bool


class MarketingConsentPayload(Payload):
    channel: Literal['whatsapp', 'sms', 'call', 'email']
    status: Literal['granted', 'denied']


MODELS.update({'me_prefs.analytics': AnalyticsChoicePayload, 'me_prefs.marketing_consent': MarketingConsentPayload})
from .book_delete import DeleteUpload  # noqa: E402
MODELS['book_delete.delete_upload'] = DeleteUpload
from .question_records import ShowChapters  # noqa: E402
MODELS['question_records.show'] = ShowChapters


def rank_models():
    """Rank / Mission / Dream bodies go to the app server as they are; it checks them and answers with its own sentences."""
    from .app_connect import PassThrough
    return {f'app_connect.{n}': PassThrough for n in ('rank_post', 'dream_save', 'dream_mocks', 'dream_cheered')}
