"""Génération d'images via Pollinations.ai (gratuit, sans clé API)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .base import GeneratedImage, ImageProvider


class PollinationsProvider(ImageProvider):
    """Génère des images via l'API publique de Pollinations.

    Aucun identifiant requis. L'image est retournée en binaire (PNG par défaut).
    """

    def __init__(
        self,
        width: int = 800,
        height: int = 450,
        timeout_seconds: float = 60,
    ):
        self.width = width
        self.height = height
        self.timeout_seconds = timeout_seconds

    def generate(self, prompt: str, image_id: str) -> GeneratedImage:
        query = urllib.parse.urlencode(
            {"width": self.width, "height": self.height, "nologo": "true"}
        )
        url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
        if query:
            url += "?" + query

        request = urllib.request.Request(
            url,
            headers={"Accept": "image/*", "User-Agent": "MangaClass AI"},
        )
        try:
            with urllib.request.urlopen(
                request, timeout=self.timeout_seconds
            ) as response:
                content = response.read()
                content_type = response.headers.get("Content-Type", "image/png")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Pollinations API ({exc.code}) : {body}"
            ) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"Connexion à Pollinations impossible : {exc.reason}"
            ) from exc

        if not content:
            raise RuntimeError("Pollinations a retourné une image vide.")

        format_ = content_type.split("/")[-1] if "/" in content_type else "png"
        return GeneratedImage(
            id=image_id, format=format_, content=content
        )
