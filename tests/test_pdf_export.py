from backend.core.composition.composer import MangaComposer
from backend.core.image_generation.local_svg_provider import LocalSVGProvider
from backend.core.pdf_export.exporter import PDFExporter
from backend.core.rag_adapter.base_provider import DocumentReference


def test_pdf_export_creates_pdf(tmp_path):
    reference = DocumentReference("doc-1", "Title", "Excerpt", "local")
    image = LocalSVGProvider(tmp_path).generate("Scene", "panel-1")
    composition = MangaComposer().compose(
        "A title",
        [("Scene 1", "Narration", image, (reference,))],
    )

    destination = tmp_path / "book.pdf"
    result = PDFExporter().export(composition, destination)

    assert result == destination
    assert destination.read_bytes().startswith(b"%PDF")
