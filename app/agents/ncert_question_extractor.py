import re

from app.graphs.state import (
    ChapterSimplifierState,
)

from app.services.text_cleaner import (
    clean_extracted_text,
)


def ncert_question_extractor_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Extracts original NCERT questions.
    """

    raw_text = clean_extracted_text(
    state["raw_text"]
)

    try:
        extracted_questions = []

        match = re.search(
            r"Questions, activities and projects(.*)",
            raw_text,
            flags=re.DOTALL | re.IGNORECASE,
        )

        if match:

            question_block = match.group(1)

            questions = re.findall(
                r"\d+\.\s+(.*?)(?=\n\d+\.|\Z)",
                question_block,
                flags=re.DOTALL,
            )

            for question in questions:

                extracted_questions.append(
                    {
                        "question": question.strip(),
                        "answer": "",
                    }
                )

        state["ncert_questions"] = (
            extracted_questions
        )

        state["current_step"] = (
            "ncert_question_extraction_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"NCERT extraction failed: {error}"
        )

        state["current_step"] = (
            "ncert_question_extraction_failed"
        )

    return state