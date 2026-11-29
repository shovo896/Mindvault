"""Flask web application for the Mindvault document knowledge base."""

from __future__ import annotations

import logging
import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

if TYPE_CHECKING:
    from langchain_core.documents import Document
    from model.vectorstore import VectorStore
    from services.llm_service import LLMService


ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_UPLOAD_SIZE_BYTES = 25 * 1024 * 1024

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder="template", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_SIZE_BYTES


def _validate_document_path(file_path: str | Path) -> Path:
    """Return a verified local document path or raise a useful error."""
    source = Path(file_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Document not found: {source}")
    if source.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type. Only PDF and TXT files are supported.")
    return source


def process_document(file_path: str | Path) -> list[Document]:
    """Load a local PDF or text file and split it into retrieval-ready chunks."""
    source = _validate_document_path(file_path)

    # Keep application startup fast and do not require document libraries to
    # render the home page.
    from langchain_community.document_loaders import PyPDFLoader, TextLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    with tempfile.TemporaryDirectory(prefix="mindvault_") as temporary_directory:
        temporary_path = Path(temporary_directory) / source.name
        shutil.copy2(source, temporary_path)

        if source.suffix.lower() == ".pdf":
            documents = PyPDFLoader(str(temporary_path)).load()
        else:
            documents = TextLoader(str(temporary_path), encoding="utf-8").load()

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    ).split_documents(documents)
    logger.info("Processed %s into %d chunks.", source.name, len(chunks))
    return chunks


def get_vector_store() -> VectorStore:
    """Create the vector store only for requests that need it."""
    from config import Config
    from model.vectorstore import VectorStore

    persist_directory = getattr(Config, "VECTOR_STORE_DIR", None) or getattr(
        Config, "VECTOR_STORE_PATH", None
    ) or "vector_store"
    return VectorStore(persist_directory=persist_directory)


def get_llm_service(vector_store: VectorStore) -> LLMService:
    """Create the LLM service with the active vector-store retriever."""
    from services.llm_service import LLMService

    return LLMService(retriever=vector_store.vectorstore.as_retriever())


def ingest_document(file_path: str | Path) -> int:
    """Chunk and store one local document, returning its chunk count."""
    chunks = process_document(file_path)
    vector_store = get_vector_store()
    vector_store.add_documents(chunks)
    return len(chunks)


@app.get("/")
def index():
    """Render the Mindvault workspace."""
    return render_template("index.html")


@app.post("/upload")
def upload():
    """Validate, process, and index an uploaded PDF or text document."""
    uploaded_file = request.files.get("file")
    if uploaded_file is None:
        return jsonify(error="No file was provided."), 400
    if not uploaded_file.filename:
        return jsonify(error="Please select a file."), 400

    filename = secure_filename(uploaded_file.filename)
    if not filename or Path(filename).suffix.lower() not in ALLOWED_EXTENSIONS:
        return jsonify(error="Only PDF and TXT files are supported."), 400

    try:
        with tempfile.TemporaryDirectory(prefix="mindvault_upload_") as temporary_directory:
            temporary_path = Path(temporary_directory) / filename
            uploaded_file.save(temporary_path)
            chunk_count = ingest_document(temporary_path)
    except (OSError, ValueError) as error:
        logger.warning("Upload rejected for %s: %s", filename, error)
        return jsonify(error=str(error)), 400
    except Exception:
        logger.exception("Unable to process upload: %s", filename)
        return jsonify(error="The document could not be processed. Check server logs."), 500

    return jsonify(message="Document indexed successfully.", chunks=chunk_count), 201


@app.post("/ask")
def ask():
    """Answer a question using documents currently stored in Mindvault."""
    payload = request.get_json(silent=True) or request.form
    question = str(payload.get("question", "")).strip()
    if not question:
        return jsonify(error="Please enter a question."), 400

    try:
        vector_store = get_vector_store()
        answer = get_llm_service(vector_store).get_response(question)
    except ValueError as error:
        logger.warning("Question rejected: %s", error)
        return jsonify(error=str(error)), 400
    except Exception:
        logger.exception("Unable to answer question")
        return jsonify(error="Mindvault could not answer that question. Check server logs."), 500

    return jsonify(answer=answer), 200


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify(error="File is too large. The maximum upload size is 25 MB."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
