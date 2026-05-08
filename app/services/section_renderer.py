from app.models.chapter import (
    Section,
)


def render_section(
    section: Section,
) -> str:
    """
    Render a textbook section into markdown.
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

    # Heading
    lines.append(
        f"# {section.heading}\n"
    )

    # Main content
    lines.append(
        section.content
    )

    # Check Your Progress
    if section.check_your_progress:

        lines.append(
            "\n## Check Your Progress\n"
        )

        for question in (
            section.check_your_progress
        ):
            lines.append(
                f"- {question}"
            )

    # Do You Know
    if section.do_you_know:

        lines.append(
            "\n## Do You Know?\n"
        )

        for fact in (
            section.do_you_know
        ):
            lines.append(
                f"- {fact}"
            )

    # Summary
    if section.summary:

        lines.append(
            "\n## Summary\n"
        )

        for point in (
            section.summary
        ):
            lines.append(
                f"- {point}"
            )

    # Activities
    if section.activities:

        lines.append(
            "\n## Activities\n"
        )

        for activity in (
            section.activities
        ):
            lines.append(
                f"- {activity}"
            )

    return "\n".join(lines)