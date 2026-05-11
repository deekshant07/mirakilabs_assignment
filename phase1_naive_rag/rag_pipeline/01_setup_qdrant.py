"""
Setup Qdrant Document Store
===========================

Initializes a QdrantDocumentStore connection with support for custom collection names.

Usage:
    python 01_setup_qdrant.py
    python 01_setup_qdrant.py --collection mcp_large_test
"""

import os
import sys
import argparse
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from haystack_integrations.document_stores.qdrant import QdrantDocumentStore
from haystack.utils import Secret

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent


def load_environment() -> dict:
    """Load and validate required environment variables."""
    load_dotenv(PROJECT_ROOT / ".env")

    required_vars = [
        "QDRANT_URL",
        "QDRANT_API_KEY",
        "QDRANT_COLLECTION_PHASE1",
        "EMBEDDING_DIMENSION"
    ]

    env_vars = {}
    missing_vars = []

    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
        env_vars[var] = value

    if missing_vars:
        raise ValueError(f"Missing required environment variables: {missing_vars}")

    return env_vars


def create_qdrant_document_store(collection_name: str = None, recreate_index: bool = True) -> QdrantDocumentStore:
    """
    Create and configure QdrantDocumentStore for MCP documentation.

    Args:
        collection_name: Custom collection name (overrides env var if provided)
        recreate_index: Set True for a fresh collection, False to connect to existing.

    Returns:
        Configured QdrantDocumentStore instance
    """
    env_vars = load_environment()

    actual_collection_name = collection_name or env_vars["QDRANT_COLLECTION_PHASE1"]

    print(f"Connecting to: {env_vars['QDRANT_URL']}")
    print(f"Collection: {actual_collection_name}")
    print(f"Embedding dimensions: {env_vars['EMBEDDING_DIMENSION']}")

    try:
        document_store = QdrantDocumentStore(
            url=env_vars["QDRANT_URL"],
            index=actual_collection_name,
            api_key=Secret.from_env_var("QDRANT_API_KEY"),
            embedding_dim=int(env_vars["EMBEDDING_DIMENSION"]),
            recreate_index=recreate_index,
            return_embedding=True,
            wait_result_from_api=True,
            hnsw_config={
                "m": 16,
                "ef_construct": 200,
            }
        )

        print("Qdrant Document Store initialized.")
        return document_store

    except Exception as e:
        print(f"Failed to initialize Qdrant Document Store: {str(e)}")
        raise


def test_connection(document_store: QdrantDocumentStore) -> bool:
    """
    Verify the Qdrant connection by checking document count and writing a test document.

    Returns:
        True if connection works, False otherwise
    """
    try:
        count = document_store.count_documents()
        print(f"Documents in collection: {count}")

        if count == 0:
            from haystack.dataclasses import Document

            test_doc = Document(
                content="Test document for MCP RAG system.",
                meta={"test": True, "source": "connection_test"}
            )

            document_store.write_documents([test_doc])
            new_count = document_store.count_documents()
            print(f"Test document written. New count: {new_count}")

        return True

    except Exception as e:
        print(f"Connection test failed: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Setup Qdrant Document Store for MCP RAG")
    parser.add_argument("--collection", help="Custom collection name (overrides .env setting)")
    parser.add_argument("--no-recreate", action="store_true", help="Connect to existing collection without recreating")

    args = parser.parse_args()

    collection_name = args.collection
    recreate_index = not args.no_recreate

    print("Setting up Qdrant Document Store for MCP RAG")
    print("=" * 60)

    try:
        document_store = create_qdrant_document_store(
            collection_name=collection_name,
            recreate_index=recreate_index
        )

        if test_connection(document_store):
            print("\nQdrant Document Store ready.")
        else:
            print("\nSetup completed but connection test failed.")
            sys.exit(1)

    except Exception as e:
        print(f"\nSetup failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
