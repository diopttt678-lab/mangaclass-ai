from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class DocumentReference:
    id: str
    title: str
    excerpt: str
    source: str
    metadata: dict[str, Any] = field(default_factory=dict)


class RAGProvider(ABC):
    """Common interface for local and remote document retrieval."""

    @abstractmethod
    def search(self, query: str, limit: int = 5) -> list[DocumentReference]:
        """Return references relevant to query."""
