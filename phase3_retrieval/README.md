# Hybrid Retrieval

This week explores retrieval techniques beyond basic vector search: hybrid retrieval (dense + sparse) and reranking. You will run two techniques, evaluate them head-to-head, and pick a winner with evidence.

---

## Module 8: Retrieval Foundations

### Lesson 3.1: Week 3 Intro + Vector DB Internals

| Lesson | Title | Type |
|--------|-------|------|
| 3.1a | Week 3 Intro + Vector DB Intro | Watch |
| 3.1b | Vector DB Internals | Read |

### Lesson 3.2: Dense, Sparse, Hybrid Retrieval

| Lesson | Title | Type |
|--------|-------|------|
| 3.2a | Dense, Sparse, Hybrid + RRF | Watch |
| 3.2b | Hybrid Retrieval Reference | Read |

### Lesson 3.3: Reranking

| Lesson | Title | Type |
|--------|-------|------|
| 3.3a | Reranking | Watch |
| 3.3b | Reranking Reference | Read |

### Lesson 3.4: Baseline Experiments

| Lesson | Title | Type |
|--------|-------|------|
| 3.4a | Hybrid Retrieval Code Walkthrough | Watch |
| 3.4b | Hybrid How-to Guide | Read |
| 3.4c | Pairwise Evaluation Concepts | Watch |
| 3.4d | Pairwise Evaluation Code Walkthrough | Watch |
| 3.4e | Evaluation Guide | Read |

#### Lesson 3.4a — Indexing and Baseline Experiment Commands

```bash
# Index documents (test mode — 10 files, quick verification)
python phase3_retrieval/indexing/02_index_documents.py --test

# Index documents (full mode — all deduplicated files)
python phase3_retrieval/indexing/02_index_documents.py --full

# Technique 1a: Hybrid retrieval (no reranking)
python phase3_retrieval/experiments/01a_generate_hybrid_no_rerank_results.py

# Technique 1b: Hybrid retrieval + Voyage reranking
python phase3_retrieval/experiments/01b_generate_hybrid_results.py
```

#### Lesson 3.4d — Evaluation Commands

```bash
# Run pairwise evaluation (Technique 1a vs 1b)
python phase3_retrieval/experiments/04_evaluate_retrieval.py \
    phase3_retrieval/rag_results/technique1a_hybrid_no_rerank_*.json \
    phase3_retrieval/rag_results/technique1b_hybrid_voyage_*.json

# View results interactively
streamlit run phase3_retrieval/experiments/05_pairwise_eval_viewer.py
```

---

## Module 10: Analysis & Capstone

### Lesson 3.7: Analysis & Framework

| Lesson | Title | Type |
|--------|-------|------|
| 3.7a | CAL Tradeoff Analysis | Read |
| 3.7b | Retrieval Strategy Framework | Read |

### Lesson 3.8: Capstone

| Lesson | Title | Type |
|--------|-------|------|
| 3.8 | Capstone: Retrieval Optimization | Read |

#### Capstone Submission Tools

Your submission guidelines and pre-submission validation script are in the `capstone/` folder at the repo root:

- **Guidelines:** [`capstone/week3_submission_guidelines.md`](../capstone/week3_submission_guidelines.md) — full step-by-step walkthrough of what to submit
- **Prequalify script:** [`capstone/week3_prequalify.py`](../capstone/week3_prequalify.py) — run this before submitting to catch structural issues, bloat, and secrets

Copy the prequalify script into your capstone project's `week-3/` directory and run:

```bash
uv run python week-3/prequalify.py
```

### Lesson 3.9: Bonus

| Lesson | Title | Type |
|--------|-------|------|
| 3.9 | Bonus: Reranker Selection | Read |

---

## Reference

### Retrieval Techniques

| Technique | Description | Pipeline |
|-----------|-------------|----------|
| **1a: Hybrid** | Dense + Sparse with RRF fusion | Query → Dense(100) + Sparse(100) → RRF(10) → LLM |
| **1b: Hybrid + Rerank** | Adds Voyage reranking | Query → Dense(100) + Sparse(100) → RRF(50) → Rerank(10) → LLM |

### Qdrant Collections

| Collection | Contents | Created By |
|------------|----------|------------|
| `hybrid_index` | AST-chunked documents with dense + sparse vectors (~689 chunks) | `indexing/02_index_documents.py` |

### Models Used

| Component | Model |
|-----------|-------|
| Dense Embeddings | Voyage-4-lite (2048d) |
| Sparse Embeddings | Qdrant/BM25 |
| Reranker | Voyage rerank-2.5 |
| LLM | Gemini 2.5 Flash |

### Directory Structure

```
phase3_retrieval/
├── indexing/                   # Document indexing pipeline
│   ├── 01_create_hybrid_pipeline.py
│   ├── 02_index_documents.py
│   └── chunkers/
│       └── ast_code_chunker.py
│
├── retrievers/                 # Custom Haystack components
│   ├── qdrant_hybrid_retriever.py
│   └── voyage_reranker.py
│
├── experiments/                # RAG experiments
│   ├── 01a_generate_hybrid_no_rerank_results.py
│   ├── 01b_generate_hybrid_results.py
│   ├── 04_evaluate_retrieval.py
│   └── 05_pairwise_eval_viewer.py
│
├── rag_results/                # Generated results (JSON)
└── evaluations/                # Evaluation outputs (JSON)
```

### Troubleshooting

**"Manifest not found"** — Run Week 2 deduplication first:
```bash
python phase2_chunking_strategies/deduplication/01_deduplicate_documents.py
```

**"Collection not found" for hybrid_index** — Run indexing first (Lesson 3.4a commands above).

**Qdrant DNS issues** — See [root README troubleshooting](../README.md#troubleshooting).

**"Questions file not found"** — Ensure `artifacts/human_eval_questions.json` exists.
