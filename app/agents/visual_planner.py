from app.graphs.state import (
    ChapterSimplifierState,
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
    Generates concise inline visual placeholders.
    """

    chapter = state["chapter"]

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational visual planner.

Generate ONLY ONE concise visual placeholder.

IMPORTANT:
- keep output very short
- maximum 5 lines
- no long explanations
- no educational essays
- no markdown
- no bullet overload

FORMAT:

TYPE: <diagram/flowchart/table/timeline>

TITLE: <short title>

SHOW:
- item 1
- item 2
- item 3

Text:
{section.content}
"""

            def generation_operation():

                return llm.generate(
                    prompt=prompt,
                    temperature=0.2,
                )

            visual = retry_operation(
                generation_operation,
                retries=3,
                delay=2,
            )

            section.content += (
                "\n\n[VISUAL]\n"
                f"{visual.strip()}\n"
                "[/VISUAL]"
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