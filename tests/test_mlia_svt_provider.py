import pytest

from backend.core.rag_adapter.mlia_svt_provider import MliaSvtProvider


def test_mlia_provider_is_disabled_without_explicit_configuration():
    provider = MliaSvtProvider(base_url="", search_path="")

    assert not provider.configured()
    with pytest.raises(RuntimeError, match="disabled"):
        provider.search("photosynthesis")
