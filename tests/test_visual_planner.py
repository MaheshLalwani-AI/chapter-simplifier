import unittest

from app.agents.visual_planner import (
    _insert_visual_after_anchor_block,
)


class VisualPlannerTests(unittest.TestCase):
    def test_inserts_visual_after_anchor_paragraph(self):
        content = (
            "**What is Governance?**\n\n"
            "Governance means making decisions."
        )

        visual_block = (
            "\n\n[VISUAL]\n"
            "TYPE: process diagram\n"
            "TITLE: Governance Process\n"
            "SHOW:\n"
            "- Make decisions\n"
            "[/VISUAL]\n\n"
        )

        updated_content = _insert_visual_after_anchor_block(
            content=content,
            anchor="What is Governance?",
            visual_block=visual_block,
        )

        self.assertIn(
            "**What is Governance?**\n\n[VISUAL]",
            updated_content,
        )
        self.assertIn(
            "[/VISUAL]\n\nGovernance means",
            updated_content,
        )


if __name__ == "__main__":
    unittest.main()
