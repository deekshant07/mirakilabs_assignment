
"""
Create Hybrid Indexing Pipeline
========================================

Single index for all retrieval techniques with:
- Chunking: AST Code Chunker
- Dense embeddings: Voyage-4-lite (2048d)
- Sparse embeddings: Qdrant/bm25

Pipeline Flow:
Files → Router → Converters → Joiner → Cleaner
  → ASTCodeChunker → DenseEmbedder → SparseEmbedder → Writer

Usage:
    from indexing import create_hybrid_pipeline
    pipeline, config = create_hybrid_pipeline(collection_name="hybrid_index")
"""

import os
import sys
import logging
from pathlib import Path
from typing import Dict, Any, Tuple
from dotenv import load_dotenv

# Haystack core imports
from haystack import Pipeline
from haystack.components.converters import MarkdownToDocument, TextFileToDocument
from haystack.components.preprocessors import DocumentCleaner
from haystack.components.routers import FileTypeRouter
from haystack.components.joiners import DocumentJoiner
from haystack.components.writers import DocumentWriter

# Voyage embedder for dense
from haystack_integrations.components.embedders.voyage_embedders import VoyageDocumentEmbedder

# FastEmbed for sparse (BM25)
from haystack_integrations.components.embedders.fastembed import FastembedSparseDocumentEmbedder

# Qdrant import
from haystack_integrations.document_stores.qdrant import QdrantDocumentStore
from haystack.utils import Secret

# Path resolution
SCRIPT_DIR = Path(__file__).resolve().parent
INDEXING_DIR = SCRIPT_DIR  # indexing/
RETRIEVAL_DIR = INDEXING_DIR.parent
PROJECT_ROOT = RETRIEVAL_DIR.parent  # rag-workshop-classroom/

# Add paths for local imports
sys.path.insert(0, str(RETRIEVAL_DIR))
sys.path.insert(0, str(INDEXING_DIR))

# Local imports
from chunkers.ast_code_chunker import ASTCodeChunkerComponent

logger = logging.getLogger(__name__)

# Voyage-4-lite config
VOYAGE_MODEL = "voyage-4-lite"
VOYAGE_DIMENSION = 2048
VOYAGE_MAX_TOKENS = 32000


def load_environment() -> Dict[str, Any]:
    """Load environment variables from project root."""
    env_path = PROJECT_ROOT / ".env"
    load_dotenv(env_path)

    required_vars = [
        "QDRANT_URL",
        "QDRANT_API_KEY",
        "VOYAGE_API_KEY",
    ]

    for var in required_vars:
        if not os.getenv(var):
            raise ValueError(f"Missing required environment variable: {var}")

    return {
        "qdrant_url": os.getenv("QDRANT_URL"),
        "qdrant_api_key": os.getenv("QDRANT_API_KEY"),
        "voyage_model": VOYAGE_MODEL,
        "embedding_dimension": VOYAGE_DIMENSION,
        "max_tokens": VOYAGE_MAX_TOKENS,
        "sparse_model": "Qdrant/bm25"  # BM25 for keyword matching
    }


def create_hybrid_pipeline(
    collection_name: str = "hybrid_index",
) -> Tuple[Pipeline, Dict[str, Any]]:
    """
    Create hybrid indexing pipeline.

    Args:
        collection_name: Qdrant collection name

    Returns:
        Tuple[Pipeline, dict]: (pipeline, env_config)
    """
    env_config = load_environment()

    print("=" * 80)
    print("HYBRID INDEXING PIPELINE")
    print("=" * 80)
    print(f"Dense Model: {env_config['voyage_model']} ({env_config['embedding_dimension']}d)")
    print(f"Sparse Model: {env_config['sparse_model']}")
    print(f"Collection: {collection_name}")
    print(f"Chunking: AST (code) + Word-based (markdown)")
    print("=" * 80)

    # Create Qdrant document store with hybrid support
    print("\nCreating Qdrant document store...")
    document_store = QdrantDocumentStore(
        url=env_config["qdrant_url"],
        index=collection_name,
        api_key=Secret.from_env_var("QDRANT_API_KEY"),
        embedding_dim=env_config["embedding_dimension"],
        recreate_index=True,  # Fresh index
        return_embedding=True,
        wait_result_from_api=True,
        timeout=120,  # Longer timeout for Voyage API
        use_sparse_embeddings=True  # Enable hybrid (dense + sparse)
    )
    print(f"Qdrant collection ready: {collection_name} (hybrid mode)")

    # Create pipeline
    pipeline = Pipeline()

    # 1. File Type Router
    pipeline.add_component("file_type_router", FileTypeRouter(
        mime_types=["text/plain", "text/markdown"]
    ))

    # 2. Document Converters
    pipeline.add_component("text_file_converter", TextFileToDocument())
    pipeline.add_component("markdown_converter", MarkdownToDocument())

    # 3. Document Joiner
    pipeline.add_component("document_joiner", DocumentJoiner())

    # 4. Document Cleaner
    pipeline.add_component("document_cleaner", DocumentCleaner(
        remove_empty_lines=True,
        remove_extra_whitespaces=True,
        remove_repeated_substrings=False
    ))

    # 5. AST Code Chunker
    pipeline.add_component("ast_chunker", ASTCodeChunkerComponent(
        code_chunk_size=2048,
        markdown_chunk_size=3000  # ~500-600 words, recursive splitter
    ))

    # 6. Dense Embedder (Voyage-4-lite)
    pipeline.add_component("dense_embedder", VoyageDocumentEmbedder(
        model=env_config["voyage_model"],
        output_dimension=env_config["embedding_dimension"],
    ))

    # 8. Sparse Embedder (BM25)
    pipeline.add_component("sparse_embedder", FastembedSparseDocumentEmbedder(
        model=env_config["sparse_model"],
        progress_bar=True
    ))

    # 9. Document Writer
    pipeline.add_component("document_writer", DocumentWriter(
        document_store=document_store
    ))

    # Connect pipeline
    print("\nConnecting pipeline components...")

    # Route files by type
    pipeline.connect("file_type_router.text/plain", "text_file_converter.sources")
    pipeline.connect("file_type_router.text/markdown", "markdown_converter.sources")

    # Join documents
    pipeline.connect("text_file_converter.documents", "document_joiner.documents")
    pipeline.connect("markdown_converter.documents", "document_joiner.documents")

    # Clean → Chunk → Embed
    pipeline.connect("document_joiner.documents", "document_cleaner.documents")
    pipeline.connect("document_cleaner.documents", "ast_chunker.documents")

    # Hybrid embedding: dense → sparse → writer
    pipeline.connect("ast_chunker.documents", "dense_embedder.documents")
    pipeline.connect("dense_embedder.documents", "sparse_embedder.documents")
    pipeline.connect("sparse_embedder.documents", "document_writer.documents")

    print("Pipeline created successfully!")
    print(f"  - Chunking: AST (code) + Word-based (markdown)")
    print(f"  - Dense: {env_config['voyage_model']} ({env_config['embedding_dimension']}d)")
    print(f"  - Sparse: {env_config['sparse_model']}")

    return pipeline, env_config


def main():
    """Test pipeline creation."""
    try:
        pipeline, env_config = create_hybrid_pipeline()

        print("\n" + "=" * 60)
        print("PIPELINE CREATION TEST")
        print("=" * 60)
        print(f"Pipeline created successfully")
        print(f"Components: {len(pipeline.graph.nodes)}")
        print(f"Connections: {len(pipeline.graph.edges)}")

        print("\nPipeline components:")
        for i, component_name in enumerate(pipeline.graph.nodes, 1):
            print(f"   {i}. {component_name}")

    except Exception as e:
        print(f"Pipeline creation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
