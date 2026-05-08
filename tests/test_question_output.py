import unittest

from pydantic import ValidationError

from app.models.question_output import (
    FillBlankQuestion,
    MCQList,
    MCQQuestion,
    SimpleQuestionList,
    TrueFalseQuestion,
)


class QuestionOutputTests(unittest.TestCase):
    def test_mcq_requires_four_options(self):
        with self.assertRaises(ValidationError):
            MCQQuestion.model_validate(
                {
                    "question": "What is democracy?",
                    "options": [
                        "Rule by one person",
                        "Rule by the people",
                        "Rule by a king",
                    ],
                    "answer": "Rule by the people",
                }
            )

    def test_mcq_list_requires_three_questions(self):
        with self.assertRaises(ValidationError):
            MCQList.model_validate(
                {
                    "items": [
                        {
                            "question": "What is democracy?",
                            "options": [
                                "Rule by one person",
                                "Rule by the people",
                                "Rule by a king",
                                "Rule by no one",
                            ],
                            "answer": "Rule by the people",
                        }
                    ]
                }
            )

    def test_simple_question_list_requires_three_questions(self):
        with self.assertRaises(ValidationError):
            SimpleQuestionList.model_validate(
                {
                    "items": [
                        {
                            "question": "India is a democracy.",
                            "answer": "True",
                        }
                    ]
                }
            )

    def test_true_false_answer_must_be_boolean_text(self):
        with self.assertRaises(ValidationError):
            TrueFalseQuestion.model_validate(
                {
                    "question": "How many levels of government are there?",
                    "answer": "Three",
                }
            )

    def test_fill_blank_question_requires_blank_marker(self):
        with self.assertRaises(ValidationError):
            FillBlankQuestion.model_validate(
                {
                    "question": "What is democracy?",
                    "answer": "rule by the people",
                }
            )


if __name__ == "__main__":
    unittest.main()
