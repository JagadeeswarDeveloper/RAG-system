"""
Module for re-ranking retrieved documents
"""
from typing import List, Dict
from rank_bm25 import BM25Okapi
import re


class Reranker:
    """Re-rank retrieved documents using various strategies"""
    
    @staticmethod
    def bm25_rerank(query: str, documents: List[Dict], top_k: int = None) -> List[Dict]:
        """
        Re-rank documents using BM25 algorithm
        
        Args:
            query: Query text
            documents: List of retrieved documents
            top_k: Return top k documents (default: keep all)
        
        Returns:
            Re-ranked documents sorted by BM25 score
        """
        if not documents:
            return []
        
        # Tokenize documents
        tokenized_docs = []
        for doc in documents:
            tokens = Reranker._tokenize(doc['content'])
            tokenized_docs.append(tokens)
        
        # Create BM25 model
        bm25 = BM25Okapi(tokenized_docs)
        
        # Tokenize query
        query_tokens = Reranker._tokenize(query)
        
        # Score documents
        scores = bm25.get_scores(query_tokens)
        
        # Add BM25 scores to documents
        ranked_docs = []
        for i, doc in enumerate(documents):
            doc_copy = doc.copy()
            doc_copy['bm25_score'] = float(scores[i])
            ranked_docs.append(doc_copy)
        
        # Sort by BM25 score
        ranked_docs.sort(key=lambda x: x['bm25_score'], reverse=True)
        
        if top_k:
            ranked_docs = ranked_docs[:top_k]
        
        return ranked_docs
    
    @staticmethod
    def ensemble_rerank(query: str, documents: List[Dict], 
                       semantic_weight: float = 0.6,
                       bm25_weight: float = 0.4,
                       top_k: int = None) -> List[Dict]:
        """
        Re-rank using ensemble of semantic and BM25 scores
        
        Args:
            query: Query text
            documents: List of retrieved documents (should have 'score' from semantic search)
            semantic_weight: Weight for semantic similarity score
            bm25_weight: Weight for BM25 score
            top_k: Return top k documents
        
        Returns:
            Re-ranked documents with ensemble scores
        """
        if not documents:
            return []
        
        # Normalize semantic scores (0-1 range)
        if documents:
            max_semantic = max(doc.get('score', 0) for doc in documents) or 1
            for doc in documents:
                doc['norm_semantic_score'] = doc.get('score', 0) / max_semantic if max_semantic > 0 else 0
        
        # Get BM25 scores
        bm25_ranked = Reranker.bm25_rerank(query, documents)
        
        # Normalize BM25 scores
        if bm25_ranked:
            max_bm25 = max(doc.get('bm25_score', 0) for doc in bm25_ranked) or 1
            for doc in bm25_ranked:
                doc['norm_bm25_score'] = doc.get('bm25_score', 0) / max_bm25 if max_bm25 > 0 else 0
        
        # Calculate ensemble score
        for doc in bm25_ranked:
            ensemble_score = (
                doc.get('norm_semantic_score', 0) * semantic_weight +
                doc.get('norm_bm25_score', 0) * bm25_weight
            )
            doc['ensemble_score'] = ensemble_score
        
        # Sort by ensemble score
        bm25_ranked.sort(key=lambda x: x['ensemble_score'], reverse=True)
        
        if top_k:
            bm25_ranked = bm25_ranked[:top_k]
        
        return bm25_ranked
    
    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple tokenization"""
        # Convert to lowercase and split on non-alphanumeric characters
        tokens = re.findall(r'\b\w+\b', text.lower())
        return tokens
    
    @staticmethod
    def diversity_rerank(documents: List[Dict], top_k: int = 5) -> List[Dict]:
        """
        Re-rank for diversity - prioritize documents that are different from each other
        
        Args:
            documents: List of retrieved documents
            top_k: Return top k diverse documents
        
        Returns:
            Diverse set of documents
        """
        if not documents or len(documents) <= top_k:
            return documents
        
        # Start with highest scoring document
        selected = [documents[0]]
        remaining = documents[1:]
        
        while len(selected) < top_k and remaining:
            # Find document most different from selected ones
            best_doc = None
            best_distance = -1
            
            for candidate in remaining:
                # Calculate average dissimilarity to selected docs
                total_distance = 0
                for selected_doc in selected:
                    # Simple distance: difference in scores
                    distance = abs(
                        candidate.get('score', 0) - selected_doc.get('score', 0)
                    )
                    total_distance += distance
                
                avg_distance = total_distance / len(selected)
                
                if avg_distance > best_distance:
                    best_distance = avg_distance
                    best_doc = candidate
            
            if best_doc:
                selected.append(best_doc)
                remaining.remove(best_doc)
        
        return selected
