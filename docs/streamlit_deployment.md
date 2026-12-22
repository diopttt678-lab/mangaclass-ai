# Deploy MangaClass AI on Streamlit

Streamlit Community Cloud runs the Streamlit frontend only. The FastAPI application
in `backend/web/app.py` remains a separate service and must be deployed independently
if both interfaces are required.

## 1. Prepare the repository

1. Push this repository to GitHub.
2. Confirm `streamlit_app.py` is at repository root.
3. Confirm `requirements.txt` contains `-e .`.
4. Do not commit `.env`, API keys, MLIA database credentials, or local user data.

## 2. Create the Streamlit app

In Streamlit Community Cloud:

1. Create a new app.
2. Select the MangaClass AI repository and branch.
3. Set the main file to `streamlit_app.py`.
4. Deploy.

Use Streamlit Secrets for optional values. Example:

```toml
# Optional; leave absent for the fully local MVP
MLIA_SVT_API_BASE_URL = ""
LOCAL_DOCUMENT_PATH = "data/documents"
LIBRARY_PATH = "data/library.json"
```

The Streamlit MVP reads `LOCAL_DOCUMENT_PATH` and `LIBRARY_PATH` from Streamlit
Secrets first, then process environment variables.

## 3. Persistence and documents

The MVP JSON library is suitable for local development only. Streamlit Community
Cloud filesystem changes may not be durable. Use a managed database or object
storage for production. Imported documents should also use durable storage rather
than assuming repository files remain available.

MLIA integration is optional. The Streamlit MVP must continue with local documents
when MLIA is unavailable.

## 4. FastAPI separately

If FastAPI is needed:

1. Deploy `backend/web/app.py` to a separate Python hosting service.
2. Use a public HTTPS URL for the FastAPI service.
3. Configure CORS and authentication for production.
4. Optionally call that API from Streamlit using HTTPS.

Example local FastAPI start:

```bash
uvicorn backend.web.app:app --host 0.0.0.0 --port 8000
```

## 5. Validation checklist

- Streamlit starts from repository root.
- Document and library paths are accessible.
- PDF download works.
- No MLIA integration is required for local operation.
- No secret is printed or committed.
- Production persistence is configured.
