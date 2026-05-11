"""
Interactive RAG System
======================

Interactive query interface for the MCP knowledge base.

Usage:
    python 05_interactive_rag.py                              # full RAG mode
    python 05_interactive_rag.py --model gemini-2.5-flash-lite
    python 05_interactive_rag.py --retrieve-only              # inspect chunks, no LLM
    python 05_interactive_rag.py --retrieve-only --top-k 10
"""

import os
import time
from pathlib import Path
from dotenv import load_dotenv

from haystack import Pipeline
from haystack.components.builders import ChatPromptBuilder
from haystack.dataclasses import ChatMessage

from haystack_integrations.components.embedders.fastembed import FastembedTextEmbedder
from haystack_integrations.components.retrievers.qdrant import QdrantEmbeddingRetriever
from haystack_integrations.components.generators.google_genai import GoogleGenAIChatGenerator
from haystack_integrations.document_stores.qdrant import QdrantDocumentStore
from haystack.utils import Secret

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

AVAILABLE_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemma-3-27b"
]


def create_retrieval_pipeline(collection_name: str = None, top_k: int = 5):
    """Build a retrieval-only pipeline (Embedder → Retriever) for chunk inspection."""
    load_dotenv(PROJECT_ROOT / ".env")

    collection_name = collection_name or os.getenv("QDRANT_COLLECTION_PHASE1", "mcp_phase1_baseline")
    fastembed_model = os.getenv("FASTEMBED_MODEL", "BAAI/bge-large-en-v1.5")

    print(f"Embedding model: {fastembed_model}")
    print(f"Collection: {collection_name}, top_k: {top_k}")

    document_store = QdrantDocumentStore(
        url=os.getenv("QDRANT_URL"),
        index=collection_name,
        api_key=Secret.from_env_var("QDRANT_API_KEY"),
        embedding_dim=int(os.getenv("EMBEDDING_DIMENSION", "1024")),
        recreate_index=False,
        return_embedding=True,
        wait_result_from_api=True
    )
    doc_count = document_store.count_documents()
    print(f"Connected to Qdrant ({doc_count} documents indexed)")

    pipeline = Pipeline()

    text_embedder = FastembedTextEmbedder(model=fastembed_model, parallel=0, progress_bar=False)
    text_embedder.warm_up()
    pipeline.add_component("text_embedder", text_embedder)

    pipeline.add_component("retriever", QdrantEmbeddingRetriever(
        document_store=document_store,
        top_k=top_k
    ))

    pipeline.connect("text_embedder.embedding", "retriever.query_embedding")

    print("Retrieval pipeline ready.\n")
    return pipeline


def create_rag_pipeline(collection_name: str = None, llm_model: str = None):
    """Build the complete RAG pipeline: Embedder → Retriever → Prompt Builder → LLM."""
    load_dotenv(PROJECT_ROOT / ".env")

    collection_name = collection_name or os.getenv("QDRANT_COLLECTION_PHASE1", "mcp_phase1_baseline")
    fastembed_model = os.getenv("FASTEMBED_MODEL", "BAAI/bge-large-en-v1.5")
    llm_model = llm_model or os.getenv("LLM_MODEL", "gemini-2.5-flash")

    print(f"Embedding model: {fastembed_model}")
    print(f"LLM: {llm_model}")
    print(f"Collection: {collection_name}")

    document_store = QdrantDocumentStore(
        url=os.getenv("QDRANT_URL"),
        index=collection_name,
        api_key=Secret.from_env_var("QDRANT_API_KEY"),
        embedding_dim=int(os.getenv("EMBEDDING_DIMENSION", "1024")),
        recreate_index=False,
        return_embedding=True,
        wait_result_from_api=True
    )
    doc_count = document_store.count_documents()
    print(f"Connected to Qdrant ({doc_count} documents indexed)")

    pipeline = Pipeline()

    text_embedder = FastembedTextEmbedder(model=fastembed_model, parallel=0, progress_bar=False)
    text_embedder.warm_up()
    pipeline.add_component("text_embedder", text_embedder)

    pipeline.add_component("retriever", QdrantEmbeddingRetriever(
        document_store=document_store,
        top_k=5
    ))

    template = [
        ChatMessage.from_system(
            "You are an expert assistant for the Model Context Protocol (MCP). "
            "Use the provided context to answer questions about MCP implementation and concepts. "
            "Provide accurate, practical answers based on the context."
        ),
        ChatMessage.from_user("""Context:
{% for document in documents %}
{{ document.content }}
---
{% endfor %}

Question: {{ question }}""")
    ]
    pipeline.add_component("prompt_builder", ChatPromptBuilder(
        template=template,
        required_variables=["documents", "question"]
    ))

    pipeline.add_component("llm", GoogleGenAIChatGenerator(model=llm_model))

    pipeline.connect("text_embedder.embedding", "retriever.query_embedding")
    pipeline.connect("retriever.documents", "prompt_builder.documents")
    pipeline.connect("prompt_builder.prompt", "llm.messages")

    print("RAG pipeline ready.\n")
    return pipeline, llm_model


def is_retryable_error(error_msg: str) -> bool:
    """Check if error is a retryable 5xx server error."""
    retryable_patterns = ["503", "502", "500", "overloaded", "unavailable", "internal"]
    return any(p in error_msg.lower() for p in retryable_patterns)


def generate_with_llm(llm, prompt_messages: list, model_name: str) -> tuple:
    """Run LLM generation. Returns (success, result_text, error_msg)."""
    print(f"[4/4] Generating response ({model_name})...")
    generate_start = time.time()

    try:
        llm_result = llm.run(messages=prompt_messages)
        generate_time = time.time() - generate_start

        replies = llm_result.get("replies", [])
        if replies and replies[0].text:
            print(f"      Done ({generate_time:.2f}s)")
            return (True, replies[0].text, None)

        print("      No response generated")
        return (False, None, "Empty response")

    except Exception as e:
        error_msg = str(e)
        print(f"      Failed: {error_msg[:100]}")
        return (False, None, error_msg)


def ask_question(pipeline: Pipeline, question: str, current_model: str) -> tuple:
    """
    Run a question through the RAG pipeline.

    Returns (success: bool, switched_model: str or None).
    """
    print("\n[1/4] Embedding query...")
    start_time = time.time()

    embed_result = pipeline.get_component("text_embedder").run(text=question)
    embed_time = time.time() - start_time
    print(f"      Done ({embed_time:.2f}s)")

    print("[2/4] Retrieving relevant documents...")
    retrieve_start = time.time()
    retrieve_result = pipeline.get_component("retriever").run(
        query_embedding=embed_result["embedding"]
    )
    retrieve_time = time.time() - retrieve_start
    documents = retrieve_result.get("documents", [])
    print(f"      Found {len(documents)} chunks ({retrieve_time:.2f}s)")

    if documents:
        print("\n      Retrieved chunks:")
        for i, doc in enumerate(documents, 1):
            source = doc.meta.get('file_path', 'Unknown')
            source_name = Path(source).name if source != 'Unknown' else 'Unknown'
            content_preview = doc.content[:80].replace('\n', ' ') + "..."
            print(f"      [{i}] {source_name}")
            print(f"          \"{content_preview}\"")

    print("\n[3/4] Building prompt...")
    prompt_result = pipeline.get_component("prompt_builder").run(
        documents=documents,
        question=question
    )
    print("      Done")

    prompt_messages = prompt_result["prompt"]
    active_model = current_model
    switched_model = None

    while True:
        if switched_model:
            llm = GoogleGenAIChatGenerator(model=switched_model)
            active_model = switched_model
        else:
            llm = pipeline.get_component("llm")

        success, answer_text, error_msg = generate_with_llm(llm, prompt_messages, active_model)

        if success and answer_text:
            total_time = time.time() - start_time

            print("\n" + "=" * 60)
            print("ANSWER:")
            print("=" * 60)
            print(answer_text)

            if documents:
                print("\nSources:")
                seen_sources = set()
                for doc in documents[:3]:
                    source = doc.meta.get('file_path', 'Unknown')
                    source_name = Path(source).name if source != 'Unknown' else 'Unknown'
                    if source_name not in seen_sources:
                        seen_sources.add(source_name)
                        print(f"  - {source_name}")

            print(f"\n[Total time: {total_time:.2f}s]")
            return (True, switched_model)

        if error_msg and is_retryable_error(error_msg):
            print(f"\n      Server error (retryable).")
            print("      Options:")
            print("        (r) Retry with same model")
            print("        (s) Switch to different model")
            print("        (n) Skip / new question")

            choice = input("      Choice [r/s/n]: ").strip().lower()

            if choice == 'r':
                print()
                continue

            elif choice == 's':
                new_model = select_model(active_model)
                if new_model != active_model:
                    switched_model = new_model
                print()
                continue

            else:
                print("      Skipping.")
                return (False, switched_model)

        else:
            print(f"\n      Non-retryable error. Please check your configuration.")
            return (False, switched_model)


def print_chunk_details(doc, index: int) -> None:
    """Print full metadata and content for a retrieved chunk."""
    meta = doc.meta

    print(f"\n{'='*70}")
    print(f"CHUNK {index}")
    print(f"{'='*70}")

    if doc.score is not None:
        print(f"Score: {doc.score:.4f}")

    print(f"\nSource: {meta.get('file_path', 'Unknown')}")
    print(f"Split ID: {meta.get('split_id', 'N/A')}")
    print(f"Character Offset: {meta.get('split_idx_start', 'N/A')}")

    if 'page_number' in meta:
        print(f"Page: {meta['page_number']}")
    if 'source_id' in meta:
        print(f"Source ID: {meta['source_id'][:20]}...")

    print(f"\nContent ({len(doc.content)} chars):")
    print("-" * 70)
    print(doc.content)
    print("-" * 70)


def retrieve_and_inspect(pipeline: Pipeline, question: str) -> None:
    """Run retrieval and display full chunk details without LLM generation."""
    print(f"\nQuery: \"{question}\"")
    print("=" * 70)

    start_time = time.time()
    result = pipeline.run({"text_embedder": {"text": question}})
    elapsed = time.time() - start_time

    documents = result.get("retriever", {}).get("documents", [])
    print(f"\nRetrieved {len(documents)} chunks in {elapsed:.2f}s")

    if not documents:
        print("No chunks found for this query.")
        return

    for i, doc in enumerate(documents, 1):
        print_chunk_details(doc, i)

    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"Query: {question}")
    print(f"Chunks retrieved: {len(documents)}")
    print(f"Time: {elapsed:.2f}s")
    print("\nSources:")
    seen = set()
    for doc in documents:
        source = Path(doc.meta.get('file_path', 'Unknown')).name
        if source not in seen:
            seen.add(source)
            print(f"  - {source}")


def retrieve_only_loop(pipeline: Pipeline) -> None:
    """Interactive loop for retrieve-only mode."""
    print("=" * 60)
    print("  MCP RAG System - Retrieve Only Mode")
    print("=" * 60)
    print("\nShows retrieved chunks without LLM generation.")
    print("Commands: 'quit' or 'exit' to stop\n")

    while True:
        try:
            question = input("Query: ").strip()

            if not question:
                continue

            if question.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break

            retrieve_and_inspect(pipeline, question)
            print()

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}\nPlease try again.\n")


def print_welcome(current_model: str):
    """Display welcome message."""
    print("=" * 60)
    print("  MCP RAG System - Interactive Mode")
    print("=" * 60)
    print(f"\nLLM: {current_model}")
    print("\nCommands:")
    print("  'quit' or 'exit' — stop")
    print("  'model'          — switch LLM")
    print()


def select_model(current_model: str) -> str:
    """Prompt the user to select a different model."""
    print("\nAvailable models:")
    for i, model in enumerate(AVAILABLE_MODELS, 1):
        marker = " (current)" if model == current_model else ""
        print(f"  {i}. {model}{marker}")

    while True:
        try:
            choice = input("\nSelect model (1-3) or press Enter to cancel: ").strip()
            if not choice:
                return current_model
            idx = int(choice) - 1
            if 0 <= idx < len(AVAILABLE_MODELS):
                return AVAILABLE_MODELS[idx]
            print("Invalid choice.")
        except ValueError:
            print("Invalid input.")


def rebuild_pipeline_with_model(collection_name: str, new_model: str):
    """Rebuild the RAG pipeline with a different LLM model."""
    print(f"\nSwitching to {new_model}...")
    return create_rag_pipeline(collection_name=collection_name, llm_model=new_model)


def interactive_loop(pipeline: Pipeline, current_model: str, collection_name: str) -> None:
    """Run the interactive question-answer loop."""
    print_welcome(current_model)

    while True:
        try:
            question = input("Your question: ").strip()

            if not question:
                continue

            if question.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break

            if question.lower() == 'model':
                new_model = select_model(current_model)
                if new_model != current_model:
                    pipeline, current_model = rebuild_pipeline_with_model(collection_name, new_model)
                    print(f"Now using: {current_model}\n")
                else:
                    print("Model unchanged.\n")
                continue

            success, switched_model = ask_question(pipeline, question, current_model)

            if switched_model and switched_model != current_model:
                print(f"\nRebuilding pipeline with {switched_model} for future questions...")
                pipeline, current_model = rebuild_pipeline_with_model(collection_name, switched_model)

            print()

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}\nPlease try again.\n")


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Interactive RAG System for MCP",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"Available models: {', '.join(AVAILABLE_MODELS)}"
    )
    parser.add_argument("--collection", help="Qdrant collection name (default: from .env)")
    parser.add_argument("--model", choices=AVAILABLE_MODELS, help="LLM model to use")
    parser.add_argument("--retrieve-only", action="store_true",
                        help="Retrieve-only mode: inspect chunks without LLM generation")
    parser.add_argument("--top-k", type=int, default=5, help="Number of chunks to retrieve (default: 5)")
    args = parser.parse_args()

    try:
        load_dotenv(PROJECT_ROOT / ".env")
        collection_name = args.collection or os.getenv("QDRANT_COLLECTION_PHASE1", "mcp_phase1_baseline")

        if args.retrieve_only:
            pipeline = create_retrieval_pipeline(collection_name=collection_name, top_k=args.top_k)
            retrieve_only_loop(pipeline)
        else:
            pipeline, current_model = create_rag_pipeline(
                collection_name=args.collection,
                llm_model=args.model
            )
            interactive_loop(pipeline, current_model, collection_name)

    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()
