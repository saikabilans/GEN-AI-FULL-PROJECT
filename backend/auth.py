from fastapi import Header, HTTPException
from backend.config import API_KEY

def verify_api_key(x_api_key: str = Header(default="")):
    """Check the key only when API_KEY is configured in .env."""
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return True