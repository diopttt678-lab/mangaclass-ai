import base64
import json
import os
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import streamlit as st

from backend.core.composition.composer import MangaComposer
from backend.core.image_generation.base import GeneratedImage
from backend.core.image_generation.local_svg_provider import LocalSVGProvider
from backend.core.image_generation.pollinations_provider import PollinationsProvider
from backend.core.manga_engine.engine import MangaEngine
from backend.core.pdf_export.exporter import PDFExporter
from backend.core.rag_adapter.local_document_provider import LocalDocumentProvider
from backend.library.store import LibraryStore


APP_TITLE = "MangaClass AI"
DEFAULT_DOCUMENT_PATH = Path("data/documents")
GOOGLE_API_ROOT = "https://generativelanguage.googleapis.com/v1beta"


def load_local_env() -> None:
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def get_config(name: str, default: str) -> str:
    try:
        secret_value = st.secrets.get(name)
    except Exception:
        secret_value = None
    return str(secret_value or os.getenv(name, default))


def get_google_api_key() -> str | None:
    load_local_env()
    try:
        secret_value = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    except Exception:
        secret_value = None
    return str(secret_value or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "") or None


def generate_google_image(api_key: str, model: str, prompt: str) -> tuple[bytes, str]:
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }
    request = urllib.request.Request(
        f"{GOOGLE_API_ROOT}/models/{model}:generateContent",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            message = json.loads(body).get("error", {}).get("message", body)
        except json.JSONDecodeError:
            message = body
        raise RuntimeError(f"Google API ({exc.code}) : {message}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Connexion à Google impossible : {exc.reason}") from exc

    for candidate in result.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime_type = inline.get("mimeType") or inline.get("mime_type") or "image/png"
                return base64.b64decode(inline["data"]), mime_type
    raise RuntimeError("La réponse Google ne contient aucune image.")


@st.cache_resource
def get_library_store() -> LibraryStore:
    path = Path(get_config("LIBRARY_PATH", "data/library.json"))
    return LibraryStore(path)


def apply_manga_design() -> None:
    st.markdown(
        """
        <style>
        :root {
          --paper: #FFF6E6;
          --paper-2: #FFEFD2;
          --ink: #1C1A33;
          --tomato: #FF5B3A;
          --sun: #FFD23F;
          --mint: #21C4A6;
          --sky: #3D7BFF;
        }
        html, body, [class*="stApp"] {
          background-color: var(--paper) !important;
          color: var(--ink) !important;
        }
        [data-testid="stHeader"] {
          background: var(--paper);
          border-bottom: 3px solid var(--ink);
        }
        [data-testid="stAppViewContainer"] {
          background-image: radial-gradient(rgba(28,26,51,.09) 1.2px, transparent 1.3px);
          background-size: 14px 14px;
        }
        [data-testid="stSidebar"] { background: #FFF9EE; border-right: 3px solid var(--ink); }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: var(--ink); }
        h1, h2, h3 { color: var(--ink) !important; font-family: "Arial Narrow", Impact, sans-serif; letter-spacing: .3px; }
        h1 { text-transform: uppercase; }
        .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 5rem; }
        .manga-hero {
          border: 3px solid var(--ink);
          border-radius: 18px;
          background: #fff;
          box-shadow: 6px 6px 0 var(--ink);
          padding: 34px;
          margin: 12px 0 32px;
        }
        .manga-hero h1 { font-size: clamp(42px, 6vw, 78px); line-height: .95; margin: 8px 0 20px; }
        .manga-hero .highlight {
          background: var(--sun);
          border: 3px solid var(--ink);
          border-radius: 10px;
          padding: 0 8px;
          box-shadow: 3px 3px 0 var(--ink);
          transform: rotate(-2deg);
          display: inline-block;
        }
        .manga-hero p { color: #4A4766; font-size: 18px; max-width: 720px; }
        .kicker { color: var(--tomato); font-family: "Comic Sans MS", cursive; font-size: 20px; transform: rotate(-2deg); display: inline-block; }
        .manga-card {
          border: 3px solid var(--ink);
          border-radius: 18px;
          background: #fff;
          box-shadow: 5px 5px 0 var(--ink);
          padding: 22px;
          height: 100%;
        }
        .manga-card .number { color: var(--tomato); font-family: Impact, sans-serif; font-size: 44px; }
        .manga-card h3 { margin: 4px 0 6px; }
        .manga-card p { color: #4A4766; }
        .stButton > button, [data-testid="stFormSubmitButton"] > button {
          border: 3px solid var(--ink) !important;
          border-radius: 14px !important;
          background: var(--tomato) !important;
          color: #fff !important;
          font-weight: 800 !important;
          box-shadow: 5px 5px 0 var(--ink) !important;
        }
        .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
          transform: translate(-2px,-2px);
          box-shadow: 7px 7px 0 var(--ink) !important;
        }
        [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
          border: 3px solid var(--ink) !important;
          border-radius: 12px !important;
          background: #fff !important;
        }
        [data-testid="stMetric"] {
          border: 3px solid var(--ink);
          border-radius: 18px;
          background: #fff;
          box-shadow: 5px 5px 0 var(--ink);
          padding: 14px;
        }
        [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
          background: var(--ink);
          color: var(--paper);
          border-radius: 999px;
        }
        [data-testid="stTabs"] [role="tab"] { font-weight: 800; }
        .source-ref {
          background: var(--paper-2);
          border: 2px solid var(--ink);
          border-radius: 10px;
          padding: 8px 10px;
          font-size: 13px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_home() -> None:
    st.markdown(
        """
        <section class="manga-hero">
          <span class="kicker">✦ Ton cours devient une histoire que tu comprends</span>
          <h1>Transforme ton <span class="highlight">cours</span><br>en manga.</h1>
          <p>Importe ton chapitre, choisis ton style, puis produis un livre pédagogique
          dont chaque notion peut être reliée à une source importée.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns(3)
    cards = [
        ("01", "Importe ton cours", "PDF ou documents texte. Les références restent attachées aux scènes."),
        ("02", "Choisis ton format", "Manga noir & blanc ou storyboard couleur pour l’interface MVP."),
        ("03", "Lis et télécharge", "Prépare les planches, vérifie les sources et exporte en PDF."),
    ]
    for column, (number, title, text) in zip((col1, col2, col3), cards):
        with column:
            st.markdown(
                f'<div class="manga-card"><div class="number">{number}</div>'
                f"<h3>{title}</h3><p>{text}</p></div>",
                unsafe_allow_html=True,
            )


def render_create() -> None:
    st.markdown("##  Créer mon manga")
    title = st.text_input("Titre du livre", "Découvrir la respiration cellulaire")
    query = st.text_input("Sujet à rechercher", "respiration")
    document_path = Path(get_config("LOCAL_DOCUMENT_PATH", str(DEFAULT_DOCUMENT_PATH)))
    provider = LocalDocumentProvider(document_path)

    col1, col2 = st.columns([2, 1])
    with col1:
        level = st.pills(
            "Niveau",
            ["Seconde", "Première", "Terminale"],
            selection_mode="single",
            default="Première",
        )
        style = st.pills(
            "Style graphique",
            ["Manga", "Webtoon"],
            selection_mode="single",
            default="Manga",
        )
        pages = st.slider("Nombre de pages", 2, 8, 4)
    with col2:
        st.metric("Documents", len(list(document_path.rglob("*"))) if document_path.exists() else 0)
        st.metric("Cases estimées", pages * 2)

    if st.button("Préparer les scènes", type="primary"):
        references = provider.search(query, limit=pages * 2)
        if not references:
            st.warning(
                "Aucune référence trouvée. Ajoutez des fichiers .txt ou .md dans "
                f"{document_path}."
            )
            st.session_state.pop("manga_plan", None)
            return
        st.session_state["manga_plan"] = MangaEngine().generate(title, references)
        st.session_state["manga_style"] = style
        st.success(f"{len(references)} référence(s) trouvée(s).")

    plan = st.session_state.get("manga_plan")
    if plan is None:
        st.info("Préparez les scènes à partir d’un document local pour continuer.")
        return

    st.markdown("### Scènes préparées")
    for panel in plan.panels:
        with st.container(border=True):
            st.markdown(f"**{panel.scene}**")
            st.write(panel.narration)
            st.markdown(
                '<div class="source-ref">Sources : '
                + ", ".join(reference.id for reference in panel.references)
                + "</div>",
                unsafe_allow_html=True,
            )

    image_source = st.pills(
        "Source des images",
        [
            "SVG local (hors-ligne)",
            "Pollinations (gratuit, sans clé)",
            "Google (IA)",
        ],
        default="SVG local (hors-ligne)",
        selection_mode="single",
    )

    if st.button("Créer le PDF", type="primary"):
        with tempfile.TemporaryDirectory() as temp_dir:
            svg_provider = LocalSVGProvider(temp_dir)
            pollinations_provider = PollinationsProvider()
            google_api_key = get_google_api_key()
            google_model = get_config(
                "GOOGLE_AI_IMAGE_MODEL", "gemini-2.5-flash-image"
            )
            scenes = []
            for index, panel in enumerate(plan.panels):
                prompt = f"{plan.title} — {panel.scene}"
                if image_source == "Google (IA)":
                    if not google_api_key:
                        st.error(
                            "Clé Google non configurée. Ajoutez GEMINI_API_KEY dans .env."
                        )
                        st.stop()
                    image_bytes, mime_type = generate_google_image(
                        google_api_key, google_model, prompt
                    )
                    image = GeneratedImage(
                        id=f"panel-{index}", format=mime_type, content=image_bytes
                    )
                elif image_source == "Pollinations (gratuit, sans clé)":
                    image = pollinations_provider.generate(
                        prompt, f"panel-{index}"
                    )
                else:
                    image = svg_provider.generate(prompt, f"panel-{index}")
                scenes.append((panel.scene, panel.narration, image, panel.references))
            composition = MangaComposer().compose(plan.title, scenes)
            pdf_path = PDFExporter().export(composition, Path(temp_dir) / "manga.pdf")
            pdf_bytes = pdf_path.read_bytes()
        st.download_button(
            "Télécharger le PDF",
            data=pdf_bytes,
            file_name="mangaclass-ai.pdf",
            mime="application/pdf",
        )


def render_library() -> None:
    st.markdown("## Bibliothèque")
    store = get_library_store()
    with st.form("new_project"):
        title = st.text_input("Titre")
        description = st.text_area("Description")
        submitted = st.form_submit_button("Ajouter à la bibliothèque")
        if submitted:
            try:
                store.add(title, description)
                st.success("Projet ajouté.")
            except ValueError as exc:
                st.error(str(exc))

    items = store.list()
    if not items:
        st.info("Aucun projet pour le moment.")
        return
    columns = st.columns(3)
    for index, item in enumerate(items):
        with columns[index % 3]:
            st.markdown(
                f'<div class="manga-card"><span style="color:#FF5B3A;font-weight:800">'
                f'{item["status"].upper()}</span><h3>{item["title"]}</h3>'
                f'<p>{item.get("description") or "Sans description"}</p></div>',
                unsafe_allow_html=True,
            )


def render_documents() -> None:
    st.markdown("## Documents locaux")
    document_path = Path(get_config("LOCAL_DOCUMENT_PATH", str(DEFAULT_DOCUMENT_PATH)))
    if not document_path.exists():
        st.info(
            f"Le dossier {document_path} n'existe pas encore. "
            "Créez-le et ajoutez des fichiers .txt ou .md."
        )
        return
    documents = sorted(
        path
        for path in document_path.rglob("*")
        if path.is_file() and path.suffix.casefold() in {".txt", ".md"}
    )
    if not documents:
        st.info("Aucun document .txt ou .md trouvé.")
        return
    st.write(f"{len(documents)} document(s) trouvé(s).")
    for document in documents:
        st.caption(str(document))


def render_google_image_test() -> None:
    st.markdown("## Test génération Google")
    api_key = get_google_api_key()
    if api_key:
        st.success("Clé Google détectée.")
    else:
        st.warning(
            "Aucune clé détectée. Configurez `GEMINI_API_KEY` dans `.env`, "
            "l’environnement Streamlit ou les secrets Streamlit."
        )

    try:
        default_model = st.secrets.get("GOOGLE_AI_IMAGE_MODEL")
    except Exception:
        default_model = None
    model = str(
        default_model
        or os.getenv("GOOGLE_AI_IMAGE_MODEL", "gemini-2.5-flash-image")
    )
    prompt = st.text_area(
        "Prompt",
        "Une illustration simple d'un microscope en bande dessinée éducative.",
        height=140,
    )
    st.caption(f"Modèle : `{model}`")

    if st.button("Générer avec Google", type="primary", disabled=not api_key):
        if not prompt.strip():
            st.error("Saisissez un prompt.")
            return
        with st.spinner("Génération de l’image…"):
            try:
                image_bytes, mime_type = generate_google_image(api_key, model, prompt)
            except Exception as exc:
                st.error(str(exc))
                return
        st.image(image_bytes, caption=prompt)
        extension = "png" if "png" in mime_type else "jpg" if "jpeg" in mime_type else "img"
        st.download_button(
            "Télécharger l’image",
            data=image_bytes,
            file_name=f"mangaclass-google-test.{extension}",
            mime=mime_type,
        )


st.set_page_config(page_title=APP_TITLE, page_icon="漫", layout="wide")
apply_manga_design()

home, create, google_test, library, documents = st.tabs(
    ["Accueil", "Créer", "Test image Google", "Bibliothèque", "Documents"]
)
with home:
    render_home()
with create:
    render_create()
with google_test:
    render_google_image_test()
with library:
    render_library()
with documents:
    render_documents()
