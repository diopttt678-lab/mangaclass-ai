from backend.library.store import LibraryStore


def test_library_store_persists_items(tmp_path):
    store = LibraryStore(tmp_path / "library.json")

    item = store.add("Respiration", "Projet Cycle 4")

    assert store.get(item["id"]) == item
    assert store.list() == [item]


def test_library_store_rejects_empty_title(tmp_path):
    store = LibraryStore(tmp_path / "library.json")

    try:
        store.add("   ")
    except ValueError:
        return
    raise AssertionError("empty title should be rejected")
