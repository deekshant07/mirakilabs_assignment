# Phase 1: Baseline RAG Pipeline

## 🚀 Quick Start

### Prerequisites
- Qdrant Cloud account configured in `.env`
- High-quality MCP dataset in three directories:
  - `data/curated_mcp_knowledge/` - Hand-curated MCP documentation (18 files)
  - `data/mcp_docs_crawled/` - Official MCP site documentation (100+ files) 
  - `data/mcp_python_sdk_filtered/` - Python SDK examples and source (120+ files)

### Execution Steps

1. **Setup Qdrant Collection**
   ```bash
   python 01_setup_qdrant.py
   ```
   This creates a new Qdrant collection `mcp_phase1_baseline` with 1024-dimensional vectors.

2. **Create Indexing Pipeline** 
   ```bash
   python 02_create_pipeline.py
   ```
   This configures the FastEmbed pipeline (no execution, just setup validation).

3. **Run Indexing (Test Mode)**
   ```bash
   python 03_run_indexing.py --test
   ```
   Processes a balanced subset of ~13 files from all three data directories for testing.

4. **Run Full Indexing**
   ```bash
   python 03_run_indexing.py
   ```
   Processes all ~250 files across the three data directories (takes 5-10 minutes).

5. **Test RAG System**
   ```bash
   python 04_test_rag_system.py
   ```
   Tests retrieval and generation with MCP-specific questions.

## 🎯 What This Phase Achieves

### **Baseline RAG System Components**
- **Document Processing**: Handles .md and .py files from multiple directories
- **FastEmbed Integration**: BAAI/bge-large-en-v1.5 (1024 dimensions, local processing)
- **Qdrant Storage**: Cloud vector database with proper indexing
- **Google Gemini LLM**: gemini-2.5-flash for response generation
- **MCP Knowledge**: Comprehensive coverage of MCP concepts, implementation, and examples

### **Data Sources Processed**
1. **Curated Knowledge** (18 files): High-quality MCP guides covering architecture, implementation, security
2. **Official Docs** (100+ files): Complete crawled documentation from modelcontextprotocol.io  
3. **Python SDK** (120+ files): Real implementation examples, source code, and usage patterns

### **Pipeline Performance**
- **Processing Speed**: ~2-5 files per second (FastEmbed is local, no rate limits)
- **Query Response**: Sub-5 second responses with relevant context
- **Index Size**: ~400-600 document chunks from full dataset
- **Memory Usage**: Modest - no local LLM loading required

## 📊 Expected Results

### **Test Mode Results** (13 files)
- Processing time: ~30-60 seconds
- Document chunks: ~40-80 chunks
- Coverage: Balanced sample from all three data sources

### **Full Mode Results** (~250 files)  
- Processing time: ~5-10 minutes
- Document chunks: ~400-600 chunks
- Comprehensive MCP knowledge coverage

### **RAG Query Performance**
- **Architecture Questions**: "How does MCP architecture work?" → Detailed explanations
- **Implementation Questions**: "How do I build an MCP server?" → Step-by-step guides with code
- **Debugging Questions**: "Common MCP connection issues?" → Troubleshooting guidance
- **Security Questions**: "MCP security best practices?" → Security recommendations

## 🔧 Technical Architecture

### **Pipeline Components**
1. **FileTypeRouter** → Routes .md and .py files to appropriate converters
2. **Document Converters** → MarkdownToDocument, TextFileToDocument (treats .py as text)
3. **DocumentJoiner** → Combines outputs from multiple converters
4. **DocumentCleaner** → Cleans up text while preserving technical content
5. **DocumentSplitter** → Chunks into ~400 words with 50-word overlap
6. **FastembedDocumentEmbedder** → Generates 1024-dim embeddings locally
7. **DocumentWriter** → Stores in Qdrant with metadata

### **Retrieval & Generation**
1. **FastembedTextEmbedder** → Converts user queries to vectors
2. **QdrantEmbeddingRetriever** → Finds top 5 relevant chunks
3. **ChatPromptBuilder** → Builds context-aware prompts for MCP domain
4. **GoogleGenAIChatGenerator** → Generates responses using gemini-2.5-flash

## 🧪 Testing Your Setup

### **Validate Each Step**
```bash
# 1. Test Qdrant connectivity
python 01_setup_qdrant.py --collection test_connection

# 2. Validate pipeline creation
python 02_create_pipeline.py  

# 3. Test with small subset
python 03_run_indexing.py --test

# 4. Test RAG queries
python 04_test_rag_system.py --collection mcp_phase1_baseline
```

### **Sample MCP Questions to Test**
- "What are the core components of MCP architecture?"
- "How do I implement MCP tools in Python?"
- "What transport mechanisms does MCP support?"
- "How do I handle MCP server authentication?"
- "What are common MCP debugging techniques?"

## 🎉 Success Indicators

You'll know Phase 1 is working when:
- ✅ All scripts run without errors
- ✅ Qdrant collection contains 400-600 document chunks
- ✅ RAG queries return relevant, accurate MCP guidance
- ✅ Responses include proper citations from source documents
- ✅ Processing completes in reasonable time (under 10 minutes)
- ✅ Ready foundation for Phase 2 enhancements

## 🔍 Troubleshooting

### **Common Issues**
- **Import Errors**: Ensure you're running from project root directory
- **Qdrant Connection**: Check `.env` credentials and network connectivity  
- **Missing Files**: Verify all three data directories exist and contain files
- **Memory Issues**: FastEmbed is efficient, but very large datasets may need chunking

### **Environment Variables Required**
```bash
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_api_key
QDRANT_COLLECTION_PHASE1=mcp_phase1_baseline
FASTEMBED_MODEL=BAAI/bge-large-en-v1.5
EMBEDDING_DIMENSION=1024
GOOGLE_API_KEY=your_google_api_key
LLM_MODEL=gemini-2.5-flash
```

---

**Next Step**: Phase 2 will enhance this baseline with advanced chunking strategies, metadata enrichment, and retrieval improvements.