"""
Flask web application for RAG system
"""
import os
import json
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from pathlib import Path
from rag_pipeline import RAGPipeline

# Configuration
UPLOAD_FOLDER = 'uploads'
DB_FOLDER = 'chroma_db'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'md'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# Create Flask app
app = Flask(__name__)
CORS(app)

# Configure upload folder
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DB_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize RAG pipeline
try:
    rag_pipeline = RAGPipeline(
        db_path=DB_FOLDER,
        ollama_base_url="http://localhost:11434",
        ollama_model="mistral"
    )
    
    # Check if the default model exists, if not use first available model
    if rag_pipeline.ollama_client.check_connection():
        try:
            available_models_full = rag_pipeline.ollama_client.get_available_models_full()
            available_models = rag_pipeline.ollama_client.get_available_models()
            
            # Filter out embedding models (usually contain 'embed' in the name)
            llm_models_full = [m for m in available_models_full if 'embed' not in m.lower()]
            llm_models = [m.split(':')[0] for m in llm_models_full]
            
            if llm_models and rag_pipeline.ollama_client.model not in available_models:
                print(f"Model '{rag_pipeline.ollama_client.model}' not found. Available LLM: {llm_models}")
                # Use the full name (with version tag) for actual model
                rag_pipeline.ollama_client.model = llm_models_full[0]
                print(f"Using: {rag_pipeline.ollama_client.model}")
            elif not llm_models:
                print(f"Warning: No LLM models found. Available: {available_models}")
        except Exception as e:
            print(f"Error checking model availability: {e}")
except Exception as e:
    print(f"Error initializing RAG pipeline: {e}")
    rag_pipeline = None

# Global state
app_state = {
    'documents_ingested': 0,
    'total_chunks': 0,
    'ollama_connected': False,
    'ollama_models': [],
    'initialization_error': None
}

# Update Ollama connection status on startup
if rag_pipeline:
    try:
        app_state['ollama_connected'] = rag_pipeline.ollama_client.check_connection()
        if app_state['ollama_connected']:
            app_state['ollama_models'] = rag_pipeline.ollama_client.get_available_models()
    except Exception as e:
        app_state['initialization_error'] = str(e)
        print(f"Error checking Ollama on startup: {e}")
else:
    app_state['initialization_error'] = "RAG pipeline failed to initialize"


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get application status"""
    return jsonify({
        'documents_ingested': app_state['documents_ingested'],
        'total_chunks': app_state['total_chunks'],
        'ollama_connected': app_state['ollama_connected'],
        'ollama_models': app_state['ollama_models'],
        'current_model': rag_pipeline.ollama_client.model
    })


@app.route('/api/check-ollama', methods=['GET'])
def check_ollama():
    """Check Ollama connection"""
    if not rag_pipeline:
        return jsonify({
            'connected': False,
            'models': [],
            'base_url': 'N/A',
            'error': 'RAG pipeline not initialized'
        }), 500
    
    try:
        connected = rag_pipeline.ollama_client.check_connection()
        app_state['ollama_connected'] = connected
        
        if connected:
            app_state['ollama_models'] = rag_pipeline.ollama_client.get_available_models()
        
        return jsonify({
            'connected': connected,
            'models': app_state['ollama_models'],
            'base_url': rag_pipeline.ollama_client.base_url
        })
    except Exception as e:
        return jsonify({
            'connected': False,
            'models': [],
            'base_url': 'N/A',
            'error': str(e)
        }), 500


@app.route('/api/set-model', methods=['POST'])
def set_model():
    """Set the Ollama model to use"""
    if not rag_pipeline:
        return jsonify({'success': False, 'message': 'RAG pipeline not initialized'}), 500
    
    try:
        data = request.json
        model = data.get('model', 'mistral')
        
        rag_pipeline.ollama_client.model = model
        
        return jsonify({
            'success': True,
            'current_model': model
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload and ingest a document"""
    if not rag_pipeline:
        return jsonify({'success': False, 'message': 'RAG pipeline not initialized'}), 500
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            'success': False, 
            'message': f'File type not allowed. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'
        }), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Ingest into RAG pipeline
        result = rag_pipeline.ingest_file(filepath)
        
        if result['success']:
            app_state['documents_ingested'] += 1
            app_state['total_chunks'] += result.get('chunks_created', 0)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error uploading file: {str(e)}'
        }), 500


@app.route('/api/upload-batch', methods=['POST'])
def upload_batch():
    """Upload multiple documents"""
    if not rag_pipeline:
        return jsonify({'success': False, 'message': 'RAG pipeline not initialized'}), 500
    
    if 'files' not in request.files:
        return jsonify({'success': False, 'message': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    results = {
        'total': len(files),
        'successful': 0,
        'failed': 0,
        'files': [],
        'total_chunks': 0
    }
    
    for file in files:
        if file and allowed_file(file.filename):
            try:
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                result = rag_pipeline.ingest_file(filepath)
                results['files'].append(result)
                
                if result['success']:
                    results['successful'] += 1
                    results['total_chunks'] += result.get('chunks_created', 0)
                    app_state['documents_ingested'] += 1
                    app_state['total_chunks'] += result.get('chunks_created', 0)
                else:
                    results['failed'] += 1
            
            except Exception as e:
                results['files'].append({
                    'success': False,
                    'filename': file.filename,
                    'message': str(e)
                })
                results['failed'] += 1
        else:
            results['files'].append({
                'success': False,
                'filename': file.filename,
                'message': 'File type not allowed'
            })
            results['failed'] += 1
    
    return jsonify(results)


@app.route('/api/query', methods=['POST'])
def query():
    """Process a RAG query"""
    # Check if RAG pipeline initialized
    if not rag_pipeline:
        return jsonify({
            'success': False,
            'message': f'RAG pipeline not initialized: {app_state.get("initialization_error", "Unknown error")}'
        }), 500
    
    data = request.json
    
    if not data or 'query' not in data:
        return jsonify({'success': False, 'message': 'No query provided'}), 400
    
    user_query = data.get('query', '').strip()
    retrieval_k = data.get('retrieval_k', 10)
    rerank_k = data.get('rerank_k', 3)
    rerank_method = data.get('rerank_method', 'ensemble')
    temperature = data.get('temperature', 0.7)
    
    if not user_query:
        return jsonify({'success': False, 'message': 'Query cannot be empty'}), 400
    
    try:
        result = rag_pipeline.query(
            user_query,
            retrieval_top_k=retrieval_k,
            rerank_top_k=rerank_k,
            rerank_method=rerank_method,
            temperature=temperature
        )
        
        # Ensure result has success and answer fields
        if 'success' not in result:
            result['success'] = True
        if 'answer' not in result:
            result['answer'] = 'No answer generated'
        
        return jsonify(result)
    
    except Exception as e:
        import traceback
        print(f"Query error: {e}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'answer': 'Error processing query',
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/clear-db', methods=['POST'])
def clear_database():
    """Clear the vector database"""
    if not rag_pipeline:
        return jsonify({'success': False, 'message': 'RAG pipeline not initialized'}), 500
    
    try:
        rag_pipeline.clear_database()
        app_state['documents_ingested'] = 0
        app_state['total_chunks'] = 0
        
        return jsonify({
            'success': True,
            'message': 'Database cleared successfully'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error clearing database: {str(e)}'
        }), 500


@app.route('/api/documents', methods=['GET'])
def list_documents():
    """List uploaded documents"""
    try:
        files = []
        if os.path.exists(app.config['UPLOAD_FOLDER']):
            for filename in os.listdir(app.config['UPLOAD_FOLDER']):
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                if os.path.isfile(filepath):
                    size = os.path.getsize(filepath)
                    files.append({
                        'name': filename,
                        'size': size,
                        'size_mb': round(size / (1024 * 1024), 2)
                    })
        
        return jsonify({
            'files': files,
            'total': len(files)
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("Starting RAG Application...")
    print(f"Ollama Status: {'Connected' if app_state['ollama_connected'] else 'Not Connected'}")
    if app_state['ollama_connected']:
        print(f"Available Models: {', '.join(app_state['ollama_models'])}")
    print("\nAccess the application at: http://localhost:5000")
    
    app.run(debug=True, port=5000, host='127.0.0.1')
