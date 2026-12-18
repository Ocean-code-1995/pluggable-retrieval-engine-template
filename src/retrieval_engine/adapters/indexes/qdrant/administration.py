"""Publish validated snapshots via an atomic alias swap. Requires one writer."""

from uuid import uuid4

from qdrant_client import AsyncQdrantClient
from qdrant_client import models as m

from .schema import CollectionSchema


def alias(name: str, target: str) -> m.CreateAliasOperation:
    """Build an operation binding a logical name to a physical collection."""
    return m.CreateAliasOperation(
        create_alias=m.CreateAlias(collection_name=target, alias_name=name)
    )


def remove(name: str) -> m.DeleteAliasOperation:
    """Build an alias removal that leaves the underlying collection intact."""
    return m.DeleteAliasOperation(delete_alias=m.DeleteAlias(alias_name=name))


async def targets(client: AsyncQdrantClient) -> dict[str, str]:
    """Map each active alias to its physical collection."""
    return {
        a.alias_name: a.collection_name for a in (await client.get_aliases()).aliases
    }


async def publish(client: AsyncQdrantClient, name: str, target: str) -> None:
    """Swap the live alias and retain its previous target for rollback."""
    names = await targets(client)
    backup = name + "__rollback"
    if name not in names:
        raise ValueError("alias_required")
    changes: list[
        m.CreateAliasOperation | m.DeleteAliasOperation | m.RenameAliasOperation
    ] = [remove(name)]
    if backup in names:
        changes.append(remove(backup))
    changes.extend([alias(name, target), alias(backup, names[name])])
    await client.update_collection_aliases(changes)


async def create(
    client: AsyncQdrantClient, name: str, settings: CollectionSchema
) -> str:
    """Create a uniquely named collection and return its physical name."""
    physical = name + "__" + uuid4().hex
    await client.create_collection(physical, **settings)
    return physical


async def ensure(
    client: AsyncQdrantClient, name: str, settings: CollectionSchema
) -> None:
    """Create an alias or verify the existing collection fingerprint."""
    if name in await targets(client) or await client.collection_exists(name):
        info = await client.get_collection(name)
        if (info.config.metadata or {}).get("fingerprint") != settings["metadata"][
            "fingerprint"
        ]:
            raise ValueError("index_mismatch")
        if name not in await targets(client):
            raise ValueError("alias_required")
        return
    physical = await create(client, name, settings)
    await client.update_collection_aliases([alias(name, physical)])
