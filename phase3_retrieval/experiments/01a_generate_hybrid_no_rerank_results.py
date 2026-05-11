
"""
Generate RAG Results - Technique 1a (Hybrid Retrieval)
==============================================================

Technique 1a: Hybrid Retrieval (No Reranking)

Uses:
- Dense embeddings: Voyage-4-lite (2048d)
- Sparse embeddings: BM25
- RRF fusion to combine both
- NO reranking

Pipeline flow:
Query -> Dense(100) + Sparse(100) -> RRF(10) -> LLM

Collection: hybrid_index
Output: JSON results for evaluation

Usage:
    python 01a_generate_hybrid_no_rerank_results.py
    python 01a_generate_hybrid_no_rerank_results.py --top-k 10
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv

from haystack import Pipeline
from haystack.components.builders import ChatPromptBuilder
from haystack.dataclasses import ChatMessage

# Voyage embedder for dense queries (matches our index)
from haystack_integrations.components.embedders.voyage_embedders import VoyageTextEmbedder

# FastEmbed for sparse queries (BM25)
from haystack_integrations.components.embedders.fastembed import FastembedSparseTextEmbedder

# Gemini for generation
from haystack_integrations.components.generators.google_genai import GoogleGenAIChatGenerator

# Path resolution
SCRIPT_DIR = Path(__file__).resolve().parent
RETRIEVAL_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = RETRIEVAL_DIR.parent  # rag-workshop-classroom/

# Add paths for local imports
sys.path.insert(0, str(RETRIEVAL_DIR))

# Local imports
from retrievers.qdrant_hybrid_retriever import QdrantHybridRetriever

# Config
COLLECTION_NAME = "hybrid_index"
VOYAGE_MODEL = "voyage-4-lite"
VOYAGE_DIMENSION = 2048


def load_environment() -> Dict:
    """Load environment variables from project root."""
    env_path = PROJECT_ROOT / ".env"
    load_dotenv(env_path)

    required_vars = [
        "QDRANT_URL",
        "QDRANT_API_KEY",
        "GOOGLE_API_KEY",
        "VOYAGE_API_KEY",
    ]

    for var in required_vars:
        if not os.getenv(var):
            raise ValueError(f"Missing required environment variable: {var}")

    return {
        "qdrant_url": os.getenv("QDRANT_URL"),
        "qdrant_api_key": os.getenv("QDRANT_API_KEY"),
        "voyage_api_key": os.getenv("VOYAGE_API_KEY"),
        "voyage_model": VOYAGE_MODEL,
        "sparse_model": "Qdrant/bm25",
        "gemini_model": os.getenv("LLM_MODEL", "gemini-2.5-flash")
    }


def load_evaluation_questions() -> List[Dict]:
    """Load evaluation questions from artifacts."""
    questions_file = PROJECT_ROOT / "artifacts" / "human_eval_questions.json"

    if not questions_file.exists():
        raise FileNotFoundError(f"Questions file not found: {questions_file}")

    with open(questions_file, 'r') as f:
        data = json.load(f)

    if isinstance(data, dict) and "questions" in data:
        questions = data["questions"]
    else:
        raise ValueError(f"Unexpected format in {questions_file}")

    print(f"Loaded {len(questions)} questions")
    return questions


def create_hybrid_no_rerank_pipeline(top_k: int = 10):
    """
    Create RAG pipeline with hybrid retrieval WITHOUT reranking.

    Pipeline:
        Query -> Dense Embedder + Sparse Embedder -> Hybrid Retriever (RRF, 10 docs)
        -> Prompt Builder -> LLM
    """
    env_config = load_environment()

    print("=" * 70)
    print("TECHNIQUE 1a: HYBRID (NO RERANKING)")
    print("=" * 70)
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Dense Model: {env_config['voyage_model']} ({VOYAGE_DIMENSION}d)")
    print(f"Sparse Model: {env_config['sparse_model']}")
    print(f"Reranker: NONE")
    print(f"LLM: {env_config['gemini_model']}")
    print(f"Top-K: {top_k}")

    # Create pipeline
    pipeline = Pipeline()

    # 1. Dense Text Embedder (Voyage - matches our index)
    print("   Initializing Voyage dense embedder...")
    dense_embedder = VoyageTextEmbedder(
        model=env_config["voyage_model"],
        output_dimension=VOYAGE_DIMENSION
    )
    pipeline.add_component("dense_embedder", dense_embedder)

    # 2. Sparse Text Embedder (BM25)
    print("   Initializing sparse embedder...")
    sparse_embedder = FastembedSparseTextEmbedder(
        model=env_config["sparse_model"]
    )
    sparse_embedder.warm_up()
    pipeline.add_component("sparse_embedder", sparse_embedder)

    # 3. Hybrid Retriever (no reranking - directly returns top_k)
    print(f"   Initializing hybrid retriever...")
    retriever = QdrantHybridRetriever(
        url=env_config["qdrant_url"],
        api_key=env_config["qdrant_api_key"],
        collection_name=COLLECTION_NAME,
        top_k=top_k,
        dense_prefetch_limit=100,
        sparse_prefetch_limit=100
    )
    retriever.warm_up()
    pipeline.add_component("retriever", retriever)

    # 4. Chat Prompt Builder (directly from retriever - no ranker)
    template = [
        ChatMessage.from_system("You are an expert assistant for the Model Context Protocol (MCP). Use the provided context to answer questions about MCP implementation and concepts. Provide accurate, practical answers based on the context."),
        ChatMessage.from_user("""Context:
{% for document in documents %}
{{ document.content }}
---
{% endfor %}

Question: {{ question }}""")
    ]
    pipeline.add_component("prompt_builder", ChatPromptBuilder(template=template, required_variables=["documents", "question"]))

    # 5. LLM
    pipeline.add_component("llm", GoogleGenAIChatGenerator(model=env_config["gemini_model"]))

    # Connect components (NO RANKER)
    print("   Connecting pipeline...")
    pipeline.connect("dense_embedder.embedding", "retriever.query_embedding")
    pipeline.connect("sparse_embedder.sparse_embedding", "retriever.query_sparse_embedding")
    pipeline.connect("retriever.documents", "prompt_builder.documents")  # Direct to prompt
    pipeline.connect("prompt_builder.prompt", "llm.messages")

    print("Pipeline ready!")
    print(f"   Dense(100) + Sparse(100) -> RRF({top_k}) -> LLM (NO RERANKING)")

    return pipeline, env_config


def generate_hybrid_no_rerank_results(top_k: int = 10):
    """Generate RAG results using hybrid retrieval WITHOUT reranking."""

    print("\n" + "=" * 70)
    print(" TECHNIQUE 1a - HYBRID RETRIEVAL")
    print("=" * 70)

    # Load questions
    questions = load_evaluation_questions()

    # Create pipeline
    pipeline, env_config = create_hybrid_no_rerank_pipeline(top_k)

    # Setup output
    output_dir = RETRIEVAL_DIR / "rag_results"
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    print(f"\nGenerating RAG results for {len(questions)} questions...")
    start_time = time.time()

    results_list = []

    for i, q in enumerate(questions, 1):
        question_id = q.get("question_id", i - 1)
        question_text = q["user_input"] if "user_input" in q else q["question"]

        print(f"\n[{i}/{len(questions)}] Q{question_id}: {question_text[:60]}...")

        try:
            # Run pipeline (no ranker query needed)
            result = pipeline.run(
                data={
                    "dense_embedder": {"text": question_text},
                    "sparse_embedder": {"text": question_text},
                    "prompt_builder": {"question": question_text}
                },
                include_outputs_from={"retriever", "llm"}
            )

            # Extract answer and contexts
            generated_answer = result["llm"]["replies"][0].text if result["llm"]["replies"] else ""
            retrieved_docs = result["retriever"]["documents"]

            # Format contexts
            contexts = []
            for rank, doc in enumerate(retrieved_docs, 1):
                contexts.append({
                    "rank": rank,
                    "score": doc.score,
                    "content": doc.content,
                    "metadata": {
                        "file_path": doc.meta.get("file_path", "unknown"),
                        "category": doc.meta.get("category", "unknown"),
                        "file_type": doc.meta.get("file_type", "unknown"),
                    }
                })

            # Add to results
            results_list.append({
                "question_id": question_id,
                "user_input": question_text,
                "retrieved_contexts": contexts,
                "generated_answer": generated_answer,
                "reference_answer": q.get("reference", ""),
                "reference_contexts": q.get("reference_contexts", []),
                "num_contexts_retrieved": len(contexts),
            })

            print(f"   Retrieved {len(contexts)} contexts, answer: {len(generated_answer)} chars")

        except Exception as e:
            print(f"   Error: {str(e)[:100]}")
            raise

        # Brief pause to avoid rate limits
        time.sleep(0.5)

    total_time = time.time() - start_time

    # Save results
    output_file = output_dir / f"technique1a_hybrid_no_rerank_{timestamp}.json"

    final_data = {
        "technique": "Technique 1a: Hybrid (No Reranking)",
        "collection": COLLECTION_NAME,
        "dense_model": env_config["voyage_model"],
        "sparse_model": env_config["sparse_model"],
        "reranker_model": "NONE",
        "llm_model": env_config["gemini_model"],
        "top_k": top_k,
        "questions_processed": len(results_list),
        "total_time_seconds": total_time,
        "avg_time_per_question": total_time / len(results_list) if results_list else 0,
        "generated_at": datetime.now().isoformat(),
        "results": results_list
    }

    with open(output_file, 'w') as f:
        json.dump(final_data, f, indent=2)

    print("\n" + "=" * 70)
    print("COMPLETE")
    print("=" * 70)
    print(f"Questions processed: {len(results_list)}/{len(questions)}")
    print(f"Total time: {total_time:.2f}s")
    print(f"Avg time per question: {final_data['avg_time_per_question']:.2f}s")
    print(f"\nResults saved: {output_file}")

    return final_data


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate RAG results - Technique 1a (Hybrid, No Reranking)"
    )
    parser.add_argument("--top-k", type=int, default=10, help="Top-K documents to retrieve (default: 10)")

    args = parser.parse_args()

    try:
        generate_hybrid_no_rerank_results(top_k=args.top_k)
    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()
