import os
import tempfile
from pathlib import Path

import streamlit as st

from backend.core.composition.composer import MangaComposer
from backend.core.image_generation.local_svg_provider import LocalSVGProvider
from backend.core.manga_engine.engine import MangaEngine
from backend.core.pdf_export.exporter import PDFExporter
from backend.core.rag_adapter.local_document_provider import LocalDocumentProvider
from backend.library.store import LibraryStore


APP_TITLE = "MangaClass AI"
DEFAULT_DOCUMENT_PATH = Path("data/documents")


def get_config(name: str, default: str) -> str:
    try:
        secret_value = st.secrets.get(name)
    except Exception:
        secret_value = None
    return str(secret_value or os.getenv(name, default))


@st.cache_resource
def get_library_store() -> LibraryStore:
    path = Path(get_config("LIBRARY_PATH", "data/library.json"))
    return LibraryStore(path)


def render_create_page() -> None:
    st.header("Créer un manga")
    title = st.text_input("Titre", "Découvrir la respiration cellulaire")
    query = st.text_input("Sujet à rechercher dans les documents", "respiration")

    document_path = Path(
        get_config("LOCAL_DOCUMENT_PATH", str(DEFAULT_DOCUMENT_PATH))
    )
    provider = LocalDocumentProvider(document_path)

    if st.button("Préparer les scènes", type="primary"):
        references = provider.search(query, limit=8)
        if not references:
            st.warning(
                "Aucune référence trouvée. Ajoutez des fichiers .txt ou .md dans "
                f"{document_path}."
            )
            return

        plan = MangaEngine().generate(title, references)
        st.session_state["manga_plan"] = plan
        st.success(f"{len(plan.panels)} scènes préparées.")

    plan = st.session_state.get("manga_plan")
    if plan is None:
        return

    for panel in plan.panels:
        st.markdown(f"**{panel.scene}**")
        st.write(panel.narration)
        st.caption(
            "Sources : "
            + ", ".join(reference.id for reference in panel.references)
        )

    if st.button("Créer la planche PDF"):
        plan = st.session_state["manga_plan"]
        with tempfile.TemporaryDirectory() as temp_dir:
            image_provider = LocalSVGProvider(temp_dir)
            scenes = [
                (
                    panel.scene,
                    panel.narration,
                    image_provider.generate(
                        f"{plan.title} — {panel.scene}",
                        f"panel-{index}",
                    ),
                    panel.references,
                )
                for index, panel in enumerate(plan.panels)
            ]
            composition = MangaComposer().compose(plan.title, scenes)
            pdf_path = PDFExporter().export(composition, Path(temp_dir) / "manga.pdf")
            pdf_bytes = pdf_path.read_bytes()

        st.download_button(
            "Télécharger le PDF",
            data=pdf_bytes,
            file_name="mangaclass-ai.pdf",
            mime="application/pdf",
        )


def render_library_page() -> None:
    st.header("Bibliothèque")
    store = get_library_store()

    with st.form("new_project"):
        title = st.text_input("Titre")
        description = st.text_area("Description")
        submitted = st.form_submit_button("Ajouter")
        if submitted:
            try:
                store.add(title, description)
                st.success("Projet ajouté.")
            except ValueError as exc:
                st.error(str(exc))

    items = store.list()
    if not items:
        st.info("Aucun projet dans la bibliothèque.")
        return
    for item in items:
        with st.container(border=True):
            st.subheader(item["title"])
            st.write(item.get("description") or "Sans description")
            st.caption(item["status"])


def render_documents_page() -> None:
    st.header("Documents locaux")
    document_path = Path(
        get_config("LOCAL_DOCUMENT_PATH", str(DEFAULT_DOCUMENT_PATH))
    )
    if not document_path.exists():
        st.info(
            f"Le dossier {document_path} n'existe pas encore. "
            "Créez-le et ajoutez des fichiers .txt ou .md."
        )
        return

    documents = sorted(
        path for path in document_path.rglob("*")
        if path.is_file() and path.suffix.casefold() in {".txt", ".md"}
    )
    if not documents:
        st.info("Aucun document .txt ou .md trouvé.")
        return
    st.write(f"{len(documents)} document(s) trouvé(s).")
    for document in documents:
        st.caption(str(document))


st.set_page_config(page_title=APP_TITLE, page_icon="M", layout="wide")
st.title(APP_TITLE)
page = st.sidebar.radio(
    "Navigation",
    ("Créer", "Bibliothèque", "Documents locaux"),
)

if page == "Créer":
    render_create_page()
elif page == "Bibliothèque":
    render_library_page()
else:
    render_documents_page()
