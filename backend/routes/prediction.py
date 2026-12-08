from pathlib import Path
import pandas as pd
from fastapi import APIRouter, HTTPException
from backend.schemas import PredictionRequest

router = APIRouter(prefix="/api", tags=["Predictions"])
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT = PROJECT_ROOT / "data" / "processed"
FILES = {"churn": "customer_features.csv", "revenue": "daily_revenue_features.csv", "segmentation": "customer_segments.csv", "ticket": "ticket_classification.csv"}

@router.post("/predictions")
def get_predictions(request: PredictionRequest):
    kind = request.kind.strip().lower()
    if kind not in FILES:
        raise HTTPException(status_code=400, detail="Use churn, revenue, segmentation or ticket")
    path = OUTPUT / FILES[kind]
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Run the related task first; {path.name} is missing")
    data = pd.read_csv(path).head(20).fillna("")
    return {"status": "success", "kind": kind, "columns": list(data.columns), "sample": data.to_dict(orient="records")}
