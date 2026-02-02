from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import os

from utils.openai_client import detect_ai, humanize_text

app = FastAPI(
    title="AI Authenticator",
    description="AI text detection and humanization - check if text is AI-written or make it undetectable",
    version="1.0.0"
)

class TextRequest(BaseModel):
    text: str
    level: Optional[str] = "moderate"  # subtle, moderate, aggressive (for humanize)

class DetectResponse(BaseModel):
    ai_probability: float
    confidence: str
    likely_model: str
    explanation: str

class HumanizeResponse(BaseModel):
    humanized_text: str
    readability_score: int
    changes_made: int

@app.get("/")
async def root():
    return {
        "service": "AI Authenticator",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "detect": "POST /detect - Check if AI written ($0.02)",
            "humanize": "POST /humanize - Make undetectable ($0.05)",
            "health": "GET /health"
        }
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "ai-authenticator"}

@app.post("/detect", response_model=DetectResponse)
async def detect(request: TextRequest):
    """Detect if text was AI-generated - $0.02/call"""
    try:
        result = detect_ai(request.text)
        return DetectResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/humanize", response_model=HumanizeResponse)
async def humanize(request: TextRequest):
    """Humanize AI text to bypass detectors - $0.05/call"""
    try:
        result = humanize_text(request.text, request.level)
        return HumanizeResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
