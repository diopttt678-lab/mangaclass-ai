"""Tests du provider d'images Pollinations (sans appel réseau réel)."""

import io
from unittest.mock import patch

import urllib.error

from backend.core.image_generation.pollinations_provider import PollinationsProvider


def fake_urlopen(*args, **kwargs):
    class FakeResponse:
        headers = {"Content-Type": "image/png"}

        def read(self):
            return b"\x89PNG\r\n\x1a\nfake-png-data"

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    return FakeResponse()


def test_pollinations_provider_returns_png_bytes():
    with patch(
        "backend.core.image_generation.pollinations_provider.urllib.request.urlopen",
        side_effect=fake_urlopen,
    ) as mock_open:
        provider = PollinationsProvider()
        image = provider.generate("Un microscope en bande dessinée", "panel-1")

    assert image.id == "panel-1"
    assert image.format == "png"
    assert image.content.startswith(b"\x89PNG")

    # Vérifier que l'URL appelée contient le prompt encodé
    called_request = mock_open.call_args[0][0]
    called_url = called_request.full_url
    assert "image.pollinations.ai/prompt/" in called_url
    assert "Un+microscope+en+bande+dessin%C3%A9e" in called_url or "%20" in called_url


def test_pollinations_provider_propagates_http_error():
    error = urllib.error.HTTPError(
        url="https://image.pollinations.ai/prompt/test",
        code=500,
        msg="Internal Server Error",
        hdrs={},
        fp=io.BytesIO(b"error body"),
    )

    def raising_urlopen(*args, **kwargs):
        raise error

    with patch(
        "backend.core.image_generation.pollinations_provider.urllib.request.urlopen",
        side_effect=raising_urlopen,
    ):
        provider = PollinationsProvider()
        try:
            provider.generate("prompt", "panel-1")
        except RuntimeError as exc:
            assert "Pollinations API (500)" in str(exc)
            return
    raise AssertionError("RuntimeError attendu en cas d'erreur HTTP")
