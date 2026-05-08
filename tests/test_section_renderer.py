import unittest

from app.models.chapter import (
    Section,
)
from app.services.section_renderer import (
    render_section,
)


class SectionRendererTests(unittest.TestCase):
    def test_renders_section_hierarchy_and_learning_callouts(self):
        section = Section(
            heading="Three Organs of Government",
            content=(
                "Here is the text rewritten for Class 6 students.\n\n"
                "The government has three organs.\n\n"
                "[VISUAL]\n"
                "TYPE: hierarchy diagram\n"
                "TITLE: Three Organs of Government\n"
                "SHOW:\n"
                "- Legislature makes laws\n"
                "- Executive carries out laws\n"
                "- Judiciary interprets laws\n"
                "[/VISUAL]\n\n"
                "[Visual placeholder: diagram showing checks and balances]\n\n"
                "---\n\n"
                "# Internal Heading"
            ),
            check_your_progress=[
                "Why should one person not hold all powers?",
            ],
            activities=[
                "List three rules your school needs every day.",
            ],
            do_you_know=[
                "Courts can check whether a law is fair.",
            ],
        )

        rendered = render_section(section)

        self.assertIn(
            "### Three Organs of Government",
            rendered,
        )
        self.assertIn(
            "#### Internal Heading",
            rendered,
        )
        self.assertIn(
            "[Visual Placeholder: Three Organs of Government]",
            rendered,
        )
        self.assertNotIn(
            "[VISUAL]",
            rendered,
        )
        self.assertNotIn(
            "Here is the text rewritten",
            rendered,
        )
        self.assertNotIn(
            "---",
            rendered,
        )
        self.assertIn(
            "[Visual Placeholder: diagram showing checks and balances]",
            rendered,
        )
        self.assertIn(
            "**Think and Reflect**",
            rendered,
        )
        self.assertIn(
            "**Try This**",
            rendered,
        )
        self.assertIn(
            "[Activity/Project Box Placeholder]",
            rendered,
        )


if __name__ == "__main__":
    unittest.main()
