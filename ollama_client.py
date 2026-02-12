"""
Module for interacting with local Ollama LLM
"""
import requests
from typing import Optional, List, Dict
import json


class OllamaClient:
    """Client for interacting with Ollama LLM"""
    
    def __init__(self, base_url: str = "http://localhost:11434", 
                 model: str = "mistral",
                 timeout: int = 300):
        """
        Initialize Ollama client
        
        Args:
            base_url: Base URL of Ollama server
            model: Model name to use (e.g., 'mistral', 'llama2', 'neural-chat')
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.timeout = timeout
    
    def check_connection(self) -> bool:
        """Check if Ollama server is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.ConnectionError:
            return False
        except Exception as e:
            print(f"Error checking Ollama connection: {e}")
            return False
    
    def get_available_models(self) -> List[str]:
        """Get list of available models (returns short names for display)"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return [model['name'].split(':')[0] for model in data.get('models', [])]
            return []
        except Exception as e:
            print(f"Error getting models: {e}")
            return []
    
    def get_available_models_full(self) -> List[str]:
        """Get list of available models with full names including version tags"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except Exception as e:
            print(f"Error getting models: {e}")
            return []
    
    def generate(self, prompt: str, 
                stream: bool = False,
                temperature: float = 0.7,
                top_k: int = 40,
                top_p: float = 0.9) -> str:
        """
        Generate text using Ollama
        
        Args:
            prompt: Input prompt
            stream: Whether to stream the response
            temperature: Sampling temperature (0-2)
            top_k: Top K tokens to consider
            top_p: Nucleus sampling parameter
        
        Returns:
            Generated text
        """
        try:
            url = f"{self.base_url}/api/generate"
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": stream,
                "options": {
                    "temperature": temperature,
                    "top_k": top_k,
                    "top_p": top_p
                }
            }
            
            response = requests.post(url, json=payload, timeout=self.timeout)
            
            if response.status_code == 200:
                if stream:
                    # Handle streaming response
                    full_response = ""
                    for line in response.iter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                full_response += data.get('response', '')
                            except json.JSONDecodeError:
                                continue
                    return full_response
                else:
                    # Handle non-streaming response
                    data = response.json()
                    return data.get('response', '')
            else:
                error_msg = f"Model error: HTTP {response.status_code}"
                if response.status_code == 404:
                    error_msg = f"Model '{self.model}' not found. Please ensure it's installed with: ollama pull {self.model}"
                return error_msg
        
        except requests.exceptions.Timeout:
            return "Error: Request timeout"
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama server"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def generate_with_context(self, query: str, context: List[str],
                            temperature: float = 0.7) -> str:
        """
        Generate answer using retrieved context
        
        Args:
            query: User query
            context: List of context documents
            temperature: Sampling temperature
        
        Returns:
            Generated response
        """
        # Build context string
        context_str = "\n\n".join(context)
        
        # Create prompt with context
        prompt = f"""You are a helpful assistant. Use the following context to answer the question.

Context:
{context_str}

Question: {query}

Answer:"""
        
        return self.generate(prompt, temperature=temperature)
    
    def rag_query(self, query: str, retrieved_docs: List[Dict],
                 system_prompt: Optional[str] = None,
                 temperature: float = 0.7) -> str:
        """
        Answer query using RAG (Retrieval Augmented Generation)
        
        Args:
            query: User query
            retrieved_docs: List of retrieved documents with 'content' field
            system_prompt: Optional system prompt
            temperature: Sampling temperature
        
        Returns:
            Generated response
        """
        # Extract content from retrieved documents
        context_list = [doc['content'] for doc in retrieved_docs]
        
        # Build context
        context_str = "\n\n".join(context_list)
        
        # Build prompt
        if system_prompt is None:
            system_prompt = "You are a helpful assistant. Answer the question based on the provided context. If the context doesn't contain relevant information, say so."
        
        prompt = f"""{system_prompt}

Context:
{context_str}

Question: {query}

Answer:"""
        
        return self.generate(prompt, temperature=temperature)
