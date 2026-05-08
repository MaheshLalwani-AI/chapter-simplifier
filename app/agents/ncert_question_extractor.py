import re

from app.graphs.state import ChapterSimplifierState


def ncert_question_extractor_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Extracts original NCERT textbook questions.
    """

    raw_text = state["raw_text"]

    try:
        questions = []

        # Find question section
        match = re.search(
            r"Questions, activities and projects(.*)",
            raw_text,
            flags=re.DOTALL | re.IGNORECASE,
        )

        if match:
            question_block = match.group(1)

            extracted_questions = re.findall(
                r"\d+\.\s+(.*?)(?=\n\d+\.|\Z)",
                question_block,
                flags=re.DOTALL,
            )

            questions = [
                q.strip()
                for q in extracted_questions
            ]

        state["ncert_questions"] = questions

        state["current_step"] = (
            "ncert_question_extraction_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "ncert_question_extraction_failed"
        )

    return state