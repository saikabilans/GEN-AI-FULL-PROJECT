"""Load, chunk, embed, and index all supported project documents into Docker Qdrant."""
from .document_loader import load_all_documents
from .chunking import create_chunks
from .embeddings import LocalVectorStore

def main():
    documents = load_all_documents()
    if not documents:
        raise SystemExit("No documents found. Add files under documents/ or data/raw/.")
    chunks = create_chunks(documents, chunk_size=800, chunk_overlap=120)
    store = LocalVectorStore()
    try:
        store.index_chunks(chunks, recreate=True)
    finally:
        store.close()

if __name__ == "__main__":
    main()
