from .definitions import TOOLS


def permitted(scopes, enabled):
    return {
        name: tool
        for name, tool in TOOLS.items()
        if tool.scope in scopes and name in enabled
    }
