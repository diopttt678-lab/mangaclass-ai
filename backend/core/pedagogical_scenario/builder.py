from backend.core.rag_adapter.base_provider import DocumentReference

from .scenario import LearningObjective, PedagogicalScene, PedagogicalScenario


class PedagogicalScenarioBuilder:
    def build(
        self,
        title: str,
        audience: str,
        objective_descriptions: list[str],
        references: list[DocumentReference],
    ) -> PedagogicalScenario:
        objectives = tuple(
            LearningObjective(description=description)
            for description in objective_descriptions
            if description.strip()
        )
        scenes = tuple(
            PedagogicalScene(
                title=f"Découvrir : {reference.title}",
                prompt=reference.excerpt,
                objective=objectives[index % len(objectives)]
                if objectives
                else LearningObjective("Comprendre le document"),
                source_ids=(reference.id,),
            )
            for index, reference in enumerate(references)
        )
        return PedagogicalScenario(
            title=title,
            audience=audience,
            objectives=objectives,
            scenes=scenes,
        )
