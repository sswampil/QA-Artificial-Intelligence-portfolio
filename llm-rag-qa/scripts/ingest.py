"""Data ingestion script for loading documents into ChromaDB."""

import os
import sys
from pathlib import Path
from typing import List, Tuple
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


def load_markdown_files(docs_dir: str) -> List[Tuple[str, str]]:
    """
    Load all markdown files from the specified directory.

    Args:
        docs_dir: Path to directory containing markdown files

    Returns:
        List of tuples (filename, content)
    """
    docs = []
    docs_path = Path(docs_dir)

    if not docs_path.exists():
        print(f"Error: Directory {docs_dir} does not exist")
        return docs

    for md_file in docs_path.glob("*.md"):
        try:
            with open(md_file, "r", encoding="utf-8") as f:
                content = f.read()
                docs.append((md_file.name, content))
                print(f"Loaded: {md_file.name} ({len(content)} chars)")
        except Exception as e:
            print(f"Error loading {md_file}: {e}")

    return docs


def chunk_document(content: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split document into overlapping chunks.

    Args:
        content: Document content
        chunk_size: Maximum chunk size in characters
        overlap: Overlap between chunks

    Returns:
        List of text chunks
    """
    chunks = []
    start = 0

    while start < len(content):
        end = start + chunk_size
        chunk = content[start:end]

        # Try to break at sentence boundary
        if end < len(content):
            last_period = chunk.rfind(". ")
            if last_period > chunk_size // 2:  # Only if we're past halfway
                chunk = chunk[:last_period + 1]
                end = start + last_period + 1

        chunks.append(chunk.strip())
        start = end - overlap

    return chunks


def ingest_documents(docs_dir: str = "data/docs") -> None:
    """
    Ingest documents into ChromaDB.

    Args:
        docs_dir: Directory containing markdown files
    """
    print("=" * 60)
    print("Document Ingestion Script")
    print("=" * 60)

    # Initialize embedding model
    print(f"\nLoading embedding model: {settings.embedding_model}")
    embedding_model = SentenceTransformer(settings.embedding_model)

    # Initialize ChromaDB
    print(f"Connecting to ChromaDB at: {settings.chroma_persist_dir}")
    client = chromadb.PersistentClient(
        path=settings.chroma_persist_dir,
        settings=ChromaSettings(anonymized_telemetry=False)
    )

    # Delete existing collection if it exists
    try:
        client.delete_collection(name=settings.chroma_collection_name)
        print(f"Deleted existing collection: {settings.chroma_collection_name}")
    except Exception:
        pass

    # Create new collection
    collection = client.create_collection(
        name=settings.chroma_collection_name,
        metadata={"description": "QA documentation collection"}
    )
    print(f"Created collection: {settings.chroma_collection_name}")

    # Load documents
    print(f"\nLoading documents from: {docs_dir}")
    documents = load_markdown_files(docs_dir)

    if not documents:
        print("No documents found! Please add markdown files to data/docs/")
        return

    print(f"\nFound {len(documents)} documents")

    # Process and ingest documents
    total_chunks = 0
    for filename, content in documents:
        print(f"\nProcessing: {filename}")

        # Chunk the document
        chunks = chunk_document(content)
        print(f"  Created {len(chunks)} chunks")

        # Generate embeddings
        embeddings = embedding_model.encode(chunks).tolist()

        # Prepare metadata
        ids = [f"{filename}_{i}" for i in range(len(chunks))]
        metadatas = [{"source": filename, "chunk_id": i} for i in range(len(chunks))]

        # Add to collection
        collection.add(
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
            ids=ids
        )

        total_chunks += len(chunks)
        print(f"  Ingested {len(chunks)} chunks")

    print("\n" + "=" * 60)
    print(f"Ingestion complete!")
    print(f"  Total documents: {len(documents)}")
    print(f"  Total chunks: {total_chunks}")
    print(f"  Collection: {settings.chroma_collection_name}")
    print("=" * 60)


if __name__ == "__main__":
    # Get docs directory from command line or use default
    docs_dir = sys.argv[1] if len(sys.argv) > 1 else "data/docs"
    ingest_documents(docs_dir)
