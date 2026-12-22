from backend.core.image_generation.local_svg_provider import LocalSVGProvider


def test_local_svg_provider_creates_svg(tmp_path):
    provider = LocalSVGProvider(tmp_path)

    image = provider.generate("Une cellule végétale", "panel-1")

    assert image.format == "svg"
    assert b"<svg" in image.content
    assert (tmp_path / "panel-1.svg").read_bytes() == image.content
