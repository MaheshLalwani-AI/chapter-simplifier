from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient


llm = LLMClient()


def learning_objective_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates chapter-level learning objectives.
    """

    chapter = state["chapter"]

    try:
        combined_content = "\n\n".join(
            [
                section.content
                for section in (
                    chapter.sections
                )
            ]
        )

        prompt = f"""
You are an educational curriculum designer.

Generate 5 learning objectives
for Class 6 students.

The objectives should describe
what students will understand
after completing this chapter.

Use action-oriented educational language.

Return ONLY plain text objectives,
one per line.

Chapter:
{combined_content}
"""

        response = llm.generate(
            prompt=prompt,
            temperature=0.2,
        )

        objectives = [
            line.strip("- ").strip()
            for line in response.splitlines()
            if line.strip()
        ]

        chapter.learning_objectives = (
            objectives[:5]
        )

        state["chapter"] = chapter

        state["current_step"] = (
            "learning_objective_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Learning objective generation failed: {error}"
        )

        state["current_step"] = (
            "learning_objective_generation_failed"
        )

    return state