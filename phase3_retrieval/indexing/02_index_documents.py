
"""
Index Documents with Hybrid Pipeline
===============================================

Indexes MCP documentation using hybrid pipeline:
- AST code chunking
- Dense + Sparse embeddings

Creates collection: hybrid_index

Usage:
    # Test mode (10 files)
    python 02_index_documents.py --test

    # Full mode (all files)
    python 02_index_documents.py --full
"""

import argparse
import json
import time
import sys
from pathlib import Path
from typing import List, Tuple, Dict

# Path resolution
SCRIPT_DIR = Path(__file__).resolve().parent
INDEXING_DIR = SCRIPT_DIR
RETRIEVAL_DIR = INDEXING_DIR.parent
PROJECT_ROOT = RETRIEVAL_DIR.parent  # rag-workshop-classroom/
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"

# Add paths for local imports
sys.path.insert(0, str(INDEXING_DIR))

# Import pipeline creator
from importlib import import_module
pipeline_module = import_module("01_create_hybrid_pipeline")
create_hybrid_pipeline = pipeline_module.create_hybrid_pipeline


def load_manifest(manifest_file: Path) -> dict:
    """Load deduplication manifest."""
    if not manifest_file.exists():
        raise FileNotFoundError(
            f"Manifest not found: {manifest_file}\n"
            f"Expected at: {manifest_file.absolute()}"
        )

    with open(manifest_file, 'r') as f:
        return json.load(f)


def get_data_files(manifest_file: Path, test_mode: bool = True) -> Tuple[List[str], Dict]:
    """
    Get list of files from manifest.

    Args:
        manifest_file: Path to selected_files_manifest.json
        test_mode: If True, use 10-file sample (5 code + 5 docs)

    Returns:
        Tuple[List[str], Dict]: (file_paths, metadata_map)
    """
    print("Loading deduplication manifest...")
    manifest = load_manifest(manifest_file)

    print(f"   Total files in manifest: {manifest['manifest_metadata']['files_selected']}")
    print(f"   Deduplication reduction: {manifest['manifest_metadata']['reduction_percentage']}%")

    # Get selected files
    selected_entries = [
        entry for entry in manifest['selected_files']
        if entry['selected']
    ]

    if test_mode:
        # Get balanced sample: 5 code + 5 docs
        code_entries = [e for e in selected_entries if e.get('content_type') == 'code']
        doc_entries = [e for e in selected_entries if e.get('content_type') == 'documentation']

        selected_entries = code_entries[:5] + doc_entries[:5]

        print(f"TEST MODE: Using 10-file sample")
        print(f"   Code files: {len([e for e in selected_entries if e.get('content_type') == 'code'])}")
        print(f"   Doc files: {len([e for e in selected_entries if e.get('content_type') == 'documentation'])}")
    else:
        print("FULL MODE: Processing all deduplicated files")

    file_paths = [entry['filepath'] for entry in selected_entries]

    # Build metadata map: filepath → metadata
    metadata_map = {
        entry['filepath']: {
            'content_type': entry.get('content_type', 'documentation'),
            'source_dir': entry.get('source_dir', ''),
            'selection_reason': entry.get('selection_reason', '')
        }
        for entry in selected_entries
    }

    print(f"Files to process: {len(file_paths)}")

    return file_paths, metadata_map


def index_documents(
    files_to_process: List[str],
    collection_name: str = "hybrid_index"
) -> dict:
    """
    Index documents using hybrid pipeline.

    Args:
        files_to_process: List of file paths to index
        collection_name: Qdrant collection name

    Returns:
        dict: Indexing results
    """
    print("\n" + "=" * 80)
    print(" INDEXING DOCUMENTS")
    print("=" * 80)

    # Create pipeline
    pipeline, env_config = create_hybrid_pipeline(
        collection_name=collection_name
    )

    print(f"\nStarting indexing...")
    print(f"Files to process: {len(files_to_process)}")
    print()

    # Run pipeline
    start_time = time.time()

    result = pipeline.run(
        data={"file_type_router": {"sources": files_to_process}}
    )

    elapsed_time = time.time() - start_time

    # Extract results
    docs_written = result["document_writer"]["documents_written"]

    print("\n" + "=" * 80)
    print("INDEXING COMPLETE")
    print("=" * 80)
    print(f"Documents indexed: {docs_written}")
    print(f"Time taken: {elapsed_time:.2f} seconds")
    print(f"Collection: {collection_name}")
    print(f"Dense model: {env_config['voyage_model']} ({env_config['embedding_dimension']}d)")
    print(f"Sparse model: {env_config['sparse_model']}")
    print(f"Metadata: 15 categories + file_type")
    print("=" * 80)

    return {
        "collection_name": collection_name,
        "documents_indexed": docs_written,
        "time_seconds": elapsed_time,
        "files_processed": len(files_to_process)
    }


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Index documents with hybrid pipeline"
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Test mode: Index 10-file sample (5 code + 5 docs)"
    )

    parser.add_argument(
        "--full",
        action="store_true",
        help="Full mode: Index all deduplicated files"
    )

    args = parser.parse_args()

    # Determine mode
    if args.full:
        test_mode = False
    elif args.test:
        test_mode = True
    else:
        # Default to test mode
        test_mode = True
        print("No mode specified, defaulting to --test mode")
        print("   Use --full for complete indexing")
        print()

    try:
        # Load manifest and get files
        manifest_file = ARTIFACTS_DIR / "selected_files_manifest.json"
        files_to_process, metadata_map = get_data_files(manifest_file, test_mode=test_mode)

        # Index documents
        results = index_documents(
            files_to_process=files_to_process,
            collection_name="hybrid_index"
        )

        print(f"\nIndexing complete!")
        print(f"{results['documents_indexed']} chunks indexed in {results['time_seconds']:.2f}s")

    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()
