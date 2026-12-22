import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .base_provider import DocumentReference, RAGProvider


class MliaSvtProvider(RAGProvider):
    """Optional adapter for an externally documented MLIA RAG API."""

    def __init__(
        self,
        base_url: str | None = None,
        search_path: str | None = None,
        api_key: str | None = None,
        timeout_seconds: float = 10,
    ):
        self.base_url = (base_url or os.getenv("MLIA_SVT_API_BASE_URL") or "").rstrip("/")
        self.search_path = search_path or os.getenv("MLIA_SVT_RAG_SEARCH_PATH") or ""
        self.api_key = api_key or os.getenv("MLIA_SVT_API_KEY")
        self.timeout_seconds = timeout_seconds

    def configured(self) -> bool:
        return bool(self.base_url and self.search_path)

    def search(self, query: str, limit: int = 5) -> list[DocumentReference]:
        if not self.configured():
            raise RuntimeError(
                "MLIA integration is disabled; configure API base URL and RAG search path"
            )

        url = f"{self.base_url}/{self.search_path.lstrip('/')}"
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = Request(
            url,
            data=json.dumps({"query": query, "limit": limit}).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                payload = json.load(response)
        except (HTTPError, URLError, TimeoutError) as exc:
            raise RuntimeError("MLIA RAG API request failed") from exc

        return self._parse_results(payload)

    @staticmethod
    def _parse_results(payload: object) -> list[DocumentReference]:
        if not isinstance(payload, dict):
            raise RuntimeError("MLIA RAG API returned a non-object payload")
        results = payload.get("results")
        if not isinstance(results, list):
            raise RuntimeError("MLIA RAG API response has no results list")

        references = []
        for result in results:
            if not isinstance(result, dict):
                continue
            references.append(
                DocumentReference(
                    id=str(result.get("id", "")),
                    title=str(result.get("title", "MLIA result")),
                    excerpt=str(result.get("excerpt", result.get("text", ""))),
                    source="mlia_svt",
                    metadata={
                        key: value
                        for key, value in result.items()
                        if key not in {"id", "title", "excerpt", "text"}
                    },
                )
            )
        return references
