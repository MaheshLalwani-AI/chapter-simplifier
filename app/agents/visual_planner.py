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


def _visual_type_for_heading(
    heading: str,
) -> str:
    heading_lower = heading.lower()

    if (
        "level" in heading_lower
        or "organ" in heading_lower
        or "tier" in heading_lower
    ):
        return "hierarchy diagram"

    if (
        "democracy" in heading_lower
        or "compare" in heading_lower
    ):
        return "comparison diagram"

    return "process diagram"


def _fallback_visual_for_section(
    section,
) -> VisualOutput:
    heading = (
        section.heading
        or "Section"
    )

    items = [
        f"Key idea: {heading}",
        "Important terms and examples",
        "How the idea works in daily life",
    ]

    return VisualOutput(
        anchor_text=heading,
        visual_type=_visual_type_for_heading(
            heading
        ),
        title=f"{heading} Overview",
        items=items,
    )


def _build_visual_block(
    result: VisualOutput,
) -> str:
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
        "[/VISUAL]\n\n"
    )

    return visual_block


def _insert_visual_after_anchor_block(
    content: str,
    anchor: str,
    visual_block: str,
) -> str:
    """
    Insert visuals after the paragraph or line containing the anchor.
    """

    if not content:
        return visual_block.strip()

    anchor_index = (
        content.find(anchor)
        if anchor
        else -1
    )

    if anchor_index == -1:
        return (
            content.rstrip()
            + visual_block
        )

    paragraph_end = content.find(
        "\n\n",
        anchor_index,
    )

    line_end = content.find(
        "\n",
        anchor_index,
    )

    if paragraph_end != -1:
        insert_at = paragraph_end
    elif line_end != -1:
        insert_at = line_end
    else:
        insert_at = len(content)

    return (
        content[:insert_at].rstrip()
        + visual_block
        + content[insert_at:].lstrip("\n")
    )


def visual_planner_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates inline educational visuals.
    """

    chapter = state["chapter"]

    errors = (
        state.get("errors")
        or []
    )

    try:
        for section in (
            chapter.sections
        ):

            try:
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

            except Exception:
                result = _fallback_visual_for_section(
                    section
                )

            anchor = (
                result.anchor_text.strip()
            )

            section.content = _insert_visual_after_anchor_block(
                section.content,
                anchor,
                _build_visual_block(
                    result
                ),
            )

        state["chapter"] = chapter

        state["errors"] = errors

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
