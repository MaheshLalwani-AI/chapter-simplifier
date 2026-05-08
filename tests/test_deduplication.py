import unittest

from app.services.deduplication import (
    deduplicate_list,
)


class DeduplicateListTests(unittest.TestCase):
    def test_preserves_distinct_generated_questions(self):
        questions = [
            {
                "type": "mcq",
                "question": "What is democracy?",
                "answer": "Rule by the people",
            },
            {
                "type": "true_false",
                "question": "India is a democracy.",
                "answer": "True",
            },
            {
                "type": "fill_blank",
                "question": "India is a ____.",
                "answer": "democracy",
            },
        ]

        self.assertEqual(
            deduplicate_list(questions),
            questions,
        )

    def test_deduplicates_questions_by_type_and_text(self):
        questions = [
            {
                "type": "mcq",
                "question": "What is democracy?",
                "answer": "Rule by the people",
            },
            {
                "type": "mcq",
                "question": " what is democracy? ",
                "answer": "People choose representatives",
            },
            {
                "type": "short_answer",
                "question": "What is democracy?",
                "answer": "A system where people participate in government",
            },
        ]

        self.assertEqual(
            deduplicate_list(questions),
            [
                questions[0],
                questions[2],
            ],
        )

    def test_preserves_glossary_term_deduplication(self):
        glossary = [
            {
                "term": "Democracy",
                "definition": "Rule by the people.",
            },
            {
                "term": " democracy ",
                "definition": "Duplicate term.",
            },
        ]

        self.assertEqual(
            deduplicate_list(glossary),
            [
                glossary[0],
            ],
        )


if __name__ == "__main__":
    unittest.main()
