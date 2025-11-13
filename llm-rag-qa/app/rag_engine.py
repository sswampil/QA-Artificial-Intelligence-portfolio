"""RAG engine integrating ChromaDB and LLM for question answering."""

import time
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
import requests
from openai import OpenAI

from app.config import settings
from app.models import Citation


class RAGEngine:
    """Retrieval-Augmented Generation engine."""

    def __init__(self):
        """Initialize the RAG engine with ChromaDB and embeddings."""
        self.embedding_model = SentenceTransformer(settings.embedding_model)

        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )

        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(
                name=settings.chroma_collection_name
            )
        except Exception:
            self.collection = self.chroma_client.create_collection(
                name=settings.chroma_collection_name,
                metadata={"description": "QA documentation collection"}
            )

        # Initialize LLM client
        if settings.llm_provider == "openai" and settings.openai_api_key:
            self.openai_client = OpenAI(api_key=settings.openai_api_key)
        else:
            self.openai_client = None

    def get_document_count(self) -> int:
        """Get the number of documents in the collection."""
        return self.collection.count()

    def retrieve(self, query: str, top_k: int = 3) -> List[Citation]:
        """
        Retrieve relevant documents for a query.

        Args:
            query: Search query
            top_k: Number of top results to return

        Returns:
            List of Citation objects
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query).tolist()

        # Query ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        # Convert to Citation objects
        citations = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                # Convert distance to similarity score (closer = higher score)
                # ChromaDB uses L2 distance, so we normalize it
                distance = results["distances"][0][i] if results["distances"] else 1.0
                relevance_score = max(0.0, 1.0 - (distance / 2.0))

                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                source = metadata.get("source", f"Document {i+1}")

                citations.append(
                    Citation(
                        source=source,
                        content=doc[:300],  # Truncate for display
                        relevance_score=round(relevance_score, 3)
                    )
                )

        return citations

    def generate_answer(self, query: str, citations: List[Citation]) -> str:
        """
        Generate an answer using the LLM based on retrieved context.

        Args:
            query: User question
            citations: Retrieved relevant documents

        Returns:
            Generated answer
        """
        # Build context from citations
        context = "\n\n".join([
            f"Source: {cite.source}\n{cite.content}"
            for cite in citations
        ])

        # Build prompt
        prompt = f"""Answer the following question based on the provided context.
If the context doesn't contain enough information, say so clearly.
Always cite which sources you used.

Context:
{context}

Question: {query}

Answer:"""

        # Generate response based on provider
        if settings.llm_provider == "openai" and self.openai_client:
            return self._generate_openai(prompt)
        else:
            return self._generate_ollama(prompt)

    def _generate_openai(self, prompt: str) -> str:
        """Generate answer using OpenAI API."""
        try:
            response = self.openai_client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a helpful QA expert assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content or "Unable to generate answer."
        except Exception as e:
            return f"Error generating answer with OpenAI: {str(e)}"

    def _generate_ollama(self, prompt: str) -> str:
        """Generate answer using Ollama local LLM."""
        try:
            response = requests.post(
                f"{settings.ollama_base_url}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 500
                    }
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json().get("response", "Unable to generate answer.")
        except requests.exceptions.ConnectionError:
            return "Error: Unable to connect to Ollama. Please ensure Ollama is running."
        except Exception as e:
            return f"Error generating answer with Ollama: {str(e)}"

    def ask(self, query: str) -> Dict[str, Any]:
        """
        Complete RAG pipeline: retrieve and generate answer.

        Args:
            query: User question

        Returns:
            Dictionary with answer, citations, and metadata
        """
        start_time = time.time()

        # Retrieve relevant documents
        citations = self.retrieve(query)

        # Generate answer
        answer = self.generate_answer(query, citations)

        latency = time.time() - start_time

        return {
            "answer": answer,
            "citations": citations,
            "latency_seconds": round(latency, 3),
            "model_used": settings.openai_model if settings.llm_provider == "openai" else settings.ollama_model
        }


# Global RAG engine instance
rag_engine = RAGEngine()
