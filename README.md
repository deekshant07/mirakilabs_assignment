# RAG Pipeline: Build, Break, Fix

A 3-phase retrieval-augmented generation system built over the [Model Context Protocol](https://modelcontextprotocol.io) documentation corpus. Starts from a naive dense-retrieval baseline, systematically finds failure modes, then fixes them with hybrid retrieval and reranking. Every improvement is measured with a custom LLM-as-judge.

| Phase | What changed | Key result |
|---|---|---|
| **Phase 1** | Naive RAG — BGE embeddings, fixed 512-token chunks | Found 2 failure modes |
| **Phase 2** | 6 chunking strategies × 4 experiments + LLM-as-judge | AST chunking wins for mixed code+docs corpus |
| **Phase 3** | Hybrid dense+sparse retrieval + Voyage reranking | 1b wins 28/43 pairwise matchups (65%) |

---

## Setup

**Prerequisites:** Python 3.11+, [uv](https://github.com/astral-sh/uv)

```bash
git clone <repo-url>
cd miraki-labs-rag-assignment
uv venv && uv sync
source .venv/bin/activate   # Windows: .venv\Scripts\activate
cp .env.example .env
```

Fill in `.env`:

| Variable | What it's for | Where to get it |
|---|---|---|
| `QDRANT_URL` | Vector store URL | [cloud.qdrant.io](https://cloud.qdrant.io) → Create cluster → copy URL |
| `QDRANT_API_KEY` | Vector store auth | Same cluster page → API Keys |
| `GOOGLE_API_KEY` | Gemini 2.5 Flash (LLM + eval judge) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| `VOYAGE_API_KEY` | Voyage-4-lite embeddings + reranker (Phase 2+) | [dash.voyageai.com](https://dash.voyageai.com) |

> **Qdrant URL format:** must include port — `https://xxx.cloud.qdrant.io:6333` ✓  not `https://xxx.cloud.qdrant.io` ✗

---

## Project structure

```
├── data/
│   ├── mcp_docs_crawled/            # official MCP docs scraped from modelcontextprotocol.io
│   └── mcp_python_sdk_filtered/     # MCP Python SDK source + examples
│
├── artifacts/
│   ├── human_eval_questions.json    # 15 evaluation questions across 5 categories
│   └── selected_files_manifest.json # deduplication manifest (created by Phase 2 dedup)
│
├── phase1_naive_rag/rag_pipeline/
│   ├── 01_setup_qdrant.py           # create Qdrant collection
│   ├── 02_create_pipeline.py        # build indexing pipeline
│   ├── 03_run_indexing.py           # index documents
│   ├── 04_test_rag_system.py        # single-query test
│   └── 05_interactive_rag.py        # interactive query interface
│
├── phase2_chunking_strategies/
│   ├── deduplication/01_deduplicate_documents.py   # MinHash dedup → selected_files_manifest.json
│   ├── strategies/                                  # chunker implementations
│   └── experiments/
│       ├── 02_index_strategy.py            # index one strategy into Qdrant
│       ├── 04_generate_rag_results.py      # run 15 questions, save results JSON
│       ├── 05_chunk_quality_eval.py        # 2-stage LLM-as-judge eval
│       ├── 07_chunk_eval_viewer.py         # Streamlit viewer for eval results
│       └── 08_corpus_structure_analysis.py # word count distribution analysis
│
└── phase3_retrieval/
    ├── indexing/02_index_documents.py                        # index into hybrid_index
    ├── retrievers/
    │   ├── qdrant_hybrid_retriever.py                        # dense + sparse + RRF fusion
    │   └── voyage_reranker.py                                # Voyage rerank-2.5
    └── experiments/
        ├── 01a_generate_hybrid_no_rerank_results.py          # Technique 1a: hybrid, no rerank
        ├── 01b_generate_hybrid_results.py                    # Technique 1b: hybrid + Voyage rerank
        ├── 04_evaluate_retrieval.py                          # pairwise LLM-as-judge eval
        └── 05_pairwise_eval_viewer.py                        # Streamlit viewer
```

---

## Running the pipeline

### Phase 1 — Naive Baseline

```bash
# Quick sanity check (~13 files)
python phase1_naive_rag/rag_pipeline/03_run_indexing.py --test

# Full index (~230 files, 5-10 min)
python phase1_naive_rag/rag_pipeline/03_run_indexing.py --full

# Interactive query interface
python phase1_naive_rag/rag_pipeline/05_interactive_rag.py

# Retrieve chunks only (no answer generation)
python phase1_naive_rag/rag_pipeline/05_interactive_rag.py --retrieve-only
```

### Phase 2 — Chunking Experiments

**Step 1: Deduplicate** (run once — creates `artifacts/selected_files_manifest.json`)
```bash
python phase2_chunking_strategies/deduplication/01_deduplicate_documents.py
```

**Step 2: Index each strategy** — available: `naive_small`, `naive_medium`, `naive_large`, `sentence`, `recursive`, `ast_code`
```bash
python phase2_chunking_strategies/experiments/02_index_strategy.py --strategy naive_large --full
python phase2_chunking_strategies/experiments/02_index_strategy.py --strategy sentence --full
python phase2_chunking_strategies/experiments/02_index_strategy.py --strategy recursive --full
python phase2_chunking_strategies/experiments/02_index_strategy.py --strategy ast_code --full
```

**Step 3: Generate RAG results** for each strategy
```bash
python phase2_chunking_strategies/experiments/04_generate_rag_results.py --strategy naive_large_voyage
python phase2_chunking_strategies/experiments/04_generate_rag_results.py --strategy sentence_voyage
python phase2_chunking_strategies/experiments/04_generate_rag_results.py --strategy recursive_voyage
python phase2_chunking_strategies/experiments/04_generate_rag_results.py --strategy ast_code_voyage
```

Results → `phase2_chunking_strategies/rag_results/rag_results_{strategy}_{timestamp}.json`

**Step 4: Run LLM-as-judge eval** — compare 2–4 strategies per run
```bash
python phase2_chunking_strategies/experiments/05_chunk_quality_eval.py \
    --strategies naive_large_voyage sentence_voyage recursive_voyage

python phase2_chunking_strategies/experiments/05_chunk_quality_eval.py \
    --strategies naive_large_voyage ast_code_voyage
```

Results → `phase2_chunking_strategies/evaluations/hybrid_chunk_eval_{timestamp}.json`

**View in Streamlit:**
```bash
streamlit run phase2_chunking_strategies/experiments/07_chunk_eval_viewer.py
```

### Phase 3 — Hybrid Retrieval

Requires the dedup manifest from Phase 2.

**Step 1: Index with hybrid pipeline** (dense Voyage-4-lite 2048d + sparse BM25)
```bash
python phase3_retrieval/indexing/02_index_documents.py --full
```

**Step 2: Generate results for both techniques**
```bash
python phase3_retrieval/experiments/01a_generate_hybrid_no_rerank_results.py
python phase3_retrieval/experiments/01b_generate_hybrid_results.py
```

**Step 3: Run pairwise eval**
```bash
# 3-way: AST baseline vs both hybrid techniques
python phase3_retrieval/experiments/04_evaluate_retrieval.py \
    phase3_retrieval/rag_results/rag_results_ast_code_voyage_*.json \
    phase3_retrieval/rag_results/technique1a_hybrid_no_rerank_*.json \
    phase3_retrieval/rag_results/technique1b_hybrid_voyage_*.json
```

Results → `phase3_retrieval/evaluations/`

**View in Streamlit:**
```bash
streamlit run phase3_retrieval/experiments/05_pairwise_eval_viewer.py
```

---

## Troubleshooting

**Qdrant DNS error on macOS** (`nodename nor servname provided`) — run before any script:
```bash
export GRPC_DNS_RESOLVER=native
```

**"Manifest not found"** — run deduplication first (Phase 2, Step 1).

**"Collection not found: hybrid_index"** — run Phase 3 indexing first.

**"Questions file not found"** — `artifacts/human_eval_questions.json` should already be in the repo.

**Rate limit errors** — scripts have built-in retry with exponential backoff. Wait a few minutes and re-run; completed results won't be re-computed.
