from app.graphs.state import (
    ChapterSimplifierState,
)

from app.models.visual_output import (
    VisualOutput,
)

from app.services.llm_client import (
    LLMClient,
)

from app.services.retry_handler import (
    retry_operation,
)


llm = LLMClient()


def visual_planner_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates inline educational visuals.
    """

    chapter = state["chapter"]

    try:
        for section in (
            chapter.sections
        ):

            prompt = f"""
You are an educational visual planner.

Generate ONE inline visual placeholder.

IMPORTANT:
- choose an important concept
- select exact anchor text
- visual must help understanding
- concise output only

Allowed visual types:
- flowchart
- comparison diagram
- hierarchy diagram
- process diagram
- timeline
- table

Section:
{section.content}
"""

            def generation_operation():

                return llm.generate_structured(
                    prompt=prompt,
                    response_model=VisualOutput,
                )

            result = retry_operation(
                generation_operation,
                retries=2,
                delay=1,
            )

            visual_block = (
                "\n\n"
                "[VISUAL]\n"
                f"TYPE: {result.visual_type}\n"
                f"TITLE: {result.title}\n"
                "SHOW:\n"
            )

            for item in result.items:

                visual_block += (
                    f"- {item}\n"
                )

            visual_block += (
                "[/VISUAL]\n"
            )

            anchor = (
                result.anchor_text.strip()
            )

            if anchor in section.content:

                section.content = (
                    section.content.replace(
                        anchor,
                        anchor + visual_block,
                        1,
                    )
                )

        state["chapter"] = chapter

        state["current_step"] = (
            "visual_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Visual generation failed: {error}"
        )

        state["current_step"] = (
            "visual_generation_failed"
        )

    return state