from html import escape
from pathlib import Path

from .base import GeneratedImage, ImageProvider


class LocalSVGProvider(ImageProvider):
    """Offline deterministic SVG generator for MVP previews and composition."""

    def __init__(self, output_dir: str | Path | None = None):
        self.output_dir = Path(output_dir) if output_dir else None

    def generate(self, prompt: str, image_id: str) -> GeneratedImage:
        safe_prompt = escape(prompt, quote=False)
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450">'
            '<rect width="800" height="450" fill="#f4f1ea"/>'
            '<rect x="20" y="20" width="760" height="410" fill="none" '
            'stroke="#222222" stroke-width="8"/>'
            '<text x="400" y="210" text-anchor="middle" '
            'font-family="sans-serif" font-size="28" fill="#222222">'
            f"{safe_prompt[:160]}"
            "</text></svg>"
        ).encode("utf-8")

        path = None
        if self.output_dir:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            destination = self.output_dir / f"{image_id}.svg"
            destination.write_bytes(svg)
            path = str(destination)

        return GeneratedImage(
            id=image_id,
            format="svg",
            content=svg,
            path=path,
        )
