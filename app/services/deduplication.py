import json


def _deduplication_marker(
    item,
) -> str:
    """
    Build a stable marker for known generated item shapes.
    """

    if not isinstance(
        item,
        dict,
    ):
        return (
            str(item)
            .strip()
            .lower()
        )

    if item.get("term"):
        term = (
            str(item["term"])
            .strip()
            .lower()
        )

        return (
            "term:"
            f"{term}"
        )

    if item.get("question"):
        question_type = (
            str(item.get("type", ""))
            .strip()
            .lower()
        )

        question_text = (
            str(item["question"])
            .strip()
            .lower()
        )

        return (
            "question:"
            f"{question_type}:"
            f"{question_text}"
        )

    return json.dumps(
        item,
        sort_keys=True,
        default=str,
    ).strip().lower()


def deduplicate_list(
    items: list,
) -> list:
    """
    Deduplicate while preserving order.
    """

    seen = set()

    result = []

    for item in items:

        marker = _deduplication_marker(
            item
        )

        if marker not in seen:

            seen.add(marker)

            result.append(item)

    return result
