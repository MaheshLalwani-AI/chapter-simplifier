from typing import List
from typing import Optional

from pydantic import (
    BaseModel,
    Field,
)


class MCQQuestion(
    BaseModel
):
    type: str = "mcq"

    question: str

    options: List[str] = Field(
        min_length=4,
        max_length=4,
    )

    answer: str


class TrueFalseQuestion(
    BaseModel
):
    type: str = "true_false"

    question: str

    answer: str


class FillBlankQuestion(
    BaseModel
):
    type: str = "fill_blank"

    question: str

    answer: str


class ShortAnswerQuestion(
    BaseModel
):
    type: str = "short_answer"

    question: str

    answer: str