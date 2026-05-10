from app.graphs.chapter_graph import (
    build_chapter_graph,
)

from app.services.pdf_loader import (
    extract_text_from_pdf,
)

from app.services.text_cleaner import (
    clean_extracted_text,
)

from app.services.markdown_exporter import (
    export_to_markdown,
)


def main():
    """
    Entry point for the Chapter Simplifier workflow.
    """

    pdf_path = (
        "data/sample_chapters/"
        "Social_Science_Chapter_10.pdf"
    )

    raw_text = extract_text_from_pdf(
        pdf_path
    )

    cleaned_text = clean_extracted_text(
        raw_text
    )

    graph = build_chapter_graph()

    initial_state = {
        "raw_text": cleaned_text,
        "chapter": None,
        "simplified_content": None,
        "key_points": None,
        "glossary": None,
        "practice_questions": None,
        "visual_suggestions": None,
        "chapter_summary": None,
        "qa_report": None,
        "current_step": None,
        "errors": None,
    }

    result = graph.invoke(
        initial_state
    )

    print("\nCURRENT STEP:")
    print(
        result.get("current_step")
    )

    print("\nERRORS:")
    print(
        result.get("errors")
    )

    if result.get("chapter") is None:

        print(
            "\nWorkflow failed before "
            "chapter generation."
        )

        return

    export_to_markdown(
        state=result,
        output_path=(
            "exports/chapter_output.md"
        ),
    )


if __name__ == "__main__":
    main()