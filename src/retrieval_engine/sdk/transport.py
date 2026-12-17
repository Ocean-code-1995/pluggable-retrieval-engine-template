from urllib.parse import quote


class ClientError(Exception):
    def __init__(self, status):
        self.status = status
        super().__init__(f"retrieval_failed_{status}")


def options(base_url, token, transport, timeout):
    return dict(
        base_url=base_url.rstrip("/") + "/",
        timeout=timeout,
        transport=transport,
        trust_env=False,
        headers={"Authorization": "Bearer " + token} if token else {},
    )


def decode(response):
    if not response.is_success:
        raise ClientError(response.status_code)
    return response.json()


def route(name, args):
    data = args.model_dump(exclude_none=True)
    if name == "search_knowledge":
        lang = data.pop("language", None)
        if lang:
            data["filters"]["language"] = lang
        return "POST", "v1/retrieve", dict(json=data)
    if name == "search_by_metadata":
        return "POST", "v1/search/metadata", dict(json=data)
    if name == "list_knowledge_sources":
        return "GET", "v1/knowledge-sources", dict(params=data)
    path, key = {
        "get_chunk": ("chunks/{}/", "chunk_id"),
        "get_neighboring_chunks": ("chunks/{}/neighbors", "chunk_id"),
        "get_document_metadata": ("documents/{}/metadata", "document_id"),
        "get_document_sections": ("documents/{}/sections", "document_id"),
    }[name]
    return (
        "GET",
        "v1/" + path.format(quote(data.pop(key), safe="")).rstrip("/"),
        dict(params=data),
    )
