from app.graphs.state import (
    ChapterSimplifierState,
)

from app.models.question_output import (
    FillBlankList,
    MCQList,
    ShortAnswerList,
    TrueFalseList,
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


QUESTION_RESPONSE_MODELS = {
    "true_false": TrueFalseList,
    "fill_blank": FillBlankList,
    "short_answer": ShortAnswerList,
}

QUESTION_TYPE_INSTRUCTIONS = {
    "true_false": (
        "- each answer must be exactly True or False"
    ),
    "fill_blank": (
        "- every question must contain exactly one blank written as ____"
    ),
    "short_answer": (
        "- answers should be one concise sentence"
    ),
}


BLOOM_GUIDELINES = """
Bloom's Taxonomy Distribution:
- Around 40% should test recall and understanding
- Around 40% should test application of ideas
- Around 20% should test reasoning, thinking, or analysis

Avoid making all questions definition-based.
Include a healthy mix of:
- factual recall
- real-life application
- reasoning
- comparison
- cause/effect
"""


def generate_mcqs(
    content: str,
):
    """
    Structured MCQ generation.
    """

    prompt = f"""
Generate 3 to 5 MCQs for Class 6 students.

IMPORTANT:
- exactly 4 options
- concise
- educational
- avoid repeated questions
- cover different parts of the chapter
- include easy, medium, and slightly challenging questions

{BLOOM_GUIDELINES}

Text:
{content}
"""

    def generation_operation():

        return llm.generate_structured(
            prompt=prompt,
            response_model=MCQList,
        )

    result = retry_operation(
        generation_operation,
        retries=2,
        delay=1,
    )

    questions = []

    for item in result.items:

        question = item.model_dump()

        question["type"] = "mcq"

        questions.append(
            question
        )

    return questions


def generate_simple_questions(
    content: str,
    question_type: str,
):
    """
    Structured generation for:
    - true_false
    - fill_blank
    - short_answer
    """

    response_model = QUESTION_RESPONSE_MODELS[
        question_type
    ]

    type_instruction = QUESTION_TYPE_INSTRUCTIONS[
        question_type
    ]

    readable_type = (
        question_type.replace(
            "_",
            " ",
        )
    )

    prompt = f"""
Generate 3 to 5 {readable_type} questions
for Class 6 students.

IMPORTANT:
- concise
- educational
- no explanations
- avoid repeated questions
- cover different parts of the chapter
- include a mix of easy, medium, and reasoning-based questions
- return valid structured output

{type_instruction}

{BLOOM_GUIDELINES}

Text:
{content}
"""

    def generation_operation():

        return llm.generate_structured(
            prompt=prompt,
            response_model=response_model,
        )

    result = retry_operation(
        generation_operation,
        retries=2,
        delay=1,
    )

    questions = []

    for item in result.items:

        question = item.model_dump()

        question["type"] = question_type

        questions.append(
            question
        )

    return questions


def question_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Hybrid assessment generation
    using full chapter context.
    """

    content = state[
        "simplified_content"
    ]

    generated_questions = []

    errors = (
        state.get("errors")
        or []
    )

    try:

        # MCQs
        try:

            generated_questions.extend(
                generate_mcqs(
                    content
                )
            )

        except Exception as error:

            errors.append(
                f"MCQ generation failed: {error}"
            )

        # True / False
        try:

            generated_questions.extend(
                generate_simple_questions(
                    content,
                    "true_false",
                )
            )

        except Exception as error:

            errors.append(
                (
                    "True/False generation "
                    f"failed: {error}"
                )
            )

        # Fill in the blanks
        try:

            generated_questions.extend(
                generate_simple_questions(
                    content,
                    "fill_blank",
                )
            )

        except Exception as error:

            errors.append(
                (
                    "Fill blank generation "
                    f"failed: {error}"
                )
            )

        # Short Answers
        try:

            generated_questions.extend(
                generate_simple_questions(
                    content,
                    "short_answer",
                )
            )

        except Exception as error:

            errors.append(
                (
                    "Short answer generation "
                    f"failed: {error}"
                )
            )

        generated_questions = (
            deduplicate_list(
                generated_questions
            )
        )

        if not generated_questions:

            raise ValueError(
                "No questions generated."
            )

        state["generated_questions"] = (
            generated_questions
        )

        state["errors"] = (
            errors
        )

        state["current_step"] = (
            "question_generation_completed"
        )

    except Exception as error:

        errors.append(
            f"Question generation failed: {error}"
        )

        state["errors"] = (
            errors
        )

        state["current_step"] = (
            "question_generation_failed"
        )

    return state