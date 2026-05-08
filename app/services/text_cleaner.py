import re


def clean_extracted_text(
    raw_text: str,
) -> str:
    """
    Clean noisy textbook extraction text.

    Removes:
    - repeated reprint markers
    - excessive whitespace
    - isolated page numbers
    - repeated headers
    """

    text = raw_text

    # Remove common NCERT reprint markers
    text = re.sub(
        r"Reprint\s+\d{4}-\d{2}",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # Remove isolated page numbers
    text = re.sub(
        r"\n\s*\d+\s*\n",
        "\n",
        text,
    )

    # Remove repeated chapter headers
    text = re.sub(
        r"Grassroots Democracy\s+[–-]\s+Part\s+\d+",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # Collapse excessive newlines
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text,
    )

    # Collapse repeated spaces
    text = re.sub(
        r"[ \t]{2,}",
        " ",
        text,
    )

    return text.strip()