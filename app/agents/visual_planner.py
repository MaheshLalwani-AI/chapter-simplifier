from app.graphs.state import ChapterSimplifierState
from app.models.chapter import VisualPlaceholder
from app.services.llm_client import LLMClient


llm = LLMClient()


def visual_planner_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Plans and injects inline educational visuals.
    """

    chapter = state["chapter"]

    updated_sections = []

    visual_summaries = []

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational visual designer.

Identify 1 or 2 places where a visual
would significantly improve understanding.

Return concise visual placeholder descriptions.

Section:
{section.content}
"""

            response = llm.generate(
                prompt=prompt,
                temperature=0.2,
            )

            placeholder = VisualPlaceholder(
                title=f"{section.heading} Visual",
                visual_type="diagram",
                description=response,
            )

            section.visuals.append(
                placeholder
            )

            # Inject inline placeholder
            inline_placeholder = f"""

[VISUAL_PLACEHOLDER]
TYPE: {placeholder.visual_type}

DESCRIPTION:
{placeholder.description}
[/VISUAL_PLACEHOLDER]

"""

            section.content += (
                inline_placeholder
            )

            visual_summaries.append(
                f"{section.heading}: "
                f"{placeholder.description}"
            )

            updated_sections.append(
                section
            )

        chapter.sections = updated_sections

        state["chapter"] = chapter

        state["visual_suggestions"] = (
            visual_summaries
        )

        state["current_step"] = (
            "visual_planning_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "visual_planning_failed"
        )

    return state