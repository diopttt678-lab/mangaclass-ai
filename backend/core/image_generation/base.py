from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class GeneratedImage:
    id: str
    format: str
    content: bytes
    path: str | None = None


class ImageProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, image_id: str) -> GeneratedImage:
        """Generate or create an image asset for a prompt."""
