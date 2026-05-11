# Chunking Strategies

Experiments comparing how different chunking strategies affect RAG retrieval quality over the MCP documentation corpus.

## Strategies

| Strategy | Description | Target Size |
|---|---|---|
| `naive_small` | Fixed word count | 200 words, 25 overlap |
| `naive_medium` | Fixed word count (baseline) | 400 words, 50 overlap |
| `naive_large` | Fixed word count | 800 words, 100 overlap |
| `sentence` | Sentence boundaries | 6 sentences, 2 overlap |
| `recursive` | Hierarchical (para→sent→word) | 2000 chars, 200 overlap |
| `ast_code` | AST parsing for code, recursive for markdown | 2048 chars (code), 3000 chars (text) |

## Structure

```
phase2_chunking_strategies/
├── deduplication/           # Run first — removes duplicate/versioned docs
│   ├── 01_deduplicate_documents.py
│   └── utils/
├── strategies/              # Chunking implementations
│   ├── naive_chunker.py
│   ├── logical_chunker.py   # SentenceChunker + RecursiveChunker
│   ├── ast_code_chunker.py
│   └── metadata_enricher.py
└── experiments/             # Run in order
    ├── 01_create_chunking_pipeline.py
    ├── 02_index_strategy.py
    ├── 03_create_rag_pipeline.py
    ├── 04_generate_rag_results.py
    ├── 05_chunk_quality_eval.py
    ├── 06_human_eval_viewer.py
    └── 07_chunk_eval_viewer.py
```

## Running

**Step 1: Deduplicate the corpus**
```bash
python phase2_chunking_strategies/deduplication/01_deduplicate_documents.py
```

**Step 2: Index a strategy**
```bash
# Test subset (~10 files)
python phase2_chunking_strategies/experiments/02_index_strategy.py naive_medium --test

# Full corpus
python phase2_chunking_strategies/experiments/02_index_strategy.py naive_medium --full

# With Voyage embeddings (requires VOYAGE_API_KEY)
python phase2_chunking_strategies/experiments/02_index_strategy.py ast_code --full --embedder voyage
```

**Step 3: Generate RAG results**
```bash
python phase2_chunking_strategies/experiments/04_generate_rag_results.py naive_medium
python phase2_chunking_strategies/experiments/04_generate_rag_results.py ast_code --embedder voyage
```

**Step 4: Evaluate with LLM-as-judge**
```bash
python phase2_chunking_strategies/experiments/05_chunk_quality_eval.py \
    --strategies naive_small naive_medium naive_large

# Compare across embedders
python phase2_chunking_strategies/experiments/05_chunk_quality_eval.py \
    --strategies naive_medium naive_medium_voyage ast_code_voyage
```

**Step 5: View results**
```bash
streamlit run phase2_chunking_strategies/experiments/06_human_eval_viewer.py
streamlit run phase2_chunking_strategies/experiments/07_chunk_eval_viewer.py
```

## Notes

- The BGE-large-en-v1.5 embedding model has a 512 token limit (~400 words). `naive_large` (800 words) will have ~50% of content silently truncated during embedding.
- `ast_code` uses tree-sitter AST parsing for `.py` files and markdown-aware recursive splitting for `.md`/`.txt` files.
- Requires `artifacts/selected_files_manifest.json` from deduplication before indexing.
