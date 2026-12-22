import json
from pathlib import Path
from threading import Lock
from uuid import uuid4


class LibraryStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def list(self) -> list[dict]:
        with self._lock:
            return json.loads(self.path.read_text(encoding="utf-8"))

    def add(self, title: str, description: str = "", status: str = "draft") -> dict:
        item = {
            "id": str(uuid4()),
            "title": title.strip(),
            "description": description.strip(),
            "status": status,
        }
        if not item["title"]:
            raise ValueError("title is required")

        with self._lock:
            items = json.loads(self.path.read_text(encoding="utf-8"))
            items.append(item)
            self.path.write_text(
                json.dumps(items, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        return item

    def get(self, item_id: str) -> dict | None:
        return next((item for item in self.list() if item["id"] == item_id), None)
