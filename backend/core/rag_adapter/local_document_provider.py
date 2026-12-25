from pathlib import Path
import re

from pypdf import PdfReader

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

        terms = [term for term in re.findall(r"\w+", query.casefold(), flags=re.UNICODE) if term]
        if not terms:
            return []

        matches: list[tuple[int, int, DocumentReference]] = []
        for path in sorted(self.root.rglob("*")):
            if not path.is_file():
                continue
            suffix = path.suffix.casefold()
            if suffix not in {".txt", ".md", ".pdf"}:
                continue
            if suffix == ".pdf":
                reader = PdfReader(str(path))
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
            else:
                text = path.read_text(encoding="utf-8")
            normalized = text.casefold()
            positions = [normalized.find(term) for term in terms]
            matched_positions = [position for position in positions if position >= 0]
            if not matched_positions:
                continue

            score = len(matched_positions)
            position = min(matched_positions)
            start = max(0, position - 100)
            end = min(len(text), position + 300)
            excerpt = " ".join(text[start:end].split())
            matches.append((
                -score,
                position,
                DocumentReference(
                    id=str(path.resolve()),
                    title=path.stem,
                    excerpt=excerpt,
                    source="local",
                    metadata={"path": str(path)},
                )
            ))

        matches.sort(key=lambda match: (match[0], match[1]))
        return [match[2] for match in matches[:limit]]
