from typing import List

from pydantic import (
    BaseModel,
)


class VisualOutput(
    BaseModel
):
    anchor_text: str

    visual_type: str

    title: str

    items: List[str]