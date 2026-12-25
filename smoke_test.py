"""Verification a froid du pipeline MangaClass AI (sans cle LLM).

Lancement : python smoke_test.py
"""
from pathlib import Path
import tempfile

from backend.core.composition.composer import MangaComposer
from backend.core.image_generation.local_svg_provider import LocalSVGProvider
from backend.core.manga_engine.engine import MangaEngine
from backend.core.pdf_export.exporter import PDFExporter
from backend.core.pedagogical_scenario.scenario import LearningObjective
from backend.core.rag_adapter.local_document_provider import LocalDocumentProvider


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        docs_dir = tmp_path / "documents"
        docs_dir.mkdir()
        (docs_dir / "test.md").write_text(
            "La cellule est l'unite fondamentale du vivant.",
            encoding="utf-8",
        )

        references = LocalDocumentProvider(docs_dir).search("cellule", limit=2)
        assert references, "aucune reference trouvee"

        objective = LearningObjective("Comprendre la cellule", level="cycle 4")
        plan = MangaEngine().generate("Test cellule", references, objectives=[objective])
        assert plan.panels, "aucun panel genere"

        image_dir = tmp_path / "images"
        scenes = []
        for index, panel in enumerate(plan.panels):
            image = LocalSVGProvider(image_dir).generate(panel.scene, f"panel-{index}")
            scenes.append((panel.scene, panel.narration, image, panel.references))

        composition = MangaComposer().compose("Test cellule", scenes, panels_per_page=2)
        assert composition.pages, "aucune page composée"

        pdf_path = tmp_path / "out.pdf"
        PDFExporter().export(composition, pdf_path)
        data = pdf_path.read_bytes()
        assert data.startswith(b"%PDF"), "le fichier n'est pas un PDF valide"

    print("SMOKE TEST: OK")


if __name__ == "__main__":
    main()
