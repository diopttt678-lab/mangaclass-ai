from dataclasses import dataclass

from backend.core.pedagogical_scenario.scenario import LearningObjective
from backend.core.rag_adapter.base_provider import DocumentReference


@dataclass(frozen=True)
class MangaPanel:
    scene: str
    narration: str
    intention: str = ""
    references: tuple[DocumentReference, ...] = ()


@dataclass(frozen=True)
class MangaPlan:
    title: str
    panels: tuple[MangaPanel, ...]


class MangaEngine:
    """Create an initial deterministic storyboard plan from document references."""

    def generate(
        self,
        title: str,
        references: list[DocumentReference],
        objectives: list[LearningObjective] | None = None,
    ) -> MangaPlan:
        panels = tuple(
            MangaPanel(
                scene=f"Scene {index}",
                narration=reference.excerpt,
                intention=objectives[index % len(objectives)].description
                if objectives
                else "",
                references=(reference,),
            )
            for index, reference in enumerate(references, start=1)
        )
        return MangaPlan(title=title, panels=panels)
