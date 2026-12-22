from .base_provider import DocumentReference, RAGProvider


class ProviderRegistry:
    """Select providers while keeping local operation available."""

    def __init__(self, local: RAGProvider, optional: RAGProvider | None = None):
        self.local = local
        self.optional = optional

    def search(
        self,
        query: str,
        limit: int = 5,
        include_optional: bool = False,
    ) -> list[DocumentReference]:
        references = list(self.local.search(query, limit))
        if not include_optional or self.optional is None:
            return references

        try:
            references.extend(self.optional.search(query, limit))
        except RuntimeError:
            # Optional services must never make the local MVP unavailable.
            return references
        return references[:limit]
