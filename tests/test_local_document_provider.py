from reportlab.pdfgen import canvas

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


def test_local_provider_matches_multiple_terms(tmp_path):
    (tmp_path / "respiration.md").write_text(
        "La respiration cellulaire utilise le glucose et les mitochondries "
        "pour produire de l'ATP.",
        encoding="utf-8",
    )

    results = LocalDocumentProvider(tmp_path).search(
        "respiration mitochondries ATP"
    )

    assert len(results) == 1
    assert results[0].title == "respiration"


def test_local_provider_finds_text_in_pdf(tmp_path):
    pdf_path = tmp_path / "cours.pdf"
    pdf_canvas = canvas.Canvas(str(pdf_path))
    pdf_canvas.drawString(
        72, 700, "La photosynthese transforme la lumiere en energie chimique."
    )
    pdf_canvas.save()

    results = LocalDocumentProvider(tmp_path).search("photosynthese")

    assert len(results) == 1
    assert results[0].title == "cours"
    assert "photosynthese" in results[0].excerpt
    assert results[0].source == "local"
