from typing import List, Optional, TypedDict

from app.models.chapter import Chapter


class ChapterSimplifierState(TypedDict):
    """
    Global workflow state shared across LangGraph nodes.
    """

    # Raw extracted chapter text
    raw_text: str

    # Structured chapter object
    chapter: Optional[Chapter]

    # Simplified output
    simplified_content: Optional[str]

    # Visual planning
    visual_suggestions: Optional[List[str]]

    # Glossary
    glossary: Optional[List[dict]]

    # Original textbook questions
    ncert_questions: Optional[List[dict]]

    # AI-generated questions
    generated_questions: Optional[List[dict]]

    # Summary
    chapter_summary: Optional[str]

    # QA
    qa_report: Optional[dict]

    # Workflow metadata
    current_step: Optional[str]

    errors: Optional[List[str]]