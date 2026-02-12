"""
Configuration file for RAG System
Customize these settings to suit your needs
"""

# ============================================================================
# DOCUMENT PROCESSING
# ============================================================================

# Chunk size in characters
CHUNK_SIZE = 512

# Overlap between chunks in characters
# Helps maintain context continuity between chunks
CHUNK_OVERLAP = 50

# Maximum file size in bytes (50MB)
MAX_FILE_SIZE = 50 * 1024 * 1024

# Supported file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'md'}

# ============================================================================
# EMBEDDING & VECTOR DATABASE
# ============================================================================

# Embedding model options:
# - "all-MiniLM-L6-v2" (default) - Fast, 384-dim
# - "all-mpnet-base-v2" - More accurate, 768-dim
# - "distiluse-base-multilingual-cased-v2" - Multilingual
# - "all-roberta-large-v1" - Even more accurate
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Path to store vector database
DB_PATH = "chroma_db"

# ============================================================================
# RETRIEVAL SETTINGS
# ============================================================================

# Number of documents to initially retrieve
# Higher = more context but slower
DEFAULT_RETRIEVAL_K = 10

# Number of documents to use for final answer
# Higher = more sources but potentially more noise
DEFAULT_RERANK_K = 3

# Re-ranking method:
# - "ensemble" - Combines semantic + BM25 (recommended)
# - "bm25" - Keyword-based ranking (good for exact matches)
# - "diversity" - Selects diverse documents (good for summarization)
DEFAULT_RERANK_METHOD = "ensemble"

# Ensemble weights (only used if rerank_method = "ensemble")
SEMANTIC_WEIGHT = 0.6  # Semantic similarity weight
BM25_WEIGHT = 0.4      # BM25 ranking weight

# ============================================================================
# OLLAMA LLM SETTINGS
# ============================================================================

# Ollama server address
OLLAMA_BASE_URL = "http://localhost:11434"

# Default model to use
# Options depend on what's installed: mistral, llama2, neural-chat, etc.
OLLAMA_DEFAULT_MODEL = "mistral"

# Request timeout in seconds
OLLAMA_TIMEOUT = 300

# Default generation settings
OLLAMA_TEMPERATURE = 0.7  # 0 = deterministic, 2 = very creative
OLLAMA_TOP_K = 40         # Top K tokens to consider
OLLAMA_TOP_P = 0.9        # Nucleus sampling

# System prompt for answering questions
SYSTEM_PROMPT = """You are a helpful assistant. Use the following context to answer the question.
If the context doesn't contain the information needed to answer, say so clearly.
Provide accurate, well-structured answers based on the provided context."""

# ============================================================================
# FLASK APPLICATION SETTINGS
# ============================================================================

# Flask debug mode (set to False in production)
DEBUG = True

# Host to bind to
HOST = "127.0.0.1"

# Port to run on
PORT = 5000

# Upload folder path
UPLOAD_FOLDER = "uploads"

# Enable CORS (Cross-Origin Resource Sharing)
# Set to specific domains in production: ["https://yourdomain.com"]
CORS_ORIGINS = "*"

# ============================================================================
# PERFORMANCE TUNING
# ============================================================================

# Number of workers for parallel processing
NUM_WORKERS = 4

# Thread pool size
THREAD_POOL_SIZE = 2

# Batch processing size
BATCH_SIZE = 32

# Cache embeddings to disk (experimental)
CACHE_EMBEDDINGS = False

# ============================================================================
# LOGGING
# ============================================================================

# Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = "INFO"

# Log file path (None = console only)
LOG_FILE = None

# ============================================================================
# ADVANCED OPTIONS
# ============================================================================

# Persist vector database to disk
PERSIST_DB = True

# Enable similarity score thresholding
# If enabled, only return documents above this threshold
USE_SCORE_THRESHOLD = False
SCORE_THRESHOLD = 0.3

# Maximum number of chunks per document
MAX_CHUNKS_PER_DOC = 1000

# Enable query caching (experimental)
ENABLE_QUERY_CACHE = False
CACHE_TTL_SECONDS = 3600  # 1 hour

# ============================================================================
# MODEL-SPECIFIC SETTINGS
# ============================================================================

# Ollama models and their characteristics
MODELS = {
    "mistral": {
        "name": "Mistral 7B",
        "speed": "fast",
        "quality": "good",
        "memory": "4GB",
        "recommended": True
    },
    "llama2": {
        "name": "Llama 2",
        "speed": "medium",
        "quality": "excellent",
        "memory": "8GB",
        "recommended": True
    },
    "neural-chat": {
        "name": "Neural Chat",
        "speed": "fast",
        "quality": "good",
        "memory": "4GB",
        "recommended": False
    }
}

# ============================================================================
# FUNCTIONS TO LOAD CONFIGURATION
# ============================================================================

def get_config_as_dict():
    """Get all configuration as a dictionary"""
    import sys
    current_module = sys.modules[__name__]
    
    config = {}
    for key in dir(current_module):
        if key.isupper() and not key.startswith('_'):
            config[key] = getattr(current_module, key)
    
    return config


def print_config():
    """Print current configuration"""
    print("\n" + "=" * 60)
    print("RAG System Configuration")
    print("=" * 60)
    
    config = get_config_as_dict()
    
    sections = {
        "DOCUMENT": ["CHUNK_SIZE", "CHUNK_OVERLAP", "MAX_FILE_SIZE"],
        "EMBEDDING": ["EMBEDDING_MODEL", "DB_PATH"],
        "RETRIEVAL": ["DEFAULT_RETRIEVAL_K", "DEFAULT_RERANK_K", "DEFAULT_RERANK_METHOD"],
        "OLLAMA": ["OLLAMA_BASE_URL", "OLLAMA_DEFAULT_MODEL", "OLLAMA_TEMPERATURE"],
        "FLASK": ["HOST", "PORT", "DEBUG"],
    }
    
    for section, keys in sections.items():
        print(f"\n{section}:")
        for key in keys:
            if key in config:
                value = config[key]
                print(f"  {key}: {value}")


if __name__ == "__main__":
    print_config()
