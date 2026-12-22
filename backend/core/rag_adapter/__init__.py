"""Interchangeable document retrieval providers."""

from .base_provider import DocumentReference, RAGProvider
from .local_document_provider import LocalDocumentProvider

__all__ = ["DocumentReference", "RAGProvider", "LocalDocumentProvider"]
