"""Expose synchronous and asynchronous clients for the retrieval REST API."""

from .async_client import AsyncRetrievalClient as AsyncRetrievalClient
from .client import RetrievalClient as RetrievalClient
