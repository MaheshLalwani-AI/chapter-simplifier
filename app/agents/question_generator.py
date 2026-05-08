from app.graphs.state import (
    ChapterSimplifierState,
)
from app.models.question_output import (
    QuestionOutput,
)
from app.services.deduplication import (
    deduplicate_list,
)
from app.services.llm_client import (
    LLMClient,
)
from app.services.retry_handler import (
    retry_operation,
)


llm = LLMClient()


def question_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates structured NEP/NCF-style assessments.
    """

    chapter = state["chapter"]

    generated_questions = []

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational assessment expert.

Generate:
- 3 MCQ
- 5 true/false
- 5 fill-in-the-blank
- 5 short-answer question

Suitable for Class 6 students.

IMPORTANT:
- follow NEP 2020 / NCF 2023 style
- focus on understanding
- avoid repetition
- keep questions concise
- keep answer options short

For MCQs:
- provide exactly 4 options

Question Types:
- mcq
- true_false
- fill_blank
- short_answer

Section:
{section.content}
"""

            def generation_operation():

                return llm.generate_structured(
                    prompt=prompt,
                    response_model=QuestionOutput,
                )

            result = retry_operation(
                generation_operation,
                retries=3,
                delay=2,
            )

            generated_questions.extend(
                [
                    item.model_dump()
                    for item in result.items
                ]
            )

        generated_questions = (
            deduplicate_list(
                generated_questions
            )
        )

        state["generated_questions"] = (
            generated_questions
        )

        state["current_step"] = (
            "question_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Question generation failed: {error}"
        )

        state["current_step"] = (
            "question_generation_failed"
        )

    return state