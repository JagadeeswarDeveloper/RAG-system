// API Base URL
const API_BASE = '/api';

// DOM Elements
const fileInput = document.getElementById('fileInput');
const dropZone = document.getElementById('dropZone');
const uploadBtn = document.getElementById('uploadBtn');
const queryForm = document.getElementById('queryForm');
const queryInput = document.getElementById('queryInput');
const queryBtn = document.getElementById('queryBtn');
const resultsContainer = document.getElementById('resultsContainer');
const emptyState = document.getElementById('emptyState');
const answerText = document.getElementById('answerText');
const sourcesList = document.getElementById('sourcesList');
const loadingSpinner = document.getElementById('loadingSpinner');
const uploadProgress = document.getElementById('uploadProgress');
const progressBar = document.getElementById('progressBar');
const progressText = document.getElementById('progressText');
const modelSelect = document.getElementById('modelSelect');
const temperature = document.getElementById('temperature');
const tempValue = document.getElementById('tempValue');
const clearDbBtn = document.getElementById('clearDbBtn');
const ollamaStatus = document.getElementById('ollama-status');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkOllamaStatus();
    updateStats();
    
    // Check Ollama status every 10 seconds
    setInterval(checkOllamaStatus, 10000);
});

// Event Listeners
function setupEventListeners() {
    // File upload
    uploadBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleDrop);
    dropZone.addEventListener('click', () => fileInput.click());
    
    // Query
    queryForm.addEventListener('submit', handleQuery);
    
    // Model selection
    modelSelect.addEventListener('change', (e) => {
        setModel(e.target.value);
    });
    
    // Temperature slider
    temperature.addEventListener('input', (e) => {
        tempValue.textContent = e.target.value;
    });
    
    // Clear database
    clearDbBtn.addEventListener('click', clearDatabase);
}

// File Upload Handlers
function handleDragOver(e) {
    e.preventDefault();
    dropZone.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    dropZone.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    
    const files = Array.from(e.dataTransfer.files);
    fileInput.files = e.dataTransfer.files;
    handleFileSelect({ target: { files: e.dataTransfer.files } });
}

function handleFileSelect(event) {
    const files = Array.from(event.target.files);
    if (files.length === 0) return;
    
    uploadFiles(files);
}

async function uploadFiles(files) {
    const formData = new FormData();
    files.forEach(file => {
        formData.append('files', file);
    });
    
    uploadProgress.style.display = 'block';
    progressBar.style.width = '0%';
    uploadBtn.disabled = true;
    
    try {
        const response = await fetch(`${API_BASE}/upload-batch`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification(`Uploaded ${data.successful}/${data.total} files`, 'success');
            if (data.successful > 0) {
                updateStats();
            }
        } else {
            showNotification('Error uploading files', 'danger');
        }
    } catch (error) {
        console.error('Upload error:', error);
        showNotification('Error uploading files', 'danger');
    } finally {
        uploadProgress.style.display = 'none';
        uploadBtn.disabled = false;
        fileInput.value = '';
    }
}

// Query Handler
async function handleQuery(event) {
    event.preventDefault();
    
    const query = queryInput.value.trim();
    if (!query) return;
    
    // Check Ollama connection
    if (!await checkOllamaConnection()) {
        showNotification('Ollama is not connected. Please check your setup.', 'danger');
        return;
    }
    
    queryBtn.disabled = true;
    loadingSpinner.classList.remove('d-none');
    resultsContainer.style.display = 'block';
    emptyState.style.display = 'none';
    answerText.innerHTML = '';
    sourcesList.innerHTML = '';
    
    try {
        const response = await fetch(`${API_BASE}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query,
                retrieval_k: parseInt(document.getElementById('retrievalK').value),
                rerank_k: parseInt(document.getElementById('rerankK').value),
                rerank_method: document.getElementById('rerankMethod').value,
                temperature: parseFloat(temperature.value)
            })
        });
        
        // Check HTTP status
        if (!response.ok) {
            throw new Error(`HTTP Error ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        
        // Validate data structure
        if (!data) {
            showNotification('Invalid response from server', 'danger');
            return;
        }
        
        // Check success field or error field
        const isSuccess = data.success !== false && !data.error;
        
        if (isSuccess && data.answer) {
            displayResults(data);
            queryInput.value = '';
        } else {
            const errorMsg = data.message || data.error || data.answer || 'Error processing query';
            showNotification(errorMsg, 'danger');
            
            // Still display results if we have an answer, even if success is false
            if (data.answer) {
                displayResults(data);
            }
        }
    } catch (error) {
        console.error('Query error:', error);
        showNotification(`Error: ${error.message || 'Failed to process query'}`, 'danger');
    } finally {
        queryBtn.disabled = false;
        loadingSpinner.classList.add('d-none');
    }
}

// Display Results
function displayResults(data) {
    // Validate answer field
    const answer = data.answer || 'No answer available';
    
    // Display answer
    answerText.innerHTML = `<p>${escapeHtml(answer)}</p>`;
    
    // Display sources
    if (data.sources && Array.isArray(data.sources) && data.sources.length > 0) {
        sourcesList.innerHTML = data.sources.map((source, index) => {
            const sourceTitle = source.metadata && source.metadata.source 
                ? ` - <small>${escapeHtml(source.metadata.source)}</small>` 
                : '';
            const content = source.content ? escapeHtml(source.content) : 'No content';
            const score = source.score !== undefined ? (source.score * 100).toFixed(0) : 'N/A';
            
            return `
                <div class="source-item">
                    <strong>Source ${index + 1}</strong>
                    ${sourceTitle}
                    <div class="source-content">
                        "${content}"
                    </div>
                    <div class="source-score">
                        Relevance: ${score}%
                    </div>
                </div>
            `;
        }).join('');
    } else {
        sourcesList.innerHTML = '<p class="text-muted">No sources found</p>';
    }
}

// Ollama Handlers
async function checkOllamaStatus() {
    try {
        const response = await fetch(`${API_BASE}/check-ollama`);
        const data = await response.json();
        
        if (data.connected) {
            ollamaStatus.textContent = `✓ Ollama Connected (${data.models.length} models)`;
            ollamaStatus.classList.remove('status-disconnected');
            ollamaStatus.classList.add('status-connected');
            
            // Update model select
            if (data.models.length > 0) {
                modelSelect.innerHTML = data.models.map(model => 
                    `<option value="${model}">${model}</option>`
                ).join('');
            }
        } else {
            ollamaStatus.textContent = '✗ Ollama Disconnected';
            ollamaStatus.classList.remove('status-connected');
            ollamaStatus.classList.add('status-disconnected');
        }
    } catch (error) {
        console.error('Error checking Ollama:', error);
        ollamaStatus.textContent = '✗ Cannot reach Ollama';
        ollamaStatus.classList.remove('status-connected');
        ollamaStatus.classList.add('status-disconnected');
    }
}

async function checkOllamaConnection() {
    try {
        const response = await fetch(`${API_BASE}/check-ollama`);
        const data = await response.json();
        return data.connected;
    } catch (error) {
        return false;
    }
}

async function setModel(model) {
    try {
        await fetch(`${API_BASE}/set-model`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ model: model })
        });
    } catch (error) {
        console.error('Error setting model:', error);
        showNotification('Error setting model', 'danger');
    }
}

// Database Management
async function clearDatabase() {
    if (!confirm('Are you sure you want to clear the entire database? This cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/clear-db`, {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Database cleared successfully', 'success');
            updateStats();
            resultsContainer.style.display = 'none';
            emptyState.style.display = 'block';
        } else {
            showNotification('Error clearing database', 'danger');
        }
    } catch (error) {
        console.error('Error clearing database:', error);
        showNotification('Error clearing database', 'danger');
    }
}

// Statistics
async function updateStats() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        document.getElementById('statDocs').textContent = data.documents_ingested;
        document.getElementById('statChunks').textContent = data.total_chunks;
    } catch (error) {
        console.error('Error updating stats:', error);
    }
}

// Utilities
function showNotification(message, type) {
    // Create alert
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.setAttribute('role', 'alert');
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Insert at top of container
    document.body.insertBefore(alert, document.body.firstChild);
    
    // Auto dismiss after 5 seconds
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
