from backend.core.composition.composer import MangaComposer
from backend.core.image_generation.local_svg_provider import LocalSVGProvider
from backend.core.rag_adapter.base_provider import DocumentReference


def test_composer_paginates_panels(tmp_path):
    reference = DocumentReference("doc-1", "Title", "Excerpt", "local")
    image = LocalSVGProvider(tmp_path).generate("Scene", "panel-1")

    composition = MangaComposer().compose(
        "A title",
        [("Scene 1", "Narration", image, (reference,))],
        panels_per_page=1,
    )

    assert len(composition.pages) == 1
    assert composition.pages[0].panels[0].references == (reference,)
