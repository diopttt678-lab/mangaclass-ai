"""Interchangeable document retrieval providers."""

from .base_provider import DocumentReference, RAGProvider
from .local_document_provider import LocalDocumentProvider
from .mlia_svt_provider import MliaSvtProvider
from .provider_registry import ProviderRegistry

__all__ = [
    "DocumentReference",
    "RAGProvider",
    "LocalDocumentProvider",
    "MliaSvtProvider",
    "ProviderRegistry",
]
