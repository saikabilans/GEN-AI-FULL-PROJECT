def search_freshmart_documents(query: str, limit: int = 5):
    try:
        from task5_rag_assistant.embeddings import LocalVectorStore
        store = LocalVectorStore()
        try:
            if hasattr(store, "vector_search"):
                results = store.vector_search(query, limit=limit)
            elif hasattr(store, "search"):
                results = store.search(query, limit=limit)
            else:
                raise AttributeError("Check Task 5: LocalVectorStore needs vector_search() or search().")
            return {"status": "success", "results": results}
        finally:
            if hasattr(store, "close"):
                store.close()
    except Exception as error:
        return {"status": "error", "message": str(error), "results": []}