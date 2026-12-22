# MangaClass AI

MangaClass AI is an independent product for creating educational manga from imported
documents, with optional integration to external document services.

This repository is separate from
[MLIA SVT AI Studio](https://github.com/diopttt678-lab/mliabot_svt_lycee). MangaClass AI
must remain runnable and maintainable when MLIA is unavailable.

## MVP principles

- Local documents are the default and primary source provider.
- MLIA integration is optional and disabled unless explicitly configured.
- Provider interfaces are interchangeable.
- Source passages used in a generated book retain their references.
- MLIA database credentials and internal endpoints must never be stored or shared by this repository.

## Repository layout

```text
backend/
  core/
    rag_adapter/
      base_provider.py
      mlia_svt_provider.py
      local_document_provider.py
      provider_registry.py
    manga_engine/
      engine.py
    pedagogical_scenario/
    scientific_validator/
    image_generation/
    composition/
    pdf_export/
  library/
  web/
docs/
  architecture.md
  mlia_integration_contract.md
tests/
```

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Copy `.env.example` to `.env` and configure only the services you intend to use.
The MVP can run entirely with `LOCAL_DOCUMENT_PATH`.

## Status

Sprint 0/1 is established. Sprint 2 includes the local/optional provider registry,
pedagogical scenario builder, scientific validator, tests, and integration
documentation. Sprint 3 adds replaceable image generation, offline SVG previews,
page composition, PDF export, and provenance identifiers. Sprint 4 adds the local
Web interface and persistent JSON library API. No MLIA API availability was assumed.

## Run the Web MVP

```bash
pip install -e ".[dev]"
uvicorn backend.web.app:app --reload
```

Open `http://127.0.0.1:8000`.

## Run the Streamlit MVP

Streamlit is a separate frontend for the same MangaClass AI core modules. FastAPI
remains available independently and is not replaced.

```bash
pip install -e ".[dev]"
./scripts/run_streamlit.sh
```

Open `http://127.0.0.1:8501`. For Cloud deployment instructions, see
[Streamlit deployment](/workspaces/mangaclass-ai/docs/streamlit_deployment.md).

## Design

The MVP design reference is
[MangaClass AI · Design MVP](https://www.figma.com/design/dhuod13iv6r1rAZk4umAwj/MangaClass-AI-%C2%B7-Design-MVP?node-id=0-1&p=f&t=Hb51FHJmGwrDEIaD-0).
