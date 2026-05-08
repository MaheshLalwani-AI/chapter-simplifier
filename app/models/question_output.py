from typing import List, Literal

from pydantic import (
    BaseModel,
    Field,
)


class SimpleQuestion(BaseModel):
    question: str
    answer: str


class SimpleQuestionList(BaseModel):
    items: List[SimpleQuestion] = Field(
        min_length=3,
        max_length=3,
    )


class MCQQuestion(
    BaseModel
):
    question: str

    options: List[str] = Field(
        min_length=4,
        max_length=4,
    )

    answer: str


class TrueFalseQuestion(
    BaseModel
):
    question: str

    answer: Literal[
        "True",
        "False",
    ]


class FillBlankQuestion(
    BaseModel
):
    question: str = Field(
        pattern=r".*_{2,}.*",
    )

    answer: str


class ShortAnswerQuestion(
    BaseModel
):
    question: str

    answer: str


class MCQList(
    BaseModel
):
    items: List[MCQQuestion] = Field(
        min_length=3,
        max_length=3,
    )


class TrueFalseList(
    BaseModel
):
    items: List[TrueFalseQuestion] = Field(
        min_length=3,
        max_length=3,
    )


class FillBlankList(
    BaseModel
):
    items: List[FillBlankQuestion] = Field(
        min_length=3,
        max_length=3,
    )


class ShortAnswerList(
    BaseModel
):
    items: List[ShortAnswerQuestion] = Field(
        min_length=3,
        max_length=3,
    )
