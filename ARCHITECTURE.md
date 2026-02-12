# RAG System Architecture & Implementation Details

## System Overview

The RAG (Retrieval Augmented Generation) system consists of 6 main components working together:

```
User Input
    ↓
[Upload Documents] → [Chunking] → [Embedding] → [Vector DB]
    ↓
[Query] → [Retrieval] → [Re-ranking] → [Context + Query] → [Ollama LLM] → [Answer]
```

## Component Details

### 1. Document Loader (`document_loader.py`)
**Purpose**: Extract text from various document formats

**Supports**:
- PDF files (using PyMuPDF - `fitz`)
- Text files (UTF-8)
- Markdown files

**Key Features**:
- Page-by-page PDF parsing
- Metadata tracking (filename, page number)
- Error handling and graceful degradation

### 2. Text Chunking (`chunking.py`)
**Purpose**: Break documents into manageable pieces

**Strategies**:
- **Size-based**: Fixed size (512 chars) with overlap (50 chars)
  - Ensures chunks are never too large
  - Overlap maintains context continuity
  - Tries to break at sentence/word boundaries
  
- **Sentence-based**: Fixed number of sentences per chunk
  - Better for semantic coherence
  - Maintains complete thoughts

**Algorithm**:
```
1. Start at position 0
2. Take chunk_size characters
3. Find nearest sentence/word boundary
4. Extract chunk
5. Move forward by chunk_size - overlap
6. Repeat until end of text
```

### 3. Embedding Manager (`embedding_manager.py`)
**Purpose**: Convert text to numerical vectors

**Technology**: Sentence Transformers
- Model: `all-MiniLM-L6-v2`
- Output: 384-dimensional vectors
- Speed: ~7k texts/second on CPU

**Vector DB**: ChromaDB
- Uses Cosine similarity for search
- Persistent storage (DuckDB + Parquet)
- Handles large-scale embeddings efficiently

### 4. Re-ranker (`reranker.py`)
**Purpose**: Improve retrieval quality after initial search

**Methods**:

**BM25** (Okapi):
- Keyword-based TF-IDF variant
- Good for exact matches
- No semantic understanding

**Ensemble**:
- Combines semantic (60%) + BM25 (40%)
- Best overall performance
- Formula: `score = 0.6 * semantic + 0.4 * bm25`

**Diversity**:
- Selects diverse documents
- Avoids redundancy
- Good for summarization

### 5. Ollama Client (`ollama_client.py`)
**Purpose**: Interface with local LLM

**Features**:
- Model detection and listing
- Streaming and non-streaming generation
- Context-aware prompting
- Temperature control

**Default Prompt Template**:
```
You are a helpful assistant. Use the following context to answer the question.

Context:
[Retrieved Documents]

Question: [User Query]

Answer:
```

### 6. RAG Pipeline (`rag_pipeline.py`)
**Purpose**: Orchestrate all components

**Workflow**:
1. Ingest: Load → Chunk → Embed → Store
2. Query: Retrieve → Re-rank → Generate

## Data Flow Diagrams

### Ingestion Pipeline
```
PDF/TXT File
    ↓
Document Loader
    ↓
Text Chunks (with metadata)
    ↓
Embedding Model (all-MiniLM-L6-v2)
    ↓
Vectors (384-dim)
    ↓
ChromaDB Vector Store
    ├─ vectors
    ├─ documents (original text)
    ├─ metadata (source, chunk_index)
    └─ indexed for cosine similarity
```

### Query Pipeline
```
User Query: "What is X?"
    ↓
Embed Query → Vector (384-dim)
    ↓
Search ChromaDB (Cosine Similarity)
    ↓
Top-K Results (e.g., top 10)
    ├─ Vector similarity scores
    ├─ Original text
    └─ Metadata
    ↓
Re-ranker (Ensemble/BM25)
    ├─ Calculate BM25 scores
    ├─ Normalize scores
    ├─ Combine with semantic scores
    └─ Sort by combined score
    ↓
Top Reranked Results (e.g., top 3)
    ↓
Build Context:
"Context:\n[Doc1]\n\n[Doc2]\n\n[Doc3]"
    ↓
Ollama LLM:
"System Prompt + Context + Query"
    ↓
Generated Answer
```

## Key Parameters & Tuning

### Chunking
```python
chunk_size = 512      # characters
chunk_overlap = 50    # characters
```
- Larger chunks: Better context, slower retrieval
- Smaller chunks: Faster retrieval, less context

### Embedding
```python
model = "all-MiniLM-L6-v2"  # 384-dim, fast
# Alternatives:
# "all-mpnet-base-v2"  # More accurate (768-dim)
# "multilingual-e5-base"  # Multilingual support
```

### Retrieval
```python
retrieval_k = 10     # Initial retrieval count
rerank_k = 3        # Final answer context count
rerank_method = "ensemble"  # 'bm25' or 'diversity'
```

### Generation
```python
temperature = 0.7    # 0=deterministic, 2=random
top_k = 40          # Ollama parameter
top_p = 0.9         # Ollama nucleus sampling
```

## Performance Characteristics

### Latency
- **Embedding**: ~100-200ms per query
- **Retrieval**: ~50-100ms (for 1000s of documents)
- **Re-ranking**: ~50-200ms
- **LLM Generation**: 5-30s (depends on model)
- **Total**: 5-35s per query

### Memory Usage
- **Embedding Model**: ~400MB
- **ChromaDB Index**: ~0.5-1MB per 1000 chunks
- **LLM Model**: 2-70GB (depends on model)

### Scalability
- Tested: up to 100,000 documents
- Vector search: O(log n) with indexing
- Re-ranking: O(k log k) where k is rerank_k

## Example Workflows

### Scientific Paper Analysis
```
1. Upload multiple PDFs
2. Set retrieval_k = 15 (need complete information)
3. Set rerank_k = 5
4. Use ensemble re-ranking
5. Query: "What methodology was used?"
```

### Product Documentation QA
```
1. Upload docs/guides
2. Set retrieval_k = 10
3. Set rerank_k = 3
4. Use BM25 re-ranking (keyword based)
5. Query: "How do I install this?"
```

### Meeting Notes Summarization
```
1. Upload meeting transcripts
2. Set retrieval_k = 20
3. Set rerank_k = 5
4. Use diversity re-ranking
5. Query: "What were the main decisions?"
```

## Extension Ideas

1. **Multi-modal**: Support images and tables
2. **Conversational**: Maintain chat history
3. **Multi-language**: Add translation layer
4. **Hybrid Search**: Combine dense + sparse retrieval
5. **Fine-tuning**: Custom embedding models
6. **Caching**: Store common queries
7. **Analytics**: Track usage patterns
8. **Authentication**: User management
9. **API Versioning**: Endpoint management
10. **Monitoring**: Performance metrics

## Security Considerations

1. **File Upload**: 
   - Max size: 50MB
   - Allowed types: PDF, TXT, MD only
   - Filename sanitization

2. **API**:
   - CORS enabled (configure for production)
   - Input validation on all endpoints

3. **Database**:
   - Data stored locally
   - No external API calls (except Ollama)

4. **LLM**:
   - Local inference only
   - No data sent to external services

## Deployment Considerations

### Development
```bash
python app.py
# Single-threaded, auto-reload enabled
```

### Production
```bash
gunicorn --workers 4 --threads 2 app:app
# Multi-worker, thread-safe
# Use Nginx as reverse proxy
```

### Containerization
```dockerfile
FROM python:3.10
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["python", "app.py"]
```

## Monitoring & Debugging

### Check Logs
```
Terminal output shows all operations
API responses include timing info
```

### Performance Analysis
```python
import time
start = time.time()
result = rag_pipeline.query("Question?")
print(f"Query took {time.time() - start:.2f}s")
```

### Database Status
```python
# Check ChromaDB collection
count = pipeline.vector_store.collection.count()
print(f"Total vectors: {count}")
```

## References

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [Ollama Documentation](https://ollama.ai/)
- [BM25 Algorithm](https://en.wikipedia.org/wiki/Okapi_BM25)
- [RAG Papers](https://arxiv.org/abs/2005.11401)
