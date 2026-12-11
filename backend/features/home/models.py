"""Pocket q (server side): Home config models."""
from typing import Literal, Optional

from pydantic import BaseModel

from core.mongo import BaseDocument

StoryState = Literal["soon", "live", "hidden"]


class StoryItem(BaseModel):
    """Phase 1 row item (4 rings). Kept so the stored document still reads; superseded by SubjectStory (Phase 2)."""
    id: str
    name: str
    state: StoryState
    kind: Literal["formulae", "concepts"]
    cls: Literal["11", "12"]
    order: int


class StoriesRow(BaseModel):
    layout: Literal["four"] = "four"
    items: list[StoryItem]


class SubjectStory(BaseModel):
    """Phase 2 (REQ-136/137): one story per subject and class. Line 1 is `subject`, line 2 is "Class 11" / "Class 12"."""
    id: str
    subject: Literal["Physics", "Chemistry", "Maths", "Botany", "Zoology"]
    cls: Literal["11", "12"]
    state: StoryState
    order: int


class StoriesByExam(BaseModel):
    layout: Literal["scroll"] = "scroll"
    by_exam: dict[Literal["JEE", "NEET"], list[SubjectStory]]


class Countdown(BaseModel):
    """Revision 3 (r3-j): one exam's countdown. `date` is the first exam day (YYYY-MM-DD, India time) or None when the
    exam body has not announced it yet (then `note` is shown and no days)."""
    exam: Literal["JEE", "NEET"]
    name: str
    date: Optional[str] = None
    date_label: Optional[str] = None
    source: Optional[str] = None
    note: Optional[str] = None
    announced_on: Optional[str] = None  # date of the official notice, used for the ring's progress


class Share(BaseModel):
    url: str
    message: dict[str, str]  # per exam; "{url}" is replaced by the link


class HomeConfigDoc(BaseDocument):
    """Collection `home_config`, one document per key ("home")."""
    key: str
    version: int
    stories: StoriesRow
    stories_by_exam: Optional[StoriesByExam] = None
    countdown: Optional[list[Countdown]] = None
    share_message: Optional[dict[str, str]] = None
    updated_at: str


class HomeResponse(BaseModel):
    version: int
    stories: StoriesByExam
    countdown: list[Countdown]
    share: Share
