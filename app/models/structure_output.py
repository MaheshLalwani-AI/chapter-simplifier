from typing import List

from pydantic import BaseModel, Field


class SectionOutput(BaseModel):
    heading: str = Field(
        ...,
        description="Section heading",
    )

    content: str = Field(
        ...,
        description="Section content",
    )


class StructureAnalyzerOutput(BaseModel):
    title: str = Field(
        ...,
        description="Chapter title",
    )

    subject: str = Field(
        ...,
        description="Subject name",
    )

    grade: int = Field(
        ...,
        description="School grade",
    )

    sections: List[SectionOutput] = Field(
        default_factory=list,
        description="Extracted sections",
    )