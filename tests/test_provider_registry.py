from backend.core.rag_adapter.base_provider import DocumentReference, RAGProvider
from backend.core.rag_adapter.provider_registry import ProviderRegistry


class StubProvider(RAGProvider):
    def __init__(self, references):
        self.references = references

    def search(self, query: str, limit: int = 5):
        return self.references[:limit]


def test_registry_returns_local_results_when_optional_is_unavailable():
    local_reference = DocumentReference("local", "Local", "Texte local", "local")

    class DisabledProvider(RAGProvider):
        def search(self, query: str, limit: int = 5):
            raise RuntimeError("disabled")

    registry = ProviderRegistry(
        StubProvider([local_reference]),
        DisabledProvider(),
    )

    assert registry.search("test", include_optional=True) == [local_reference]


def test_registry_can_include_optional_provider():
    local = DocumentReference("local", "Local", "Local", "local")
    remote = DocumentReference("remote", "Remote", "Remote", "mlia_svt")
    registry = ProviderRegistry(StubProvider([local]), StubProvider([remote]))

    results = registry.search("test", include_optional=True)

    assert results == [local, remote]
