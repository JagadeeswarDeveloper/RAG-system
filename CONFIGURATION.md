# RAG System Configuration Update

## ✅ System Components Updated

The RAG system has been updated to use:

### 1. **LLM (Language Model)**
- **Name**: Mistral
- **Source**: Ollama (Local inference)
- **Usage**: Answer generation based on retrieved context

### 2. **Embeddings Model**
- **Name**: nomic-embed-text
- **Source**: Ollama (Local inference)
- **Dimension**: 768-dimensional vectors
- **Usage**: Convert text chunks and queries to semantic vectors

### 3. **Vector Store**
- **Name**: ChromaDB
- **Storage**: DuckDB + Parquet (persistent)
- **Search**: Cosine similarity
- **Usage**: Store and retrieve document embeddings

## 🚀 Setup Instructions

### Prerequisites
Ensure Ollama is installed and has the required models:

```bash
# Start Ollama server
ollama serve

# In another terminal, pull the models
ollama pull mistral
ollama pull nomic-embed-text
```

### Verify Setup
```bash
# Check that models are installed
ollama list

# You should see:
# mistral
# nomic-embed-text
```

## 📊 Configuration Details

### RAG Pipeline Initialization
```python
from rag_pipeline import RAGPipeline

rag = RAGPipeline(
    db_path="chroma_db",
    ollama_base_url="http://localhost:11434",
    ollama_model="mistral",  # LLM model
    chunk_size=512,
    chunk_overlap=50
)
```

### Embedding Manager
```python
from embedding_manager import EmbeddingManager

embedding_mgr = EmbeddingManager(
    ollama_base_url="http://localhost:11434",
    model_name="nomic-embed-text"  # Embedding model
)
```

### Vector Store
```python
from embedding_manager import VectorStore

vector_store = VectorStore(
    db_path="chroma_db",
    ollama_base_url="http://localhost:11434",
    embedding_model="nomic-embed-text"
)
```

## 🔄 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    INGESTION PIPELINE                       │
├─────────────────────────────────────────────────────────────┤
│ Upload Document → Chunk → Embed (Ollama) → Store (Chroma)  │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                      QUERY PIPELINE                         │
├─────────────────────────────────────────────────────────────┤
│ Query → Embed (Ollama) → Search (Chroma) → Rerank          │
│                                            ↓
│                                    LLM (Mistral)
│                                            ↓
│                                        Answer
└─────────────────────────────────────────────────────────────┘
```

## 📈 Performance Characteristics

| Metric | Value |
|--------|-------|
| Embedding Dimension | 768 |
| Embedding Source | Ollama (local) |
| Vector Search | <100ms for 100k+ documents |
| LLM Model | Mistral |
| LLM Inference | Local (Ollama) |
| Vector Store | ChromaDB |
| Storage | Persistent (DuckDB) |

## 🔧 Model Information

### Mistral
- Type: Large Language Model
- Context: Up to 32k tokens
- Size: ~7B parameters
- Speed: Good balance of quality and speed
- Use: Generate answers based on retrieved context

### nomic-embed-text
- Type: Embedding Model
- Dimension: 768
- Context: Up to 8k tokens
- Size: ~137M parameters
- Matryoshka: Yes (supports lower dimensions)
- Use: Convert text to semantic vectors

## 🔌 API Endpoints

The system uses Ollama's API endpoints:

### Embedding Endpoint
```
POST /api/embeddings
{
  "model": "nomic-embed-text",
  "prompt": "text to embed"
}
```

### LLM Generation Endpoint
```
POST /api/generate
{
  "model": "mistral",
  "prompt": "question with context",
  "temperature": 0.7
}
```

## 📝 Modified Files

The following files have been updated to use Ollama for embeddings:

- **embedding_manager.py** - Now uses Ollama's embedding API instead of Sentence Transformers
- **rag_pipeline.py** - Updated to pass Ollama URL to VectorStore
- **RAG_System_Tutorial.ipynb** - Updated tutorial to show new configuration

## ✅ Benefits of This Configuration

✓ **No External Dependencies**: Everything runs locally
✓ **Better Integration**: Single Ollama server for both LLM and embeddings
✓ **Cost Effective**: No API calls, everything local
✓ **Privacy**: All data stays on your machine
✓ **Control**: Full control over model versions and updates
✓ **Consistency**: Same inference engine for embeddings and LLM

## 🚀 Running the System

```bash
# 1. Ensure Ollama is running
ollama serve

# 2. In another terminal, start the RAG application
python app.py

# 3. Open browser
# Navigate to http://localhost:5000

# 4. Upload documents and start querying!
```

## 📊 Verification

To verify the system is working correctly:

```bash
# Test Ollama connection
curl http://localhost:11434/api/tags

# You should see:
# {"models": ["mistral", "nomic-embed-text", ...]}
```

## 🆘 Troubleshooting

### Models Not Found
```bash
ollama pull mistral
ollama pull nomic-embed-text
```

### Embedding Errors
- Ensure `nomic-embed-text` is installed: `ollama pull nomic-embed-text`
- Check Ollama is running: `ollama serve`

### LLM Errors
- Ensure `mistral` is installed: `ollama pull mistral`
- Check model name is correct in configuration

## 📚 Additional Resources

- [Ollama GitHub](https://github.com/ollama/ollama)
- [Nomic Embed Text](https://huggingface.co/nomic-ai/nomic-embed-text)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Mistral AI](https://www.mistral.ai/)

---

**Configuration Updated**: February 12, 2026
**Status**: ✅ Ready to Use
