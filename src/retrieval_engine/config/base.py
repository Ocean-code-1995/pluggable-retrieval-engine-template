"""Define shared Pydantic policies for nested sections and service roots."""

from pydantic import BaseModel, ConfigDict
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
)


class Section(BaseModel):
    """Reject unknown fields and freeze validated configuration sections."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, frozen=True)


class Root(BaseSettings):
    """Centralize root settings validation after explicit source resolution."""

    model_config = SettingsConfigDict(
        extra="forbid",
        hide_input_in_errors=True,
        env_nested_delimiter="__",
        frozen=True,
    )

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        # All sources have already been merged by loading.py.
        """Use only premerged values to avoid reading the environment twice."""
        return (init_settings,)
