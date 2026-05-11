# Naive RAG

Dense retrieval baseline over the MCP documentation corpus. Word-based chunking (400 words, 50 overlap), FastEmbed `BAAI/bge-large-en-v1.5` embeddings, Qdrant vector store, Gemini for generation.

## Structure

```
phase1_naive_rag/rag_pipeline/
├── 01_setup_qdrant.py      # Create Qdrant collection
├── 02_create_pipeline.py   # Build indexing pipeline
├── 03_run_indexing.py      # Index documents
└── 05_interactive_rag.py   # Interactive query interface
```

## Running

```bash
cd phase1_naive_rag/rag_pipeline

# 1. Create Qdrant collection
python 01_setup_qdrant.py

# 2. Index a test subset (~13 files)
python 03_run_indexing.py --test

# 3. Index full corpus (~230 files, ~5-10 min)
python 03_run_indexing.py --full

# 4. Interactive RAG
python 05_interactive_rag.py

# Inspect retrieved chunks without LLM generation
python 05_interactive_rag.py --retrieve-only
```

## Configuration

Collection name and embedding model are set via `.env` at the project root:

```
QDRANT_URL=https://xxx.cloud.qdrant.io:6333
QDRANT_API_KEY=...
QDRANT_COLLECTION_PHASE1=naive-rag
FASTEMBED_MODEL=BAAI/bge-large-en-v1.5
EMBEDDING_DIMENSION=1024
GOOGLE_API_KEY=...
```
