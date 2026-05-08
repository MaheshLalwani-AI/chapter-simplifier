from app.graphs.state import ChapterSimplifierState
from app.models.question_output import (
    QuestionOutput,
)
from app.services.chunking import chunk_text
from app.services.llm_client import LLMClient
from app.services.deduplication import (
    deduplicate_list,
)

llm = LLMClient()


def question_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates additional practice questions.
    """

    chapter = state["chapter"]

    generated_questions = []

    try:
        for section in chapter.sections:

            chunks = chunk_text(
                section.content
            )

            for chunk in chunks:

                prompt = f"""
Generate additional educational practice questions.

Generate:
- 2 MCQs
- 2 short-answer questions
- 1 true/false question

Suitable for Class 6 students.

Text:
{chunk}
"""

                result = (
                    llm.generate_structured(
                        prompt=prompt,
                        response_model=QuestionOutput,
                    )
                )

                generated_questions.extend(
                    [
                        item.model_dump()
                        for item in result.items
                    ]
                )
        generated_questions = (deduplicate_list(generated_questions))
        state["generated_questions"] = (
            generated_questions
        )
        
        state["current_step"] = (
            "question_generation_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "question_generation_failed"
        )

    return state