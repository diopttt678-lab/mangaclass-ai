"""Test d'intégration bout-à-bout du pipeline manga, sans clé LLM.

Flux : recherche documentaire locale -> plan storyboard -> generation
d'images SVG -> composition en pages -> export PDF.
"""
from pathlib import Path

from backend.core.composition.composer import MangaComposer
from backend.core.image_generation.local_svg_provider import LocalSVGProvider
from backend.core.manga_engine.engine import MangaEngine
from backend.core.pdf_export.exporter import PDFExporter
from backend.core.pedagogical_scenario.scenario import LearningObjective
from backend.core.rag_adapter.local_document_provider import LocalDocumentProvider


def test_full_manga_pipeline_produces_valid_pdf(tmp_path: Path):
    docs_dir = tmp_path / "documents"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "respiration.md").write_text(
        "La respiration cellulaire convertit le glucose en ATP "
        "dans les mitochondries des cellules eucaryotes.",
        encoding="utf-8",
    )

    references = LocalDocumentProvider(tmp_path / "documents").search(
        "respiration cellulaire ATP", limit=3
    )
    assert references, "le provider local doit retourner des references"

    objective = LearningObjective(
        "Comprendre la respiration cellulaire", level="cycle 4"
    )
    plan = MangaEngine().generate(
        "La respiration cellulaire", references, objectives=[objective]
    )
    assert plan.title == "La respiration cellulaire"
    assert len(plan.panels) == len(references)

    svg_provider = LocalSVGProvider(tmp_path / "images")
    scenes = []
    for panel in plan.panels:
        image = svg_provider.generate(panel.scene, f"panel-{panel.scene}")
        scenes.append(
            (
                panel.scene,
                panel.narration,
                image,
                panel.references,
            )
        )

    composition = MangaComposer().compose(plan.title, scenes, panels_per_page=2)
    assert composition.pages, "au moins une page doit être composée"

    pdf_path = tmp_path / "output" / "manga.pdf"
    PDFExporter().export(composition, pdf_path)

    content = pdf_path.read_bytes()
    assert content.startswith(b"%PDF"), "le fichier exporté doit être un PDF valide"
    assert plan.title.encode() in content
