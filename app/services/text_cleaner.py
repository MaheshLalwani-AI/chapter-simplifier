import re


NOISE_PATTERNS = [

    # NCERT decorative labels
    r"\bNoodles\b",
    r"Notes\s+and\s+Doodles",

    # Figure/page references
    r"See Fig\..*",
    r"See page\s*\d+",
    r"refer above",
    r"see table below",

    # OCR instructional leftovers
    r"look at the image",
    r"observe the picture",
    r"see the illustration",

    # Reprint markers
    r"Reprint\s+\d{4}-\d{2}",

    # Footer/header junk
    r"Downloaded from.*",
    r"Copyright.*NCERT.*",

    # Broken OCR footer junk
    r"\*‘’\s*is\s*our\s*abbreviation\s*for\s*‘’!",
]


def remove_running_headers(
    text: str,
) -> str:
    """
    Remove repeated running headers
    commonly introduced during PDF extraction.
    """

    lines = text.splitlines()

    cleaned_lines = []

    repeated_lines = {}

    # Count repeated lines
    for line in lines:

        normalized = line.strip()

        if len(normalized) < 3:
            continue

        repeated_lines[normalized] = (
            repeated_lines.get(normalized, 0)
            + 1
        )

    for line in lines:

        normalized = line.strip()

        # Remove lines repeated many times
        if repeated_lines.get(normalized, 0) >= 3:

            # Avoid deleting small legitimate lines
            if len(normalized.split()) <= 8:
                continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def clean_extracted_text(
    raw_text: str,
) -> str:
    """
    Clean noisy textbook extraction text.

    Removes:
    - OCR artifacts
    - repeated headers
    - page/footer junk
    - isolated page numbers
    - excessive whitespace
    """

    text = raw_text

    # Remove OCR / textbook artifacts
    for pattern in NOISE_PATTERNS:

        text = re.sub(
            pattern,
            "",
            text,
            flags=re.IGNORECASE,
        )

    # Remove repeated running headers
    text = remove_running_headers(text)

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

    # Collapse repeated spaces/tabs
    text = re.sub(
        r"[ \t]{2,}",
        " ",
        text,
    )

    return text.strip()