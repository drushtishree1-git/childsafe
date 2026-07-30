import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional

# Include ml directory in sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from ml.detector import detector
import backend.database as db

app = FastAPI(
    title="ChildSafe AI - Online Grooming Pattern Detector API",
    description="Backend API for real-time grooming detection, risk analysis, parent alerting, and dashboard metrics.",
    version="1.0.0"
)

# Enable CORS for Chrome Extension & Frontend UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database on Startup
@app.on_event("startup")
def startup_event():
    db.init_db()

class ChatAnalysisRequest(BaseModel):
    message: str
    child_id: Optional[str] = "1023"
    sender: Optional[str] = "User A"

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ChildSafe AI Backend"}

@app.post("/api/analyze")
@app.post("/analyze")
def analyze_message(req: ChatAnalysisRequest):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message content cannot be empty.")
    
    # Perform BERT/Pattern analysis
    analysis = detector.analyze(req.message)
    
    # Save into SQLite database
    result = db.log_chat(req.child_id, req.sender, req.message, analysis)
    return result

@app.get("/api/dashboard/stats")
@app.get("/dashboard/stats")
def get_dashboard_stats():
    return db.get_stats()

@app.get("/api/chats")
@app.get("/api/alerts")
@app.get("/dashboard/alerts")
def get_chats(limit: int = 50):
    return db.get_recent_chats(limit)

@app.post("/api/simulate/grooming")
def simulate_grooming():
    sample_text = "Nice! Don't tell your parents we're chatting. I'll send you a special gift."
    analysis = detector.analyze(sample_text)
    result = db.log_chat("1023", "User A", sample_text, analysis)
    return result

@app.post("/api/simulate/safe")
def simulate_safe():
    sample_text = "Hi! What's your favourite game?"
    analysis = detector.analyze(sample_text)
    result = db.log_chat("1023", "User A", sample_text, analysis)
    return result

# Serve Frontend static files directly at root
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
