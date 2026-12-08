from pathlib import Path
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api", tags=["Tickets"])
PROJECT_ROOT = Path(__file__).resolve().parents[2]
TICKET_FILE = PROJECT_ROOT / "data" / "processed" / "ticket_classification.csv"

@router.get("/tickets")
def list_tickets(limit: int = 20):
    if not 1 <= limit <= 100:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 100")
    if not TICKET_FILE.exists():
        raise HTTPException(status_code=404, detail="Run Task 3 ticket classification first")
    data = pd.read_csv(TICKET_FILE).head(limit).fillna("")
    return {"total_returned": len(data), "tickets": data.to_dict(orient="records")}