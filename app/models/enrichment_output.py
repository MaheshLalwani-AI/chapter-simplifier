from typing import List

from pydantic import (
    BaseModel,
    Field,
)


class EnrichmentOutput(
    BaseModel
):
    summary: List[str] = Field(
        default_factory=list,
    )

    check_your_progress: List[str] = Field(
        default_factory=list,
    )

    do_you_know: List[str] = Field(
        default_factory=list,
    )

    activities: List[str] = Field(
        default_factory=list,
    )