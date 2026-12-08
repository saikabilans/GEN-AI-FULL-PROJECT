from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.routes import (health,chat,documents,prediction,search,tickets)

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="FreshMart Business Operations Agent",
    description="Integrated API for FreshMart Tasks 1 to 6",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(prediction.router)
app.include_router(search.router)
app.include_router(tickets.router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "FreshMart Business Operations Agent is running",
        "frontend": "/frontend/",
        "documentation": "/docs"
    }

if FRONTEND_DIR.exists():
    app.mount(
        "/frontend",
        StaticFiles(directory=str(FRONTEND_DIR), html=True),
        name="frontend"
    )


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )

