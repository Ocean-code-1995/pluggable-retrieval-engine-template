"""Validate merged configuration and report failures without secret values."""

from collections.abc import Mapping
from pathlib import Path
from typing import TypedDict, Unpack

from pydantic import ValidationError

from .base import Root
from .mcp import MCPServerSettings
from .settings import EngineSettings
from .sources import sources


class LoadOptions(TypedDict, total=False):
    """Override the file and secret sources used by configuration loaders."""

    env_file: str | Path | None
    secrets: str | Path | None
    overrides: Mapping[str, object] | None


def load[T: Root](
    cls: type[T],
    prefix: str,
    profile: str | Path | None = None,
    *,
    env_file: str | Path | None = None,
    secrets: str | Path | None = "/run/secrets",
    overrides: Mapping[str, object] | None = None,
) -> T:
    """Construct a settings model with safe defaults and sanitized errors."""
    try:
        data = sources(profile, prefix, env_file, secrets, overrides)
        if prefix == "RETRIEVAL__":
            data.setdefault("embedding", {}).setdefault("runtime", "embedded")
            data.setdefault("index", {}).setdefault("provider", "memory")
        return cls(**data)
    except ValidationError as exc:
        fields = ", ".join(
            ".".join(map(str, e["loc"])) for e in exc.errors(include_input=False)
        )
        raise ValueError("Invalid settings: " + fields) from None
    except Exception:
        raise ValueError("Check profile path, syntax and secret sources") from None


def load_engine_settings(
    profile: str | Path | None = None, **kwargs: Unpack[LoadOptions]
) -> EngineSettings:
    """Load the retrieval profile using its environment namespace."""
    return load(EngineSettings, "RETRIEVAL__", profile, **kwargs)


def load_mcp_settings(
    profile: str | Path | None = None, **kwargs: Unpack[LoadOptions]
) -> MCPServerSettings:
    """Load gateway settings independently of the retrieval profile."""
    return load(MCPServerSettings, "MCP__", profile, **kwargs)
