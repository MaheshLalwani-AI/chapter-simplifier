import re

from app.models.chapter import (
    Section,
)


VISUAL_BLOCK_RE = re.compile(
    r"\[VISUAL\]\s*"
    r"TYPE:\s*(?P<visual_type>[^\n]+)\n"
    r"TITLE:\s*(?P<title>[^\n]+)\n"
    r"SHOW:\s*\n"
    r"(?P<items>.*?)"
    r"\[/VISUAL\]",
    re.IGNORECASE | re.DOTALL,
)

HEADING_RE = re.compile(
    r"^(#{1,6})\s+(.*)$",
    re.MULTILINE,
)

PLAIN_VISUAL_PLACEHOLDER_RE = re.compile(
    r"^\s*\[Visual placeholder:\s*(?P<title>.*?)\]\s*$",
    re.IGNORECASE | re.MULTILINE,
)

MODEL_PREAMBLE_RE = re.compile(
    r"^\s*Here is (the )?(text|simplified version).*?\.\s*$",
    re.IGNORECASE,
)

SEMANTIC_SPLIT_PATTERNS = [
    r"\bFor example\b",
    r"\bHowever\b",
    r"\bBut\b",
    r"\bImagine\b",
    r"\bSuppose\b",
    r"\bIn contrast\b",
    r"\bAs a result\b",
    r"\bThis means\b",
    r"\bIn India\b",
    r"\bLet us\b",
]


def _clean_text(
    value,
    fallback: str = "",
) -> str:

    text = (
        str(value).strip()
        if value is not None
        else ""
    )

    return text or fallback


def _heading_prefix(
    level: int,
) -> str:

    bounded_level = min(
        max(level, 1),
        6,
    )

    return "#" * bounded_level


def _normalize_content_headings(
    content: str,
    minimum_level: int,
) -> str:

    def replace_heading(
        match,
    ):

        heading_text = (
            match.group(2).strip()
        )

        if not heading_text:
            return match.group(0)

        return (
            f"{_heading_prefix(minimum_level)} "
            f"{heading_text}"
        )

    return HEADING_RE.sub(
        replace_heading,
        content,
    )


def _parse_visual_items(
    raw_items: str,
) -> list[str]:

    items = []

    for line in raw_items.splitlines():

        item = line.strip()

        if not item:
            continue

        if item.startswith("-"):
            item = item[1:].strip()

        if item:
            items.append(item)

    return items


def _render_visual_placeholder(
    title: str,
    visual_type: str,
    items: list[str] | None = None,
    description: str | None = None,
) -> str:

    title = _clean_text(
        title,
        "Untitled Visual",
    )

    visual_type = _clean_text(
        visual_type,
        "visual",
    )

    lines = []

    lines.append("> ---")
    lines.append(
        f"> **[Visual Placeholder: {title}]**"
    )
    lines.append(
        f"> Type: {visual_type}"
    )

    if description:

        lines.append(">")
        lines.append(
            f"> {description}"
        )

    if items:

        lines.append(">")
        lines.append("> Should show:")

        for item in items:

            lines.append(
                f"> - {item}"
            )

    lines.append("> ---")

    return "\n".join(lines)


def _replace_visual_blocks(
    content: str,
) -> str:

    def replace_visual(
        match,
    ):

        return (
            "\n\n"
            + _render_visual_placeholder(
                title=match.group("title"),
                visual_type=match.group(
                    "visual_type"
                ),
                items=_parse_visual_items(
                    match.group("items")
                ),
            )
            + "\n\n"
        )

    return VISUAL_BLOCK_RE.sub(
        replace_visual,
        content,
    )


def _replace_plain_visual_placeholders(
    content: str,
) -> str:

    def replace_visual(
        match,
    ):

        return (
            "\n\n"
            + _render_visual_placeholder(
                title=match.group("title"),
                visual_type="diagram",
            )
            + "\n\n"
        )

    return PLAIN_VISUAL_PLACEHOLDER_RE.sub(
        replace_visual,
        content,
    )


def _remove_model_artifacts(
    content: str,
) -> str:

    cleaned_lines = []

    for line in content.splitlines():

        stripped_line = line.strip()

        if MODEL_PREAMBLE_RE.match(
            stripped_line
        ):
            continue

        cleaned_lines.append(line)

    return "\n".join(
        cleaned_lines
    ).strip()


def _split_into_learning_paragraphs(
    content: str,
) -> str:

    paragraphs = []

    raw_paragraphs = re.split(
        r"\n\s*\n",
        content,
    )

    for paragraph in raw_paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if paragraph.startswith(">"):
            paragraphs.append(paragraph)
            continue

        sentences = re.split(
            r"(?<=[.!?])\s+",
            paragraph,
        )

        current = []

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            should_split = any(
                re.search(
                    pattern,
                    sentence,
                    re.IGNORECASE,
                )
                for pattern in SEMANTIC_SPLIT_PATTERNS
            )

            if (
                should_split
                and current
            ):
                paragraphs.append(
                    " ".join(current).strip()
                )
                current = []

            current.append(sentence)

        if current:
            paragraphs.append(
                " ".join(current).strip()
            )

    return "\n\n".join(paragraphs)


def _prepare_section_content(
    content: str,
    minimum_heading_level: int,
) -> str:

    content = _replace_visual_blocks(
        content
    )

    content = (
        _replace_plain_visual_placeholders(
            content
        )
    )

    content = _remove_model_artifacts(
        content
    )

    content = _normalize_content_headings(
        content,
        minimum_level=minimum_heading_level,
    )

    content = _split_into_learning_paragraphs(
        content
    )

    return content.strip()


def _render_section_visuals(
    section: Section,
) -> list[str]:

    rendered_visuals = []

    for visual in section.visuals:

        rendered_visuals.append(
            _render_visual_placeholder(
                title=getattr(
                    visual,
                    "title",
                    "",
                ),
                visual_type=getattr(
                    visual,
                    "visual_type",
                    "",
                ),
                description=getattr(
                    visual,
                    "description",
                    "",
                ),
            )
        )

    return rendered_visuals


def _render_callout(
    title: str,
    items: list[str],
    label: str | None = None,
    limit: int | None = None,
) -> str:

    cleaned_items = [
        _clean_text(item)
        for item in items[:limit]
        if _clean_text(item)
    ]

    if not cleaned_items:
        return ""

    lines = []

    lines.append(
        f"> ### {title}"
    )

    if label:

        lines.append(">")
        lines.append(
            f"> {label}"
        )

    lines.append(">")

    for item in cleaned_items:

        lines.append(
            f"> - {item}"
        )

    return "\n".join(lines)


def _fallback_checkpoint(
    section: Section,
) -> str:

    heading = _clean_text(
        section.heading,
        "this idea",
    )

    heading_lower = heading.lower()

    if "organ" in heading_lower:

        return (
            "Why might it be risky if one group "
            "controlled law-making, law enforcement, "
            "and the courts?"
        )

    if (
        "level" in heading_lower
        or "tier" in heading_lower
    ):

        return (
            "Which level of government should solve "
            "a problem in your neighborhood first, "
            "and why?"
        )

    if "democracy" in heading_lower:

        return (
            "Why is voting an important way for "
            "people to share power?"
        )

    return (
        "What might happen in a community if people "
        "did not follow shared rules?"
    )


def render_section(
    section: Section,
    heading_level: int = 3,
) -> str:
    """
    Render textbook section into markdown.
    """

    section.heading = (
        section.heading or ""
    )

    section.content = (
        section.content or ""
    )

    section.check_your_progress = (
        section.check_your_progress
        or []
    )

    section.do_you_know = (
        section.do_you_know
        or []
    )

    section.summary = (
        section.summary
        or []
    )

    section.activities = (
        section.activities
        or []
    )

    lines = []

    lines.append(
        (
            f"{_heading_prefix(heading_level)} "
            f"{section.heading}"
        )
    )

    lines.append("")

    content = _prepare_section_content(
        section.content,
        minimum_heading_level=heading_level + 1,
    )

    if content:

        lines.append(content)
        lines.append("")

    for visual_placeholder in _render_section_visuals(
        section
    ):

        lines.append("")
        lines.append(
            visual_placeholder
        )
        lines.append("")

    checkpoint_items = (
        section.check_your_progress
        or [
            _fallback_checkpoint(
                section
            )
        ]
    )

    if len(checkpoint_items) > 0:

        checkpoint = _render_callout(
            title="Think and Reflect",
            items=checkpoint_items,
            limit=1,
        )

        if checkpoint:

            lines.append(checkpoint)
            lines.append("")

    if section.activities:

        activity = _render_callout(
            title="Try This",
            items=section.activities,
            label="[Activity/Project Box Placeholder]",
            limit=1,
        )

        if activity:

            lines.append(activity)
            lines.append("")

    if section.do_you_know:

        fact_box = _render_callout(
            title="Do You Know?",
            items=section.do_you_know,
            limit=1,
        )

        if fact_box:

            lines.append(fact_box)
            lines.append("")

    return "\n".join(lines).strip()


def render_callout(
    title: str,
    items: list[str],
    label: str | None = None,
) -> str:
    """
    Reusable chapter-level callout.
    """

    return _render_callout(
        title=title,
        items=items,
        label=label,
    )