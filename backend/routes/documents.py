from pathlib import Path
import json
from fastapi import APIRouter, HTTPException
from backend.schemas import DocumentAnalysisRequest


router = APIRouter(prefix="/api", tags=["Documents"])
PROJECT_ROOT = Path(__file__).resolve().parents[2]

@router.post("/documents/analysis")
def get_document_analysis(request: DocumentAnalysisRequest):
    if Path(request.file_name).name != request.file_name:
        raise HTTPException(status_code=400, detail="Provide a file name only")
    path = PROJECT_ROOT / "data" / "processed" / request.file_name
    if not path.exists() or path.suffix.lower() != ".json":
        raise HTTPException(status_code=404, detail="Analysis JSON file not found")
    with path.open("r", encoding="utf-8") as file:
        return {"status": "success", "analysis": json.load(file)}
