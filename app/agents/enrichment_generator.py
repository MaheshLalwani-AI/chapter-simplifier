from app.graphs.state import (
    ChapterSimplifierState,
)

from app.models.enrichment_output import (
    EnrichmentOutput,
)

from app.services.llm_client import (
    LLMClient,
)

from app.services.retry_handler import (
    retry_operation,
)


llm = LLMClient()


def enrichment_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates educational enrichments
    in a single optimized pass.
    """

    chapter = state["chapter"]

    try:
        for section in (
            chapter.sections
        ):

            prompt = f"""
You are an NCERT educational enrichment expert.

Generate:

1. Summary
- 3 concise bullet points

2. Check Your Progress
- 3 understanding questions

3. Do You Know
- 2 highly relevant facts

4. Activities
- 2 short classroom/home activities

IMPORTANT:
- concise output
- grade 6 level
- no long explanations
- no repetition
- educationally relevant

Section:
{section.content}
"""

            def generation_operation():

                return llm.generate_structured(
                    prompt=prompt,
                    response_model=EnrichmentOutput,
                )

            result = retry_operation(
                generation_operation,
                retries=3,
                delay=2,
            )

            section.summary = (
                result.summary
            )

            section.check_your_progress = (
                result.check_your_progress
            )

            section.do_you_know = (
                result.do_you_know
            )

            section.activities = (
                result.activities
            )

        state["chapter"] = chapter

        state["current_step"] = (
            "enrichment_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Enrichment generation failed: {error}"
        )

        state["current_step"] = (
            "enrichment_generation_failed"
        )

    return state