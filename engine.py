from functools import lru_cache
from pathlib import Path
import hashlib

from llama_index.core import (
    SimpleDirectoryReader,
    VectorStoreIndex,
)
from llama_index.core.ingestion import (
    IngestionPipeline,
)
from llama_index.core.node_parser import (
    SentenceSplitter,
)
from llama_index.vector_stores.qdrant import (
    QdrantVectorStore,
)
from qdrant_client import QdrantClient

from config.settings import get_settings
from models.llm import (
    configure_llamaindex,
    get_embed_model,
    get_llm,
)


configure_llamaindex()


@lru_cache(maxsize=1)
def get_qdrant_client():

    settings = get_settings()

    return QdrantClient(
        path=settings.qdrant_path
    )


@lru_cache(maxsize=1)
def get_vector_store():

    settings = get_settings()

    return QdrantVectorStore(
        client=get_qdrant_client(),
        collection_name=(
            settings.qdrant_collection
        ),
    )


def file_hash(
    path: Path,
):

    hasher = hashlib.sha256()

    with path.open("rb") as file:

        for block in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):

            hasher.update(block)

    return hasher.hexdigest()


def ingest_directory():

    settings = get_settings()

    supported = {
        ".pdf",
        ".txt",
        ".md",
        ".docx",
        ".csv",
        ".xlsx",
    }

    paths = [
        path
        for path in Path(
            settings.data_dir
        ).iterdir()
        if (
            path.is_file()
            and path.suffix.lower()
            in supported
        )
    ]

    if not paths:

        return 0

    documents = []

    for path in paths:

        reader = SimpleDirectoryReader(
            input_files=[
                str(path)
            ],
            filename_as_id=True,
        )

        loaded = reader.load_data()

        for document in loaded:

            document.metadata.update(
                {
                    "file_name": path.name,
                    "file_hash": file_hash(
                        path
                    ),
                }
            )

            documents.append(
                document
            )

    pipeline = IngestionPipeline(
        transformations=[
            SentenceSplitter(
                chunk_size=(
                    settings.chunk_size
                ),
                chunk_overlap=(
                    settings.chunk_overlap
                ),
            ),
            get_embed_model(),
        ],
        vector_store=get_vector_store(),
    )

    pipeline.run(
        documents=documents,
        num_workers=1,
    )

    get_index.cache_clear()

    return len(paths)


@lru_cache(maxsize=1)
def get_index():

    return VectorStoreIndex.from_vector_store(
        get_vector_store(),
        embed_model=get_embed_model(),
    )


def has_collection():

    settings = get_settings()

    client = get_qdrant_client()

    return client.collection_exists(
        settings.qdrant_collection
    )


def query_rag(
    question: str,
    top_k: int | None = None,
):

    settings = get_settings()

    if not has_collection():

        return {
            "answer": (
                "The knowledge base is empty. "
                "Upload documents and click "
                "'Index documents'."
            ),
            "sources": [],
        }

    engine = get_index().as_query_engine(
        similarity_top_k=(
            top_k
            or settings.top_k
        ),
        llm=get_llm(),
        response_mode="compact",
    )

    response = engine.query(
        question
    )

    sources = []

    for node in (
        getattr(
            response,
            "source_nodes",
            [],
        )
        or []
    ):

        metadata = (
            node.node.metadata
            or {}
        )

        sources.append(
            {
                "file": metadata.get(
                    "file_name",
                    "Unknown",
                ),
                "page": (
                    metadata.get(
                        "page_label"
                    )
                    or metadata.get(
                        "page"
                    )
                    or "-"
                ),
                "score": (
                    round(
                        float(node.score),
                        3,
                    )
                    if node.score is not None
                    else None
                ),
                "text": (
                    node.node.get_content()
                    [:500]
                ),
            }
        )

    return {
        "answer": str(response),
        "sources": sources,
    }


def save_uploaded_file(
    uploaded_file,
):

    settings = get_settings()

    name = Path(
        uploaded_file.name
    ).name

    destination = (
        Path(settings.data_dir)
        / name
    )

    with destination.open("wb") as file:

        file.write(
            uploaded_file.getbuffer()
        )

    return name