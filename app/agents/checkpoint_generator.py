from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient


llm = LLMClient()


def checkpoint_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates 'Check Your Progress'
    formative assessment blocks.
    """

    chapter = state["chapter"]

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational assessment designer.

Generate 3 short 'Check Your Progress'
questions for Class 6 students.

The questions should:
- test understanding
- encourage reflection
- be concise
- avoid repetition

Return ONLY plain text questions,
one per line.

Section:
{section.content}
"""

            response = llm.generate(
                prompt=prompt,
                temperature=0.2,
            )

            questions = [
                line.strip("- ").strip()
                for line in response.splitlines()
                if line.strip()
            ]

            section.check_your_progress = (
                questions[:3]
            )

        state["chapter"] = chapter

        state["current_step"] = (
            "checkpoint_generation_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "checkpoint_generation_failed"
        )

    return state