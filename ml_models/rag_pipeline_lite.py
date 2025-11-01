"""
Lightweight RAG pipeline without PyTorch dependency.
Uses TF-IDF for embeddings instead of Sentence-BERT.
"""

import numpy as np
from typing import List, Dict, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
import config


class LightweightRAGPipeline:
    """
    RAG implementation using TF-IDF instead of neural embeddings.
    Works without PyTorch - perfect for Windows compatibility.
    """
    
    def __init__(self):
        """Initialize lightweight RAG pipeline."""
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        self.chunks = []
        self.chunk_metadata = []
        self.chunk_vectors = None
        self.index = None  # Initialize index attribute
        
    def chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """Split text into overlapping chunks."""
        chunk_size = chunk_size or config.CHUNK_SIZE
        overlap = overlap or config.CHUNK_OVERLAP
        
        if not text or len(text) < chunk_size:
            return [text] if text else []
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                sentence_end = max(
                    text.rfind('. ', start, end),
                    text.rfind('! ', start, end),
                    text.rfind('? ', start, end)
                )
                if sentence_end > start:
                    end = sentence_end + 1
            
            chunks.append(text[start:end].strip())
            start = end - overlap
        
        return chunks
    
    def index_documents(self, articles: List[Dict]) -> int:
        """Create TF-IDF vectors from articles."""
        print("Indexing documents with TF-IDF...")
        
        # Reset state
        self.chunks = []
        self.chunk_metadata = []
        
        # Process each article
        for article in articles:
            title = article.get("title", "")
            content = article.get("content", article.get("description", ""))
            
            if not content:
                continue
            
            # Create chunks
            full_text = f"{title}\n\n{content}"
            chunks = self.chunk_text(full_text)
            
            # Store chunks with metadata
            for chunk in chunks:
                if len(chunk.strip()) < 50:  # Skip very short chunks
                    continue
                    
                self.chunks.append(chunk)
                self.chunk_metadata.append({
                    "title": title,
                    "source": article.get("source", "Unknown"),
                    "url": article.get("url", ""),
                    "published": article.get("publishedAt", "")
                })
        
        if not self.chunks:
            print("No chunks to index")
            self.index = None
            return 0
        
        # Create TF-IDF vectors
        print(f"Creating TF-IDF vectors for {len(self.chunks)} chunks...")
        self.chunk_vectors = self.vectorizer.fit_transform(self.chunks)
        self.index = True  # Mark as indexed successfully
        
        print(f"Indexed {len(self.chunks)} chunks")
        return len(self.chunks)
    
    def retrieve(self, query: str, top_k: int = None) -> List[Dict]:
        """Retrieve most relevant chunks using TF-IDF similarity."""
        if self.chunk_vectors is None or len(self.chunks) == 0:
            return []
        
        top_k = top_k or config.TOP_K_RETRIEVAL
        top_k = min(top_k, len(self.chunks))
        
        # Vectorize query
        query_vector = self.vectorizer.transform([query])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_vector, self.chunk_vectors)[0]
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Prepare results
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:  # Only include if there's some similarity
                results.append({
                    "text": self.chunks[idx],
                    "metadata": self.chunk_metadata[idx],
                    "score": float(similarities[idx])
                })
        
        return results
    
    def generate_answer(self, query: str, context_chunks: List[Dict]) -> str:
        """Generate answer using retrieved context."""
        if not context_chunks:
            return "I don't have enough information to answer that question based on the available financial news."
        
        # Combine context
        context_texts = [chunk["text"] for chunk in context_chunks]
        combined_context = "\n\n".join(context_texts[:3])
        
        # Truncate if too long
        if len(combined_context) > config.MAX_CONTEXT_LENGTH:
            combined_context = combined_context[:config.MAX_CONTEXT_LENGTH] + "..."
        
        # Generate answer
        answer = self._simulate_llm_generation(query, combined_context, context_chunks)
        
        return answer
    
    def _simulate_llm_generation(self, query: str, context: str, chunks: List[Dict]) -> str:
        """Simulate LLM answer generation using rule-based approach."""
        query_lower = query.lower()
        
        # Extract key information from context
        sentences = re.split(r'[.!?]+', context)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Build answer based on query type
        answer_parts = []
        
        # Question type detection
        if any(word in query_lower for word in ["what", "which", "who"]):
            # Informational question
            relevant_sentences = [s for s in sentences[:3] if len(s) > 30]
            if relevant_sentences:
                answer_parts.append("Based on recent financial news:\n\n")
                answer_parts.append(relevant_sentences[0])
                if len(relevant_sentences) > 1:
                    answer_parts.append(f" {relevant_sentences[1]}")
        
        elif any(word in query_lower for word in ["why", "how"]):
            # Explanatory question
            relevant_sentences = [s for s in sentences[:4] if len(s) > 30]
            if relevant_sentences:
                answer_parts.append("According to recent reports:\n\n")
                answer_parts.extend([f"{s}. " for s in relevant_sentences[:2]])
        
        elif any(word in query_lower for word in ["will", "future", "predict", "forecast"]):
            # Future-oriented question
            answer_parts.append("Based on current market trends and news:\n\n")
            relevant_sentences = [s for s in sentences[:3] if len(s) > 30]
            if relevant_sentences:
                answer_parts.extend([f"{s}. " for s in relevant_sentences[:2]])
            answer_parts.append("\n\nPlease note that market predictions are uncertain and subject to change.")
        
        else:
            # General question
            relevant_sentences = [s for s in sentences[:3] if len(s) > 30]
            if relevant_sentences:
                answer_parts.append(relevant_sentences[0])
                if len(relevant_sentences) > 1:
                    answer_parts.append(f" {relevant_sentences[1]}")
        
        # Add sources
        if chunks:
            answer_parts.append("\n\n**Sources:**\n")
            sources_added = set()
            for chunk in chunks[:2]:
                source = chunk["metadata"].get("source", "Unknown")
                title = chunk["metadata"].get("title", "")
                if title and title not in sources_added:
                    answer_parts.append(f"- {source}: \"{title}\"\n")
                    sources_added.add(title)
        
        answer = "".join(answer_parts)
        
        # Fallback if answer is too short
        if len(answer) < 100:
            answer = f"Based on recent financial news coverage:\n\n{sentences[0] if sentences else context[:200]}"
            if chunks:
                answer += f"\n\n(Source: {chunks[0]['metadata'].get('source', 'Unknown')})"
        
        return answer
    
    def query(self, question: str, top_k: int = None) -> Dict:
        """Complete RAG query: retrieve and generate answer."""
        # Check if index is available
        if not self.index or self.chunk_vectors is None:
            return {
                "answer": "I don't have any financial news indexed yet. Please refresh the news data and try again.",
                "sources": [],
                "num_sources": 0
            }
        
        # Retrieve relevant chunks
        retrieved_chunks = self.retrieve(question, top_k)
        
        # Generate answer
        answer = self.generate_answer(question, retrieved_chunks)
        
        # Prepare response
        return {
            "answer": answer,
            "sources": [
                {
                    "title": chunk["metadata"]["title"],
                    "source": chunk["metadata"]["source"],
                    "url": chunk["metadata"]["url"],
                    "relevance_score": round(chunk["score"], 3)
                }
                for chunk in retrieved_chunks[:3]
            ],
            "num_sources": len(retrieved_chunks)
        }


# Singleton instance
_lightweight_rag_pipeline = None

def get_lightweight_rag_pipeline() -> LightweightRAGPipeline:
    """Get or create the LightweightRAGPipeline singleton instance."""
    global _lightweight_rag_pipeline
    if _lightweight_rag_pipeline is None:
        _lightweight_rag_pipeline = LightweightRAGPipeline()
    return _lightweight_rag_pipeline
