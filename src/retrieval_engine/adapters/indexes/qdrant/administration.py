"""Publish validated snapshots via an atomic alias swap. Requires one writer."""

from uuid import uuid4

from qdrant_client import models as m


def alias(name, target):
    return m.CreateAliasOperation(
        create_alias=m.CreateAlias(collection_name=target, alias_name=name)
    )


def remove(name):
    return m.DeleteAliasOperation(delete_alias=m.DeleteAlias(alias_name=name))


async def targets(client):
    return {
        a.alias_name: a.collection_name for a in (await client.get_aliases()).aliases
    }


async def publish(client, name, target):
    names = await targets(client)
    backup = name + "__rollback"
    if name not in names:
        raise ValueError("alias_required")
    changes = [remove(name)]
    if backup in names:
        changes.append(remove(backup))
    changes.extend([alias(name, target), alias(backup, names[name])])
    await client.update_collection_aliases(changes)


async def create(client, name, settings):
    physical = name + "__" + uuid4().hex
    await client.create_collection(physical, **settings)
    return physical


async def ensure(client, name, settings):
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
