"""
Run FastEmbed Indexing
======================

Process MCP documentation using the FastEmbed indexing pipeline.
Defaults to a small test subset; use --full to index all files.

Usage:
    python 03_run_indexing.py              # test subset (~13 files)
    python 03_run_indexing.py --full       # all files (~250 files)
    python 03_run_indexing.py --single-dir mcp_python_sdk_filtered
"""

import os
import time
from pathlib import Path
from typing import List
from dotenv import load_dotenv

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

import sys
import importlib.util

module_path = os.path.join(os.path.dirname(__file__), "02_create_pipeline.py")
spec = importlib.util.spec_from_file_location("create_pipeline", module_path)
create_pipeline_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(create_pipeline_module)
create_fastembed_indexing_pipeline = create_pipeline_module.create_fastembed_indexing_pipeline


def get_file_subset(data_dir: str, test_mode: bool = True, single_dir: str = None) -> List[str]:
    """
    Collect files from the two data directories:
    - mcp_docs_crawled
    - mcp_python_sdk_filtered

    Args:
        data_dir: Path to the data root directory.
        test_mode: If True, return a small balanced subset for testing.
        single_dir: If set, only process files from this subdirectory.

    Returns:
        List of file paths to process.
    """
    data_path = Path(data_dir)

    if single_dir:
        target_path = data_path / single_dir
        if not target_path.exists():
            print(f"Directory {target_path} does not exist.")
            return []

        all_files = list(target_path.glob("*.md")) + list(target_path.glob("*.txt"))
        print(f"Directory: {single_dir} — {len(all_files)} files found")

        if test_mode and len(all_files) > 10:
            print(f"Test mode: using first 10 files from {single_dir}")
            return [str(f) for f in all_files[:10]]

        return [str(f) for f in all_files]

    crawled_files = list((data_path / "mcp_docs_crawled").glob("*.md")) if (data_path / "mcp_docs_crawled").exists() else []

    sdk_path = data_path / "mcp_python_sdk_filtered"
    sdk_md_files = list(sdk_path.glob("*.md")) if sdk_path.exists() else []
    sdk_py_files = list(sdk_path.glob("*.py")) if sdk_path.exists() else []
    sdk_txt_files = list(sdk_path.glob("*.txt")) if sdk_path.exists() else []

    if test_mode:
        print("Test mode: processing subset of files")
        subset_files = (
            crawled_files[:5] +
            sdk_md_files[:3] +
            (sdk_py_files + sdk_txt_files)[:3]
        )
        print(f"Selected {len(subset_files)} files for testing")
        return [str(f) for f in subset_files]

    all_files = crawled_files + sdk_md_files + sdk_py_files + sdk_txt_files
    print(f"Full mode: {len(all_files)} total files")
    print(f"  crawled: {len(crawled_files)}, sdk: {len(sdk_md_files + sdk_py_files + sdk_txt_files)}")
    return [str(f) for f in all_files]


def run_fastembed_indexing(collection_name: str = None, test_mode: bool = True, single_dir: str = None):
    """
    Run the FastEmbed indexing pipeline.

    Args:
        collection_name: Custom collection name; uses env default if None.
        test_mode: Process a small test subset if True.
        single_dir: If set, restrict indexing to this subdirectory.
    """
    load_dotenv(PROJECT_ROOT / ".env")

    data_dir = str(PROJECT_ROOT / "data")
    print(f"Data directory: {data_dir}")

    files_to_process = get_file_subset(data_dir, test_mode, single_dir)

    if not files_to_process:
        print("No files found to process.")
        return

    try:
        pipeline, env_config = create_fastembed_indexing_pipeline(collection_name)

        print(f"\nModel: {env_config['fastembed_model']}")
        print(f"Collection: {collection_name or env_config['collection_name']}")
        print(f"Files to process: {len(files_to_process)}")

        start_time = time.time()

        result = pipeline.run(
            data={"file_type_router": {"sources": files_to_process}}
        )

        elapsed = time.time() - start_time

        print(f"\nIndexing complete in {elapsed:.2f}s ({elapsed / len(files_to_process):.2f}s per file)")

        documents_written = result.get("document_writer", {}).get("documents_written", 0)
        if documents_written:
            print(f"Documents written: {documents_written}")

        return result

    except Exception as e:
        print(f"Indexing failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Run FastEmbed indexing for MCP RAG")
    parser.add_argument("--collection", help="Custom collection name")
    parser.add_argument("--full", action="store_true", help="Process all files (~250 files)")
    parser.add_argument("--test", action="store_true", help="Process test subset only (~13 files) [default]")
    parser.add_argument("--single-dir", help="Process only one subdirectory (e.g. 'mcp_python_sdk_filtered')")

    args = parser.parse_args()

    test_mode = not args.full

    print("FastEmbed Indexing for MCP RAG")
    print("=" * 50)
    mode_str = "TEST (subset)" if test_mode else "FULL (all files)"
    if args.single_dir:
        mode_str = f"SINGLE DIR: {args.single_dir}"
    print(f"Mode: {mode_str}")

    if args.collection:
        print(f"Collection: {args.collection}")

    try:
        run_fastembed_indexing(
            collection_name=args.collection,
            test_mode=test_mode,
            single_dir=args.single_dir
        )
    except Exception as e:
        print(f"Indexing failed: {str(e)}")
        exit(1)


if __name__ == "__main__":
    main()
