def deduplicate_list(
    items: list,
) -> list:
    """
    Remove duplicates while preserving order.
    """

    seen = set()

    deduplicated = []

    for item in items:

        marker = str(item).strip().lower()

        if marker not in seen:

            seen.add(marker)

            deduplicated.append(item)

    return deduplicated