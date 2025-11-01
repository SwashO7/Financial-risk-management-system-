"""
Retrieval-Augmented Generation (RAG) pipeline for financial news chatbot.
Uses Sentence-BERT for embeddings and FAISS for vector similarity search.
"""

import numpy as np
import faiss
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer
import re
import config


class RAGPipeline:
    """
    Complete RAG implementation for financial news question-answering.
    Supports document indexing, retrieval, and LLM-based generation.
    """
    
    def __init__(self, embedding_model: Optional[str] = None):
        """
        Initialize RAG pipeline.
        
        Args:
            embedding_model: Name of sentence-transformers model
        """
        self.embedding_model_name = embedding_model or config.EMBEDDING_MODEL
        self.embedding_model = None
        self.index = None
        self.chunks = []
        self.chunk_metadata = []
        self.embedding_dim = 384  # Dimension for all-MiniLM-L6-v2
        
        # Initialize embedding model lazily
        self._init_embedding_model()
    
    def _init_embedding_model(self):
        """Initialize the sentence transformer model."""
        try:
            print(f"Loading embedding model: {self.embedding_model_name}")
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
            print(f"Embedding model loaded. Dimension: {self.embedding_dim}")
        except Exception as e:
            print(f"Error loading embedding model: {e}")
            raise
    
    def chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Number of overlapping characters
            
        Returns:
            List of text chunks
        """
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
                # Look for sentence endings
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
        """
        Create vector embeddings and FAISS index from articles.
        
        Args:
            articles: List of article dictionaries with title, content, etc.
            
        Returns:
            Number of chunks indexed
        """
        print("Indexing documents...")
        
        # Reset state
        self.chunks = []
        self.chunk_metadata = []
        
        # Process each article
        for article in articles:
            # Combine title and content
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
            return 0
        
        # Create embeddings
        print(f"Creating embeddings for {len(self.chunks)} chunks...")
        embeddings = self.embedding_model.encode(
            self.chunks,
            show_progress_bar=False,
            normalize_embeddings=True
        )
        
        # Create FAISS index
        embeddings = np.array(embeddings).astype('float32')
        
        # Use IndexFlatIP for cosine similarity (since embeddings are normalized)
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        self.index.add(embeddings)
        
        print(f"Indexed {len(self.chunks)} chunks")
        return len(self.chunks)
    
    def retrieve(self, query: str, top_k: int = None) -> List[Dict]:
        """
        Retrieve most relevant chunks for a query.
        
        Args:
            query: User question
            top_k: Number of chunks to retrieve
            
        Returns:
            List of dictionaries with chunk text, metadata, and similarity score
        """
        if self.index is None or len(self.chunks) == 0:
            return []
        
        top_k = top_k or config.TOP_K_RETRIEVAL
        top_k = min(top_k, len(self.chunks))  # Don't retrieve more than available
        
        # Embed query
        query_embedding = self.embedding_model.encode(
            [query],
            normalize_embeddings=True
        )
        query_embedding = np.array(query_embedding).astype('float32')
        
        # Search
        scores, indices = self.index.search(query_embedding, top_k)
        
        # Prepare results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.chunks):
                results.append({
                    "text": self.chunks[idx],
                    "metadata": self.chunk_metadata[idx],
                    "score": float(score)
                })
        
        return results
    
    def generate_answer(self, query: str, context_chunks: List[Dict]) -> str:
        """
        Generate answer using retrieved context (simulated LLM).
        
        Args:
            query: User question
            context_chunks: Retrieved chunks with metadata
            
        Returns:
            Generated answer string
        """
        if not context_chunks:
            return "I don't have enough information to answer that question based on the available financial news."
        
        # Combine context
        context_texts = [chunk["text"] for chunk in context_chunks]
        combined_context = "\n\n".join(context_texts[:3])  # Use top 3 chunks
        
        # Truncate if too long
        if len(combined_context) > config.MAX_CONTEXT_LENGTH:
            combined_context = combined_context[:config.MAX_CONTEXT_LENGTH] + "..."
        
        # Simulated LLM generation (rule-based)
        answer = self._simulate_llm_generation(query, combined_context, context_chunks)
        
        return answer
    
    def _simulate_llm_generation(self, query: str, context: str, chunks: List[Dict]) -> str:
        """
        Simulate LLM answer generation using rule-based approach.
        
        Args:
            query: User question
            context: Combined context text
            chunks: Retrieved chunks with metadata
            
        Returns:
            Generated answer
        """
        query_lower = query.lower()
        
        # Extract key information from context
        sentences = re.split(r'[.!?]+', context)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Build answer based on query type
        answer_parts = []
        
        # Question type detection
        if any(word in query_lower for word in ["what", "which", "who"]):
            # Informational question - provide direct facts
            relevant_sentences = [s for s in sentences[:3] if len(s) > 30]
            if relevant_sentences:
                answer_parts.append("Based on recent financial news:\n\n")
                answer_parts.append(relevant_sentences[0])
                if len(relevant_sentences) > 1:
                    answer_parts.append(f" {relevant_sentences[1]}")
        
        elif any(word in query_lower for word in ["why", "how"]):
            # Explanatory question - provide reasoning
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
            for chunk in chunks[:2]:  # Limit to 2 sources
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
        """
        Complete RAG query: retrieve and generate answer.
        
        Args:
            question: User question
            top_k: Number of chunks to retrieve
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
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
_rag_pipeline = None

def get_rag_pipeline() -> RAGPipeline:
    """Get or create the RAGPipeline singleton instance."""
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline()
    return _rag_pipeline
