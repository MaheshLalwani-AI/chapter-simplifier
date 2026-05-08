def deduplicate_list(
    items: list,
) -> list:
    """
    Deduplicate while preserving order.
    """

    seen = set()

    result = []

    for item in items:

        if isinstance(item, dict):

            marker = (
                item.get("term", "")
                .strip()
                .lower()
            )

        else:

            marker = (
                str(item)
                .strip()
                .lower()
            )

        if marker not in seen:

            seen.add(marker)

            result.append(item)

    return result