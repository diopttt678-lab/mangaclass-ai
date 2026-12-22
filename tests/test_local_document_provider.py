from backend.core.rag_adapter.local_document_provider import LocalDocumentProvider


def test_local_provider_finds_text(tmp_path):
    (tmp_path / "photosynthesis.md").write_text(
        "Plants convert light energy during photosynthesis.", encoding="utf-8"
    )

    results = LocalDocumentProvider(tmp_path).search("photosynthesis")

    assert len(results) == 1
    assert results[0].title == "photosynthesis"
    assert "Plants" in results[0].excerpt
    assert results[0].source == "local"


def test_local_provider_handles_missing_directory(tmp_path):
    assert LocalDocumentProvider(tmp_path / "missing").search("biology") == []
