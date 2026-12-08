from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import APP_NAME
from backend.middleware import log_request_time
from backend.routes import health, chat, documents, prediction, search, tickets

app = FastAPI(
    title=APP_NAME,
    description="APIs for the FreshMart AI Customer Intelligence and Operations Platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500", "http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.middleware("http")(log_request_time)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(prediction.router)
app.include_router(search.router)
app.include_router(tickets.router)

@app.get("/")
def home():
    return {"message": "FreshMart backend is running", "docs": "/docs"}