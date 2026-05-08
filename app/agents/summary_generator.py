from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient


llm = LLMClient()


def summary_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates section summaries.
    """

    chapter = state["chapter"]

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational summarization expert.

Generate 3 to 5 concise summary points
for Class 6 students.

The summary should:
- reinforce key concepts
- support revision
- preserve educational meaning
- use simple language

Return ONLY plain text bullet points,
one per line.

Section:
{section.content}
"""

            response = llm.generate(
                prompt=prompt,
                temperature=0.2,
            )

            summary_points = [
                line.strip("- ").strip()
                for line in response.splitlines()
                if line.strip()
            ]

            section.summary = (
                summary_points[:5]
            )

        state["chapter"] = chapter

        state["current_step"] = (
            "summary_generation_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "summary_generation_failed"
        )

    return state