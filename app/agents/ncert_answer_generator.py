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


def ncert_answer_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates concise answers
    for NCERT questions.
    """

    questions = (
        state.get("ncert_questions")
        or []
    )

    try:
        for item in questions:

            question = item["question"]

            prompt = f"""
You are an NCERT answer-writing expert.

Generate a concise,
grade-appropriate answer
for a Class 6 student.

IMPORTANT:
- keep answer concise
- keep answer factual
- preserve textbook intent
- avoid unnecessary detail

Question:
{question}
"""

            def generation_operation():

                return llm.generate(
                    prompt=prompt,
                    temperature=0.2,
                )

            answer = retry_operation(
                generation_operation,
                retries=3,
                delay=2,
            )

            item["answer"] = answer.strip()

        state["ncert_questions"] = (
            questions
        )

        state["current_step"] = (
            "ncert_answer_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"NCERT answer generation failed: {error}"
        )

        state["current_step"] = (
            "ncert_answer_generation_failed"
        )

    return state