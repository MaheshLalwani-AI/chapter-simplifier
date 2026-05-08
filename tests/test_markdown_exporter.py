import tempfile
import unittest
from pathlib import Path

from app.models.chapter import (
    Chapter,
    Section,
)
from app.services.markdown_exporter import (
    export_to_markdown,
)


class MarkdownExporterTests(unittest.TestCase):
    def test_exports_fixed_chapter_template(self):
        chapter = Chapter(
            title="Governance",
            subject="Social Science",
            grade=6,
            learning_objectives=[
                "Explain why rules are needed.",
            ],
            sections=[
                Section(
                    heading="Introduction",
                    content="Rules help people live together.",
                    summary=[
                        "Government has three organs.",
                    ],
                )
            ],
        )

        state = {
            "chapter": chapter,
            "ncert_questions": [
                {
                    "question": "What is democracy?",
                    "answer": (
                        "Here is a concise answer.\n\n"
                        "**Answer:** Rule by the people."
                    ),
                }
            ],
            "generated_questions": [
                {
                    "type": "mcq",
                    "question": "Why do we need rules?",
                    "options": [
                        "To create confusion",
                        "To keep order",
                        "To stop learning",
                        "To avoid decisions",
                    ],
                    "answer": "To keep order",
                },
                {
                    "type": "true_false",
                    "question": "Laws can help society.",
                    "answer": "True",
                },
            ],
            "glossary": [
                {
                    "term": "Government",
                    "definition": "A system that makes and enforces laws.",
                }
            ],
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "chapter_output.md"

            export_to_markdown(
                output_path=str(output_path),
                state=state,
            )

            markdown = output_path.read_text(
                encoding="utf-8",
            )

        self.assertTrue(
            markdown.startswith("# Governance")
        )
        self.assertIn(
            "### Introduction",
            markdown,
        )
        self.assertIn(
            "## Chapter at a Glance",
            markdown,
        )
        self.assertIn(
            "### Multiple Choice Questions",
            markdown,
        )
        self.assertIn(
            "> **Answer:** To keep order",
            markdown,
        )
        self.assertIn(
            "> **Answer:** Rule by the people.",
            markdown,
        )
        self.assertNotIn(
            "Here is a concise answer.",
            markdown,
        )
        self.assertNotIn(
            "> **Answer:** **Answer:**",
            markdown,
        )
        self.assertLess(
            markdown.index("## Simplified Chapter"),
            markdown.index("## Chapter at a Glance"),
        )
        self.assertLess(
            markdown.index("## Chapter at a Glance"),
            markdown.index("## NCERT Questions and Answers"),
        )
        self.assertLess(
            markdown.index("## Additional Practice Questions"),
            markdown.index("## Glossary"),
        )


if __name__ == "__main__":
    unittest.main()
