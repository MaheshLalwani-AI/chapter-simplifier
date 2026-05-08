from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient
from app.services.deduplication import (
    deduplicate_list,
)

llm = LLMClient()


def activity_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates educational activities.
    """

    chapter = state["chapter"]

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational activity designer.

Generate 2 simple educational activities
for Class 6 students.

The activities should:
- connect to real life
- encourage thinking
- encourage observation or discussion
- be age appropriate
- require minimal materials

Return ONLY plain text activities,
one per line.

Section:
{section.content}
"""

            response = llm.generate(
                prompt=prompt,
                temperature=0.3,
            )

            activities = [
                line.strip("- ").strip()
                for line in response.splitlines()
                if line.strip()
            ]

            section.activities = (deduplicate_list(activities)[:2])

        state["chapter"] = chapter

        state["current_step"] = (
            "activity_generation_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "activity_generation_failed"
        )

    return state