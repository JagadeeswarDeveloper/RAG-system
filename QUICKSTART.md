# Quick Start Guide - RAG System

## 5-Minute Setup

### Step 1: Ensure Ollama is Running
```bash
ollama serve
```

In another terminal, verify installation:
```bash
ollama list
```

If no models are listed, download one:
```bash
ollama pull mistral
```

### Step 2: Install and Start RAG System

**On Windows:**
```bash
setup.bat
python app.py
```

**On macOS/Linux:**
```bash
bash setup.sh
python3 app.py
```

### Step 3: Access Web Interface
Open your browser: **http://localhost:5000**

### Step 4: Upload Documents
1. Drag and drop PDF, TXT, or MD files
2. Or click the upload zone to select files
3. Wait for upload to complete
4. Check the "Total Chunks" counter

### Step 5: Ask Questions
1. Type your question in the search box
2. Click "Submit"
3. Wait for the answer (may take 10-30 seconds depending on LLM model)
4. View source documents used

## Common Tasks

### Upload a PDF
```
Click "Upload Files" → Select PDF → Done!
```

### Change the LLM Model
```
Select from "Ollama Model" dropdown
Choose: Mistral, Llama2, or Neural Chat
```

### Adjust Answer Quality
```
Advanced Settings:
- Retrieval K: Higher = more context
- Rerank K: Higher = more sources
- Temperature: Lower = more factual
```

### Clear All Documents
```
Click "Clear Database" (red button at bottom)
```

## Example Queries

After uploading documents, try:

**For Technical Documents:**
- "What are the main components?"
- "How does this system work?"
- "What are the key features?"

**For Business Documents:**
- "What is the quarterly revenue?"
- "Who are the key stakeholders?"
- "What are the objectives?"

**For General Knowledge:**
- "Summarize the main points"
- "What are the recommendations?"
- "Explain the methodology"

## Performance Tips

### For Faster Responses
- Reduce "Retrieval K" to 5
- Reduce "Rerank K" to 2
- Use "Mistral" model (fastest)
- Lower temperature to 0.5

### For Better Answers
- Increase "Retrieval K" to 15
- Increase "Rerank K" to 5
- Use "Llama2" model (better quality)
- Adjust temperature to 0.7

### For More Sources
- Switch Rerank Method to "ensemble"
- Increase "Rerank K"
- Check all source boxes

## Troubleshooting

### "Ollama is not connected"
```
✓ Ensure Ollama is running
✓ Check: http://localhost:11434/api/tags
✓ Windows: ollama serve
✓ macOS: Run the Ollama app
```

### "Model not found"
```
ollama pull mistral
```

### "Slow responses"
```
✓ Reduce Retrieval K
✓ Use smaller model (Mistral)
✓ Check your system resources
✓ Close other applications
```

### "Out of memory"
```
✓ Reduce chunk size in code
✓ Use a smaller Ollama model
✓ Restart Ollama
```

## API Usage Examples

### Using with Python

```python
import requests

# Query the RAG system
response = requests.post('http://localhost:5000/api/query', json={
    'query': 'What is the main topic?',
    'retrieval_k': 10,
    'rerank_k': 3,
    'temperature': 0.7
})

result = response.json()
print("Answer:", result['answer'])
print("Sources:", len(result['sources']))
```

### Using with cURL

```bash
curl -X POST http://localhost:5000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the main topic?",
    "retrieval_k": 10,
    "rerank_k": 3,
    "temperature": 0.7
  }'
```

### Upload File

```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@document.pdf"
```

## Supported Formats

- **PDF** - Full text extraction with page tracking
- **TXT** - Plain text files
- **MD** - Markdown files

## Next Steps

1. **Customize Embedding Model** - Edit `embedding_manager.py`
2. **Adjust Chunking Strategy** - Edit `chunking.py`
3. **Change Ollama Settings** - Edit `rag_pipeline.py`
4. **Deploy to Production** - Use Gunicorn + Nginx
5. **Add Authentication** - Add login system to Flask app

## Important Notes

- **First Run**: Embedding model will download (~400MB)
- **Vector DB**: Stored in `chroma_db/` directory
- **Uploads**: Stored in `uploads/` directory
- **Session**: Results are per-session (no persistence)

## Getting Help

1. Check README.md for detailed documentation
2. Review terminal output for error messages
3. Check browser console (F12) for frontend errors
4. Visit https://www.ollama.ai/ for Ollama help
5. Visit https://www.langchain.com/ for RAG concepts

## Next Step

Run the application:
```bash
python app.py
```

Then open: **http://localhost:5000**
