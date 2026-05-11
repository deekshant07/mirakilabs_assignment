"""
FastEmbed Indexing Pipeline
============================

Indexing pipeline using FastEmbed BAAI/bge-large-en-v1.5 for generating
1024-dimensional embeddings. Supports .md, .txt, and .py files.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

from haystack import Pipeline
from haystack.components.converters import MarkdownToDocument, TextFileToDocument
from haystack.components.preprocessors import DocumentCleaner, DocumentSplitter
from haystack.components.routers import FileTypeRouter
from haystack.components.joiners import DocumentJoiner
from haystack.components.writers import DocumentWriter

from haystack_integrations.components.embedders.fastembed import FastembedDocumentEmbedder
from haystack_integrations.document_stores.qdrant import QdrantDocumentStore
from haystack.utils import Secret

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent


def load_environment():
    """Load and validate required environment variables."""
    load_dotenv(PROJECT_ROOT / ".env")

    required_vars = [
        "QDRANT_URL",
        "QDRANT_API_KEY",
        "QDRANT_COLLECTION_PHASE1",
        "FASTEMBED_MODEL",
        "EMBEDDING_DIMENSION"
    ]

    for var in required_vars:
        if not os.getenv(var):
            raise ValueError(f"Missing required environment variable: {var}")

    return {
        "qdrant_url": os.getenv("QDRANT_URL"),
        "qdrant_api_key": os.getenv("QDRANT_API_KEY"),
        "collection_name": os.getenv("QDRANT_COLLECTION_PHASE1"),
        "fastembed_model": os.getenv("FASTEMBED_MODEL", "BAAI/bge-large-en-v1.5"),
        "embedding_dimension": int(os.getenv("EMBEDDING_DIMENSION", "1024")),
        "batch_size": int(os.getenv("FASTEMBED_BATCH_SIZE", "32"))
    }


def create_fastembed_indexing_pipeline(collection_name: str = None):
    """
    Create a FastEmbed indexing pipeline.

    Args:
        collection_name: Custom collection name; falls back to env default if None.

    Returns:
        Tuple of (pipeline, env_config)
    """
    env_config = load_environment()

    actual_collection_name = collection_name or env_config["collection_name"]

    print(f"Model: {env_config['fastembed_model']}")
    print(f"Dimensions: {env_config['embedding_dimension']}")
    print(f"Collection: {actual_collection_name}")
    print(f"Batch size: {env_config['batch_size']}")

    document_store = QdrantDocumentStore(
        url=env_config["qdrant_url"],
        index=actual_collection_name,
        api_key=Secret.from_env_var("QDRANT_API_KEY"),
        embedding_dim=env_config["embedding_dimension"],
        recreate_index=False,
        return_embedding=True,
        wait_result_from_api=True
    )

    pipeline = Pipeline()

    pipeline.add_component("file_type_router", FileTypeRouter(mime_types=[
        "text/plain", "text/markdown"
    ]))

    pipeline.add_component("text_file_converter", TextFileToDocument())
    pipeline.add_component("markdown_converter", MarkdownToDocument())
    pipeline.add_component("document_joiner", DocumentJoiner())

    pipeline.add_component("document_cleaner", DocumentCleaner(
        remove_empty_lines=True,
        remove_extra_whitespaces=True,
        remove_repeated_substrings=False
    ))

    pipeline.add_component("document_splitter", DocumentSplitter(
        split_by="word",
        split_length=400,
        split_overlap=50
    ))

    pipeline.add_component("fastembed_embedder", FastembedDocumentEmbedder(
        model=env_config["fastembed_model"],
        batch_size=env_config["batch_size"],
        progress_bar=True,
        parallel=None,
    ))

    pipeline.add_component("document_writer", DocumentWriter(document_store=document_store))

    pipeline.connect("file_type_router.text/plain", "text_file_converter.sources")
    pipeline.connect("file_type_router.text/markdown", "markdown_converter.sources")
    pipeline.connect("text_file_converter.documents", "document_joiner.documents")
    pipeline.connect("markdown_converter.documents", "document_joiner.documents")
    pipeline.connect("document_joiner.documents", "document_cleaner.documents")
    pipeline.connect("document_cleaner.documents", "document_splitter.documents")
    pipeline.connect("document_splitter.documents", "fastembed_embedder.documents")
    pipeline.connect("fastembed_embedder.documents", "document_writer.documents")

    print("Indexing pipeline ready.")
    return pipeline, env_config


def main():
    try:
        pipeline, env_config = create_fastembed_indexing_pipeline()

        print("\n" + "=" * 60)
        print("FASTEMBED INDEXING PIPELINE SUMMARY")
        print("=" * 60)
        print(f"Model:      {env_config['fastembed_model']}")
        print(f"Dimensions: {env_config['embedding_dimension']}")
        print(f"Batch size: {env_config['batch_size']}")
        print(f"Collection: {env_config['collection_name']}")

        graph = pipeline.graph
        print(f"\nComponents:  {len(graph.nodes)}")
        print(f"Connections: {len(graph.edges)}")

        expected_components = [
            "file_type_router", "text_file_converter", "markdown_converter",
            "document_joiner", "document_cleaner", "document_splitter",
            "fastembed_embedder", "document_writer"
        ]

        missing_components = [c for c in expected_components if c not in graph.nodes]
        if missing_components:
            print(f"Missing components: {missing_components}")
        else:
            print("All expected components present.")

    except Exception as e:
        print(f"Failed to create pipeline: {str(e)}")
        raise


if __name__ == "__main__":
    main()
