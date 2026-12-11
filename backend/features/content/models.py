"""Pockets r–u: content models (OpenAPI shapes of the syllabus backbone and the content report)."""
from typing import Literal, Optional

from pydantic import BaseModel


class Source(BaseModel):
    publisher: str
    document: str
    year: int
    url: str
    checked: str
    unit: Optional[str] = None
    released: Optional[str] = None


class NcertRef(BaseModel):
    book: str
    chapter: int
    pdf: str
    url: str
    sha256: Optional[str] = None


class Subtopic(BaseModel):
    id: str
    name: str
    section: Optional[str] = None  # NCERT section number, e.g. "1.2"; None for syllabus-only chapters


class Chapter(BaseModel):
    id: str
    name: str
    exam: Literal["JEE", "NEET", "BITSAT"]
    subject: str
    group: Optional[str] = None  # NEET Biology: "Botany" or "Zoology"
    class_: Optional[Literal["Class 11", "Class 12"]] = None
    order: int
    ncert: Optional[NcertRef] = None  # None: an official syllabus unit with no rationalised NCERT chapter
    source: Source
    subtopics: list[Subtopic]
    card_count: int = 0

    model_config = {"populate_by_name": True}


class ClassBlock(BaseModel):
    name: Literal["Class 11", "Class 12"]
    chapters: list[dict]


class Group(BaseModel):
    name: Literal["Botany", "Zoology"]
    classes: list[ClassBlock]


class Subject(BaseModel):
    name: str
    classes: Optional[list[ClassBlock]] = None  # Physics, Chemistry, Mathematics
    groups: Optional[list[Group]] = None  # Biology


class SyllabusResponse(BaseModel):
    exam: Literal["JEE", "NEET"]
    version: str
    source: Source
    subjects: list[Subject]
    chapter_count: int
    card_count: int


class ChapterResponse(BaseModel):
    id: str
    name: str
    exam: str
    subject: str
    group: Optional[str] = None
    class_name: Optional[str] = None
    order: int
    ncert: Optional[NcertRef] = None
    source: Source
    subtopics: list[Subtopic]
    card_count: int


class ErrorResponse(BaseModel):
    detail: str
