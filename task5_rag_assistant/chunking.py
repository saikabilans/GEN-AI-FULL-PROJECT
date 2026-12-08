"""Split loaded documents into overlapping text chunks."""
from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunks(documents, chunk_size=800, chunk_overlap=120):
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = []
    for doc in documents:
        pieces = splitter.split_text(doc["text"])
        for index, piece in enumerate(pieces):
            if piece.strip():
                metadata = dict(doc.get("metadata", {}))
                metadata["chunk_index"] = index
                chunks.append({"text": piece, "metadata": metadata})
    print(f"Created {len(chunks)} chunks.")
    return chunks
