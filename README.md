# RAG System - Retrieval Augmented Generation

A complete Retrieval Augmented Generation (RAG) system that allows you to upload documents, automatically chunk and embed them, store them in a vector database, retrieve relevant information with re-ranking, and generate answers using your local Ollama LLM.

## Features

✅ **Document Upload** - Support for PDF, TXT, and MD files
✅ **Smart Chunking** - Intelligent text chunking with overlap
✅ **Embeddings** - Using Sentence Transformers for semantic understanding
✅ **Vector Database** - Chroma DB for efficient similarity search
✅ **Re-ranking** - Multiple re-ranking strategies (BM25, Ensemble, Diversity)
✅ **Ollama Integration** - Direct integration with local Ollama LLM
✅ **Web Interface** - Clean, modern Flask-based web UI
✅ **Batch Processing** - Upload multiple documents at once
✅ **Real-time Status** - Monitor Ollama connection and model availability

## Architecture

```
┌─────────────────┐
│  PDF/TXT/MD     │
│    Upload       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Document Loader │─── PyMuPDF, file parsing
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Text Chunking  │─── Size-based, sentence-based
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Embeddings     │─── Sentence Transformers
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Vector Store   │─── Chroma DB
│  (Persistence)  │
└────────┬────────┘
         │
      (Query)
         │
         ▼
┌─────────────────┐
│  Retrieval      │─── Semantic Search
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Re-ranking     │─── BM25, Ensemble, Diversity
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Ollama LLM      │─── Generate final answer
└─────────────────┘
```

## Prerequisites

- Python 3.8+
- Ollama installed and running locally
- At least one model downloaded in Ollama (e.g., Mistral, Llama2)

## Installation

### 1. Clone or setup the project

```bash
cd c:\Users\conta\Desktop\RAG
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- **Flask** - Web framework
- **Flask-CORS** - Cross-Origin Resource Sharing
- **PyMuPDF (fitz)** - PDF parsing
- **ChromaDB** - Vector database
- **Sentence Transformers** - Embeddings
- **rank-bm25** - BM25 ranking
- **Requests** - HTTP client for Ollama

### 4. Ensure Ollama is Running

Make sure Ollama is running on your system:

```bash
# Start Ollama (if not running)
ollama serve

# In another terminal, pull a model if needed
ollama pull mistral
# or
ollama pull llama2
# or  
ollama pull neural-chat
```

## Usage

### 1. Start the Application

```bash
python app.py
```

The application will start at `http://localhost:5000`

### 2. Web Interface

- **Upload Documents** - Drag and drop or click to upload PDF/TXT/MD files
- **Configure Settings** - Adjust retrieval K, rerank K, and temperature
- **Ask Questions** - Submit queries to get answers based on uploaded documents
- **View Sources** - See which documents the answer was based on

### 3. API Endpoints

#### Upload a file
```bash
POST /api/upload
Content-Type: multipart/form-data

file: <document>
```

#### Upload multiple files
```bash
POST /api/upload-batch
Content-Type: multipart/form-data

files: <documents>
```

#### Query the RAG system
```bash
POST /api/query
Content-Type: application/json

{
  "query": "Your question here",
  "retrieval_k": 10,
  "rerank_k": 3,
  "rerank_method": "ensemble",
  "temperature": 0.7
}
```

#### Get status
```bash
GET /api/status
```

#### Check Ollama connection
```bash
GET /api/check-ollama
```

#### Set Ollama model
```bash
POST /api/set-model
Content-Type: application/json

{
  "model": "mistral"
}
```

#### Clear database
```bash
POST /api/clear-db
```

## Configuration

### Main Pipeline Parameters

In `app.py`, you can configure:

```python
rag_pipeline = RAGPipeline(
    db_path="chroma_db",
    ollama_base_url="http://localhost:11434",
    ollama_model="mistral",
    chunk_size=512,
    chunk_overlap=50
)
```

- **db_path** - Directory where the vector database will be stored
- **ollama_base_url** - URL of your Ollama server
- **ollama_model** - Default model to use
- **chunk_size** - Size of text chunks in characters
- **chunk_overlap** - Overlap between chunks

### Advanced Settings (Web UI)

- **Retrieval K** - Number of documents to initially retrieve (higher = more context but slower)
- **Rerank K** - Number of documents to use for generation (lower = faster, higher = more context)
- **Rerank Method**:
  - `ensemble` - Combines semantic similarity and BM25 scores
  - `bm25` - Traditional keyword-based ranking
  - `diversity` - Selects diverse documents
- **Temperature** - Controls randomness of LLM responses (0 = deterministic, 2 = very random)

## File Structure

```
RAG/
├── app.py                      # Flask application
├── rag_pipeline.py             # Main RAG orchestrator
├── document_loader.py          # PDF/TXT/MD loading
├── chunking.py                 # Text chunking strategies
├── embedding_manager.py        # Vector embeddings & storage
├── reranker.py                 # Re-ranking algorithms
├── ollama_client.py            # Ollama LLM integration
├── requirements.txt            # Python dependencies
├── uploads/                    # Uploaded documents (directory)
├── chroma_db/                  # Vector database (directory)
├── templates/
│   └── index.html              # Web UI
└── static/
    ├── style.css               # UI styles
    └── app.js                  # Client-side logic
```

## Supported Document Formats

- **PDF** (.pdf) - Parsed using PyMuPDF
- **Text** (.txt) - Plain text files
- **Markdown** (.md) - Markdown files

## How It Works

### 1. Document Ingestion
- Upload documents (PDF, TXT, MD)
- Extract text content
- Clean and normalize text

### 2. Chunking
- Split documents into overlapping chunks
- Default: 512 characters with 50-character overlap
- Can break at sentence/word boundaries for readability

### 3. Embedding
- Convert chunks to numerical embeddings using Sentence Transformers
- Model: `all-MiniLM-L6-v2` (lightweight, fast)
- Store in Chroma vector database with metadata

### 4. Retrieval (Query Time)
- Convert user query to embedding
- Search for semantically similar chunks using cosine similarity
- Retrieve top K documents

### 5. Re-ranking
- Re-score retrieved documents using different methods
- **BM25**: Keyword matching algorithm
- **Ensemble**: Combine semantic and BM25 scores
- **Diversity**: Select diverse documents to avoid redundancy
- Return top reranked documents

### 6. Generation
- Combine user query with reranked documents as context
- Send to Ollama LLM
- Generate coherent answer based on context

## Performance Optimization

### Chunking Strategy
- Larger chunks (512+) provide better context but slower retrieval
- Smaller chunks (256-) provide faster retrieval but less context
- Adjust based on your documents

### Embedding Model
- Current: `all-MiniLM-L6-v2` - Fast and accurate
- Alternative: `all-mpnet-base-v2` - More accurate but slower
- Change in `embedding_manager.py`

### Vector Search
- Cosine similarity by default
- Adjust in ChromaDB settings if needed

### LLM Temperature
- Lower (0.3-0.5): More focused, factual answers
- Medium (0.7): Good balance
- Higher (1.0-2.0): More creative responses

## Troubleshooting

### Ollama Connection Error
```
Error: Cannot connect to Ollama server at http://localhost:11434
```
**Solution**: Make sure Ollama is running:
```bash
ollama serve
```

### Model Not Found
```
Error: Model 'mistral' not found
```
**Solution**: Pull the model:
```bash
ollama pull mistral
```

### Out of Memory
If experiencing memory issues:
- Reduce `chunk_size` in configuration
- Use a smaller embedding model
- Reduce `retrieval_k` value
- Use smaller Ollama models (e.g., mistral instead of llama2-70b)

### Slow Performance
- Reduce `retrieval_k` for faster retrieval
- Use simpler `rerank_method` (bm25)
- Increase `chunk_size` to reduce total chunks
- Use a faster embedding model

### Database File Errors
If having issues with the vector database:
```bash
# Delete and recreate
rmdir /s chroma_db
# Restart the application
```

## Advanced Usage

### Using Different Embedding Models

Edit `embedding_manager.py`:
```python
self.model = SentenceTransformer("all-mpnet-base-v2")  # More accurate
self.model = SentenceTransformer("distiluse-base-multilingual-cased-v2")  # Multilingual
```

### Using Different Ollama Models

In web UI or API:
```bash
curl -X POST http://localhost:5000/api/set-model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama2"}'
```

### Batch Processing

```python
from rag_pipeline import RAGPipeline

rag = RAGPipeline()
result = rag.ingest_directory("path/to/documents")
print(f"Ingested {result['successful']} files with {result['total_chunks']} chunks")
```

### Custom System Prompt

Modify the system prompt in `ollama_client.py`:
```python
system_prompt = "You are an expert in the domain. Answer concisely and cite sources."
```

## License

This project is provided as-is for educational and personal use.

## Support

For issues or questions, check:
1. Ollama is running and models are available
2. All dependencies are installed correctly
3. Check browser console for frontend errors
4. Check terminal output for backend errors

## Credits

Built using:
- **Flask** - Web framework
- **ChromaDB** - Vector database
- **Sentence Transformers** - Embedding model
- **Ollama** - Local LLM inference
- **rank-bm25** - Ranking algorithm
