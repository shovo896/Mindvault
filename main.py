"""Document ingestion helpers for the Mindvault knowledge base."""

from __future__ import annotations

import logging
import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING
from flask import Flask, render_template

app = Flask(__name__, template_folder="template", static_folder="static")



if TYPE_CHECKING:
    from langchain_core.documents import Document
    from model.vectorstore import VectorStore
    from services.llm_service import LLMService
    from services.storage_service import S3Storage


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)



@app.route("/")
def index():
    return render_template("index.html")





def process_document(file_path: str | Path) -> list[Document]:
    """Load a local PDF or text file and split it into retrieval-ready chunks.

    The source is copied to a temporary directory so loaders that need an
    on-disk file can operate safely. The returned ``Document`` objects retain
    their metadata and can be passed directly to ``VectorStore.add_documents``.
    """
    source = Path(file_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Document not found: {source}")

    suffix = source.suffix.lower()
    if suffix not in {".pdf", ".txt"}:
        raise ValueError("Unsupported file type. Only PDF and TXT files are supported.")

    # Keep module imports lightweight: this lets commands such as ``--help``
    # work even when optional ingestion dependencies are not installed yet.
    from langchain_community.document_loaders import PyPDFLoader, TextLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    with tempfile.TemporaryDirectory(prefix="mindvault_") as temporary_directory:
        temporary_path = Path(temporary_directory) / source.name
        shutil.copy2(source, temporary_path)

        if suffix == ".pdf":
            documents = PyPDFLoader(str(temporary_path)).load()
        else:
            documents = TextLoader(str(temporary_path), encoding="utf-8").load()

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    ).split_documents(documents)
    logger.info("Processed %s into %d chunks.", source.name, len(chunks))
    return chunks


def get_services() -> tuple[VectorStore, S3Storage, LLMService]:
    """Create external services only when the application actually needs them."""
    from config import Config
    from model.vectorstore import VectorStore
    from services.llm_service import LLMService
    from services.storage_service import S3Storage

    persist_directory = getattr(Config, "VECTOR_STORE_DIR", None) or getattr(
        Config, "VECTOR_STORE_PATH", None
    ) or "vector_store"
    vector_store = VectorStore(persist_directory=persist_directory)
    storage_service = S3Storage()
    llm_service = LLMService(retriever=vector_store.vectorstore.as_retriever())
    return vector_store, storage_service, llm_service


def ingest_document(file_path: str | Path) -> int:
    """Chunk and store one local document, returning the number of chunks."""
    vector_store, _, _ = get_services()
    chunks = process_document(file_path)
    vector_store.add_documents(chunks)
    return len(chunks)



@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if file:
        # Save the uploaded file to a temporary location
        with tempfile.TemporaryDirectory(prefix="mindvault_") as temporary_directory:
            temporary_path = Path(temporary_directory) / file.filename
            file.save(str(temporary_path))

            # Process the uploaded document
            num_chunks = ingest_document(temporary_path)

        return jsonify({"message": f"Successfully added {num_chunks} chunks."}), 200

    return jsonify({"error": "Failed to upload file"}), 500


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Add a PDF or TXT file to Mindvault.")
    parser.add_argument("file", type=Path, help="Path to a PDF or UTF-8 text file")
    arguments = parser.parse_args()
    print(f"Added {ingest_document(arguments.file)} chunks.")
