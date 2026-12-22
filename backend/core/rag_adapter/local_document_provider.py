from pathlib import Path

from .base_provider import DocumentReference, RAGProvider


class LocalDocumentProvider(RAGProvider):
    def __init__(self, root: str | Path):
        self.root = Path(root)

    def search(self, query: str, limit: int = 5) -> list[DocumentReference]:
        if not query.strip():
            return []
        if limit < 1:
            return []
        if not self.root.exists():
            return []

        needle = query.casefold()
        references: list[DocumentReference] = []
        for path in sorted(self.root.rglob("*")):
            if not path.is_file() or path.suffix.casefold() not in {".txt", ".md"}:
                continue
            text = path.read_text(encoding="utf-8")
            position = text.casefold().find(needle)
            if position < 0:
                continue

            start = max(0, position - 100)
            end = min(len(text), position + len(query) + 200)
            excerpt = " ".join(text[start:end].split())
            references.append(
                DocumentReference(
                    id=str(path.resolve()),
                    title=path.stem,
                    excerpt=excerpt,
                    source="local",
                    metadata={"path": str(path)},
                )
            )
            if len(references) == limit:
                break
        return references
