from typing import List, Optional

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

    options: Optional[List[str]] = Field(
        default=None,
        description="MCQ options if applicable",
    )

    answer: str = Field(
        ...,
        description="Correct answer",
    )


class QuestionOutput(BaseModel):
    items: List[QuestionItem] = Field(
        default_factory=list,
    )