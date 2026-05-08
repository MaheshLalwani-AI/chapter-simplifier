from app.graphs.state import (
    ChapterSimplifierState,
)

from app.models.question_output import (
    FillBlankQuestion,
    MCQQuestion,
    ShortAnswerQuestion,
    TrueFalseQuestion,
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


def generate_structured_question(
    prompt: str,
    schema,
):
    """
    Generate structured question.
    """

    def generation_operation():

        return llm.generate_structured(
            prompt=prompt,
            response_model=schema,
        )

    return retry_operation(
        generation_operation,
        retries=2,
        delay=1,
    ).model_dump()


def question_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates reliable assessment diversity.
    """

    chapter = state["chapter"]

    generated_questions = []

    try:
        for section in (
            chapter.sections
        ):

            content = section.content

            # MCQ
            mcq_prompt = f"""
Generate THREE MCQ for Class 6 students.

IMPORTANT:
- exactly 4 options
- concise
- educational

Text:
{content}
"""

            generated_questions.append(
                generate_structured_question(
                    mcq_prompt,
                    MCQQuestion,
                )
            )

            # TRUE FALSE
            tf_prompt = f"""
Generate THREE true/false question
for Class 6 students.

IMPORTANT:
- answer must be:
True or False

Text:
{content}
"""

            generated_questions.append(
                generate_structured_question(
                    tf_prompt,
                    TrueFalseQuestion,
                )
            )

            # FILL BLANK
            fill_prompt = f"""
Generate THREE fill-in-the-blank question
for Class 6 students.

IMPORTANT:
- only one blank
- concise

Text:
{content}
"""

            generated_questions.append(
                generate_structured_question(
                    fill_prompt,
                    FillBlankQuestion,
                )
            )

            # SHORT ANSWER
            short_prompt = f"""
Generate THREE short-answer question
for Class 6 students.

IMPORTANT:
- concise
- educational

Text:
{content}
"""

            generated_questions.append(
                generate_structured_question(
                    short_prompt,
                    ShortAnswerQuestion,
                )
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