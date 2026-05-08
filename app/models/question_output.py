from typing import List

from pydantic import BaseModel, Field


class QuestionItem(BaseModel):
    type: str = Field(
        ...,
        description="Question type",
    )

    question: str = Field(
        ...,
        description="Question text",
    )

    answer: str = Field(
        ...,
        description="Correct answer",
    )


class QuestionOutput(BaseModel):
    items: List[QuestionItem] = Field(
        default_factory=list,
    )