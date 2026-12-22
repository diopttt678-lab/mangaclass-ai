from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.library.store import LibraryStore


WEB_ROOT = Path(__file__).parent


class LibraryCreate(BaseModel):
    title: str
    description: str = ""
    status: str = "draft"


def create_app(library_path: str | Path | None = None) -> FastAPI:
    app = FastAPI(title="MangaClass AI", version="0.1.0")
    store = LibraryStore(library_path or Path("data/library.json"))

    static_dir = WEB_ROOT / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index():
        return (WEB_ROOT / "templates" / "index.html").read_text(encoding="utf-8")

    @app.get("/api/library")
    def list_library():
        return {"items": store.list()}

    @app.post("/api/library", status_code=201)
    def create_library_item(payload: LibraryCreate):
        try:
            return store.add(payload.title, payload.description, payload.status)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/api/library/{item_id}")
    def get_library_item(item_id: str):
        item = store.get(item_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Library item not found")
        return item

    @app.get("/api/health")
    def health():
        return {"status": "ok", "mlia": "optional"}

    return app


app = create_app()
