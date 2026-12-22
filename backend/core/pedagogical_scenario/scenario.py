from dataclasses import dataclass, field


@dataclass(frozen=True)
class LearningObjective:
    description: str
    level: str = "general"


@dataclass(frozen=True)
class PedagogicalScene:
    title: str
    prompt: str
    objective: LearningObjective
    source_ids: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class PedagogicalScenario:
    title: str
    audience: str
    objectives: tuple[LearningObjective, ...]
    scenes: tuple[PedagogicalScene, ...]
