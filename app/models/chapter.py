from typing import List, Optional

from pydantic import BaseModel, Field


class VisualPlaceholder(BaseModel):
    """
    Represents a future visual/diagram opportunity.
    """

    title: str = Field(
        ...,
        description="Short title for the visual.",
    )

    visual_type: str = Field(
        ...,
        description=(
            "Type of visual needed "
            "(diagram, flowchart, infographic, map, etc.)"
        ),
    )

    description: str = Field(
        ...,
        description="Explanation of what the visual should show.",
    )


class Concept(BaseModel):
    """
    Smallest meaningful educational unit.
    """

    title: str = Field(
        ...,
        description="Concept title.",
    )

    explanation: Optional[str] = Field(
        default=None,
        description="Concept explanation.",
    )


class Section(BaseModel):
    """
    Chapter subsection.
    """

    heading: str = Field(
        ...,
        description="Section heading.",
    )
    
    section_type: str = "content"

    content: str = Field(
        ...,
        description="Section content.",
    )

    concepts: List[Concept] = Field(
        default_factory=list,
    )

    visuals: List[VisualPlaceholder] = Field(
        default_factory=list,
        description="Suggested visuals for this section.",
    )

    check_your_progress: List[str] = Field(
        default_factory=list,
        description=(
            "Quick formative assessment questions."
        ),
    )

    do_you_know: List[str] = Field(
        default_factory=list,
        description=(
            "Interesting educational enrichment facts."
        ),
    )

    summary: List[str] = Field(
        default_factory=list,
        description=(
            "Key takeaway summary points."
        ),
    )

    activities: List[str] = Field(
        default_factory=list,
        description=(
            "Hands-on educational activities."
        ),
    )


class Chapter(BaseModel):
    """
    Canonical workflow chapter structure.
    """

    title: str = Field(
        ...,
        description="Chapter title.",
    )

    subject: str = Field(
        ...,
        description="Subject name.",
    )

    grade: int = Field(
        ...,
        ge=1,
        le=12,
        description="School grade.",
    )

    board: str = Field(
        default="NCERT",
        description="Educational board.",
    )

    learning_objectives: List[str] = Field(
        default_factory=list,
        description=(
            "Chapter-level learning outcomes."
        ),
    )

    sections: List[Section] = Field(
        default_factory=list,
    )