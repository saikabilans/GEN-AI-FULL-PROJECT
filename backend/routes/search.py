from fastapi import APIRouter
from backend.schemas import SearchRequest
from backend.services.rag_service import search_freshmart_documents

router = APIRouter(prefix="/api", tags=["Search"])

@router.post("/search")
def search_documents(request: SearchRequest):
    return search_freshmart_documents(request.query, request.limit)