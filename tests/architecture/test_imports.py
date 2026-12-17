import ast
import sys
from graphlib import TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path

import pytest

ALLOWED = {
    "domain": set(),
    "ports": {"domain"},
    "application": {"domain", "ports"},
    "strategies": {"domain", "ports"},
    "config": {"pydantic", "pydantic_settings", "yaml", "dotenv"},
    "tools": {"retrieval_contracts"},
    "sdk": {"retrieval_contracts", "httpx"},
    "api": {
        "domain",
        "application",
        "adapters",
        "bootstrap",
        "strategies",
        "retrieval_contracts",
        "fastapi",
        "pydantic",
    },
    "observability": set(),
    "bootstrap": {
        "mcp",
        "observability",
        "domain",
        "application",
        "adapters",
        "ports",
        "config",
        "strategies",
    },
    "adapters": {
        "domain",
        "ports",
        "retrieval_contracts",
        "qdrant_client",
        "sentence_transformers",
        "FlagEmbedding",
        "huggingface_hub",
        "tiktoken",
        "httpx",
    },
    "mcp": {"mcp", "tools", "jwt", "sdk", "retrieval_contracts"},
    "retrieval_contracts": {"pydantic"},
    "cli": {"mcp", "domain", "config", "api", "adapters", "bootstrap", "uvicorn"},
    "entry": {"domain", "bootstrap"},
}


def imports(tree, package):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (n.name for n in node.names)
        if isinstance(node, ast.ImportFrom):
            name = resolve_name("." * node.level + (node.module or ""), package)
            if node.module:
                yield name
            else:
                yield from (name + "." + n.name for n in node.names)


def check(layer, name):
    if name.startswith("retrieval_engine."):
        dep = name.split(".")[1]
        if name.startswith("retrieval_engine.adapters.integrations.mcp"):
            dep = "mcp"
    else:
        dep = name.split(".")[0]
        if dep in sys.stdlib_module_names:
            return
    assert dep == layer or dep in ALLOWED[layer], (layer, name)


def test_layers():
    graph = {}
    for root in (Path("src"), Path("packages/retrieval-contracts/src")):
        for path in root.rglob("*.py"):
            parts = list(path.relative_to(root).with_suffix("").parts)
            package = ".".join(parts[:-1])
            layer = (
                "retrieval_contracts"
                if parts[0] == "retrieval_contracts"
                else parts[1]
                if len(parts) > 2
                else "entry"
            )
            if "mcp" in parts[:-1]:
                layer = "mcp"
            tree = ast.parse(path.read_text())
            name = package if parts[-1] == "__init__" else ".".join(parts)
            graph[name] = set(imports(tree, package))
            for dep in graph[name]:
                check(layer, dep)
                if layer == "api" and "routes" in parts:
                    assert not dep.startswith(
                        (
                            "retrieval_engine.bootstrap",
                            "retrieval_engine.adapters.indexes",
                            "retrieval_engine.adapters.embeddings",
                        )
                    )
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute) and node.attr in (
                    "getenv",
                    "environ",
                ):
                    assert layer == "config"
    list(TopologicalSorter(graph).static_order())


@pytest.mark.parametrize(
    "code",
    [
        "import torch",
        "from ..adapters import indexes",
        "import retrieval_engine.api.app",
    ],
)
def test_negative(code):
    with pytest.raises(AssertionError):
        for dep in imports(ast.parse(code), "retrieval_engine.domain"):
            check("domain", dep)
