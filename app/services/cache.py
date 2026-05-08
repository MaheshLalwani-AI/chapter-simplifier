import hashlib
import json
from pathlib import Path


CACHE_DIR = Path(".cache")

CACHE_DIR.mkdir(exist_ok=True)


def generate_cache_key(
    text: str,
) -> str:
    """
    Generate deterministic cache key.
    """

    return hashlib.md5(
        text.encode("utf-8")
    ).hexdigest()


def load_from_cache(
    key: str,
):
    """
    Load cached response if available.
    """

    cache_file = CACHE_DIR / f"{key}.json"

    if cache_file.exists():

        return json.loads(
            cache_file.read_text(
                encoding="utf-8"
            )
        )

    return None


def save_to_cache(
    key: str,
    data,
):
    """
    Save response to cache.
    """

    cache_file = CACHE_DIR / f"{key}.json"

    cache_file.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )