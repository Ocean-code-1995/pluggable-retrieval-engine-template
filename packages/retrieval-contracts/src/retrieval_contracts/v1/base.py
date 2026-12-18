"""Set validation and versioning rules shared by producers and consumers."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

Text = Annotated[str, StringConstraints(min_length=1, pattern=r"\S")]
Key = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9_][a-zA-Z0-9_.:-]{0,255}$")]


class Strict(BaseModel):
    """Reject unknown fields on closed wire contracts."""

    model_config = ConfigDict(
        extra="forbid", strict=True, allow_inf_nan=False, hide_input_in_errors=True
    )


class Versioned(Strict):
    """Identify records belonging to the first wire schema."""

    schema_version: Literal["1.0"]
