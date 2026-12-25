from backend.core.manga_engine.engine import MangaEngine
from backend.core.pedagogical_scenario.scenario import LearningObjective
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


def test_engine_propagates_pedagogical_intention():
    reference = DocumentReference(
        id="doc-1",
        title="Respiration",
        excerpt="La cellule produit de l'ATP.",
        source="local",
    )
    objective = LearningObjective("Comprendre la respiration cellulaire", level="cycle 4")
    plan = MangaEngine().generate(
        "Respiration", [reference], objectives=[objective]
    )

    assert plan.panels[0].intention == "Comprendre la respiration cellulaire"


def test_engine_uses_empty_intention_when_no_objectives():
    reference = DocumentReference(
        id="doc-1",
        title="Respiration",
        excerpt="La cellule produit de l'ATP.",
        source="local",
    )
    plan = MangaEngine().generate("Respiration", [reference])

    assert plan.panels[0].intention == ""
