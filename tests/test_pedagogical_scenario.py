from backend.core.pedagogical_scenario.builder import PedagogicalScenarioBuilder
from backend.core.rag_adapter.base_provider import DocumentReference


def test_builder_creates_scenes_with_source_provenance():
    reference = DocumentReference(
        id="doc-1",
        title="Respiration",
        excerpt="Les cellules utilisent du glucose.",
        source="local",
    )

    scenario = PedagogicalScenarioBuilder().build(
        "Respiration cellulaire",
        "Cycle 4",
        ["Expliquer la respiration"],
        [reference],
    )

    assert scenario.title == "Respiration cellulaire"
    assert len(scenario.scenes) == 1
    assert scenario.scenes[0].source_ids == ("doc-1",)
