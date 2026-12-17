from pydantic import ValidationError

from .sources import sources


def load(
    cls, prefix, profile=None, *, env_file=None, secrets="/run/secrets", overrides=None
):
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


def load_engine_settings(profile=None, **kwargs):
    from .settings import EngineSettings

    return load(EngineSettings, "RETRIEVAL__", profile, **kwargs)


def load_mcp_settings(profile=None, **kwargs):
    from .mcp import MCPServerSettings

    return load(MCPServerSettings, "MCP__", profile, **kwargs)
