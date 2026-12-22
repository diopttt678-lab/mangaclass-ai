from backend.core.manga_engine.engine import MangaEngine
from backend.core.rag_adapter.base_provider import DocumentReference


def test_engine_preserves_reference_provenance():
    reference = DocumentReference(
        id="doc-1",
        title="Photosynthesis",
        excerpt="Plants convert light energy.",
        source="local",
    )

    plan = MangaEngine().generate("Light and plants", [reference])

    assert plan.title == "Light and plants"
    assert len(plan.panels) == 1
    assert plan.panels[0].references == (reference,)
