"""Resolve configuration precedence before Pydantic validation."""

import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from dotenv import dotenv_values


def merge(current: dict[str, Any], extra: Mapping[str, object]) -> dict[str, Any]:
    """Merge nested values, resetting sections when the provider changes."""
    for key, value in extra.items():
        if isinstance(value, dict):
            old = current.get(key, {})
            if not isinstance(old, dict) or any(
                x in value and x in old and old[x] != value[x]
                for x in ("runtime", "provider")
            ):
                old = {}
            current[key] = merge(old, value)
        else:
            current[key] = value
    return current


def nested(items: Mapping[str, str | None], prefix: str) -> dict[str, Any]:
    """Expand prefixed environment names into nested settings dictionaries."""
    result: dict[str, Any] = {}
    for name, value in items.items():
        if not name.startswith(prefix):
            continue
        *parts, last = name[len(prefix) :].lower().split("__")
        node = result
        for part in parts:
            node = node.setdefault(part, {})
        node[last] = (
            json.loads(value) if value and value.startswith(("[", "{")) else value
        )
    return result


def sources(
    profile: str | Path | None,
    prefix: str,
    env_file: str | Path | None,
    secrets: str | Path | None,
    overrides: Mapping[str, object] | None,
) -> dict[str, Any]:
    """Layer profile, dotenv, secrets, environment and explicit overrides."""
    data = yaml.safe_load(Path(profile).read_text()) if profile else {}

    def check(obj: object) -> None:
        """Reject secret-bearing keys anywhere in the profile tree."""
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in (
                    "token",
                    "api_key",
                    "cursor_key",
                    "credentials",
                    "upstream_tokens",
                ):
                    raise ValueError("secret in profile")
                check(v)
        elif isinstance(obj, list):
            for item in obj:
                check(item)

    check(data)
    if env_file:
        merge(data, nested(dotenv_values(env_file, interpolate=False), prefix))
    if secrets and Path(secrets).is_dir():
        merge(
            data,
            nested(
                {
                    p.name: p.read_text().strip()
                    for p in Path(secrets).iterdir()
                    if p.name.startswith(prefix) and p.is_file()
                },
                prefix,
            ),
        )
    return merge(merge(data, nested(os.environ, prefix)), overrides or {})
