# MangaClass AI architecture

MangaClass AI is an independent application and repository. MLIA SVT AI Studio is
an external source that can optionally expose a documented service; neither project
owns the other's deployment, database, configuration, or release cycle.

## Boundaries

- `backend/core/rag_adapter` contains interchangeable document retrieval providers.
- `ProviderRegistry` combines local retrieval with an optional external provider.
- `backend/core/pedagogical_scenario` defines learning objectives and storyboard scenes.
- `backend/core/scientific_validator` applies conservative deterministic checks.
- `backend/core/manga_engine` turns retrieved references into an initial manga plan.
- `backend/core/image_generation` defines replaceable image providers; the MVP
  includes an offline deterministic SVG preview provider.
- `backend/core/composition` lays panels into pages.
- `backend/core/pdf_export` exports compositions to PDF while retaining source identifiers.
- `backend/library` owns MangaClass AI's persistent MVP library records.
- `backend/web` serves the independent Web interface and JSON library API.
- The application owns its users, documents, books, scenarios, characters,
  illustrations, PDFs, and generation tasks.
- MLIA provenance is retained as reference metadata when passages originate from
  MLIA.

## Document retrieval

The MVP uses `LocalDocumentProvider`, which reads imported text/Markdown documents
from `LOCAL_DOCUMENT_PATH`.

`MliaSvtProvider` is an optional adapter. It is disabled until an API base URL and
search path are explicitly configured. No MLIA API was found to be accessible or
verified during initial repository preparation, so no live contract is claimed.
See `mlia_integration_contract.md`.
