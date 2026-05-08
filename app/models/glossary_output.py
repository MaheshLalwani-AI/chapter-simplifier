from typing import List

from pydantic import BaseModel, Field


class GlossaryItem(BaseModel):
    term: str = Field(
        ...,
        description="Educational term",
    )

    definition: str = Field(
        ...,
        description="Simple definition",
    )


class GlossaryOutput(BaseModel):
    items: List[GlossaryItem] = Field(
        default_factory=list,
    )