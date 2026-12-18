"""Filter the tool catalog by deployment settings and access grants."""

from collections.abc import Collection

from .definitions import TOOLS, Definition


def permitted(
    scopes: Collection[str], enabled: Collection[str]
) -> dict[str, Definition]:
    """Keep enabled tools whose required scope is available to the caller."""
    return {
        name: tool
        for name, tool in TOOLS.items()
        if tool.scope in scopes and name in enabled
    }
