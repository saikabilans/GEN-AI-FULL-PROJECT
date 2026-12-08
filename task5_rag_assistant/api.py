import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from .retrieval import HybridRetriever
from .chat import answer_question, stream_answer

router = APIRouter(prefix="/rag", tags=["Task 5 - Hybrid RAG"])

class SearchRequest(BaseModel):
    query: str = Field(min_length=2)
    top_k: int = Field(default=5, ge=1, le=20)

class ChatRequest(BaseModel):
    question: str = Field(min_length=2)
    top_k: int = Field(default=5, ge=1, le=20)

@router.post("/search")
def rag_search(request: SearchRequest):
    retriever = None
    try:
        retriever = HybridRetriever()
        results = retriever.search(request.query, top_k=request.top_k)
        return {"query": request.query, "count": len(results), "results": results}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"RAG search failed: {exc}")
    finally:
        if retriever:
            retriever.close()

@router.post("/chat")
def rag_chat(request: ChatRequest):
    retriever = None
    try:
        retriever = HybridRetriever()
        results = retriever.search(request.question, top_k=request.top_k)
        return {
            "question": request.question,
            "answer": answer_question(request.question, results),
            "sources": [item.get("metadata", {}) for item in results]
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"RAG chat failed: {exc}")
    finally:
        if retriever:
            retriever.close()

@router.post("/chat/stream")
def rag_chat_stream(request: ChatRequest):
    def generate():
        retriever = None
        try:
            retriever = HybridRetriever()
            results = retriever.search(request.question, top_k=request.top_k)
            for token in stream_answer(request.question, results):
                yield f"data: {json.dumps({'token': token}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"
        finally:
            if retriever:
                retriever.close()
    return StreamingResponse(generate(), media_type="text/event-stream")
