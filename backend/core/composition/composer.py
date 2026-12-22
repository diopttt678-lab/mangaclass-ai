from dataclasses import dataclass

from backend.core.image_generation.base import GeneratedImage
from backend.core.rag_adapter.base_provider import DocumentReference


@dataclass(frozen=True)
class CompositionPanel:
    scene: str
    narration: str
    image: GeneratedImage
    references: tuple[DocumentReference, ...]


@dataclass(frozen=True)
class MangaPage:
    number: int
    panels: tuple[CompositionPanel, ...]


@dataclass(frozen=True)
class MangaComposition:
    title: str
    pages: tuple[MangaPage, ...]


class MangaComposer:
    def compose(
        self,
        title: str,
        scenes: list[tuple[str, str, GeneratedImage, tuple[DocumentReference, ...]]],
        panels_per_page: int = 4,
    ) -> MangaComposition:
        if panels_per_page < 1:
            raise ValueError("panels_per_page must be at least 1")

        panels = tuple(
            CompositionPanel(
                scene=scene,
                narration=narration,
                image=image,
                references=references,
            )
            for scene, narration, image, references in scenes
        )
        pages = tuple(
            MangaPage(
                number=index // panels_per_page + 1,
                panels=panels[index:index + panels_per_page],
            )
            for index in range(0, len(panels), panels_per_page)
        )
        return MangaComposition(title=title, pages=pages)
