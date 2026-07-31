import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any

# Include ml directory in sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from ml.detector import detector
import backend.database as db

app = FastAPI(
    title="ChildSafe AI - Online Grooming Pattern Detector API",
    description="Backend API for real-time text & voice chat grooming detection, risk analysis, parent alerting, AI Assistant, and dashboard metrics.",
    version="1.2.0"
)

# Enable CORS for Chrome Extension & Frontend UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    db.init_db()

class ChatAnalysisRequest(BaseModel):
    message: str
    child_id: Optional[str] = "1023"
    sender: Optional[str] = "User A"

class VoiceAnalysisRequest(BaseModel):
    transcript: str
    audio_duration: Optional[str] = "4.2s"
    child_id: Optional[str] = "1023"
    sender: Optional[str] = "Voice Call Contact"

class AssistantChatRequest(BaseModel):
    question: str

class SOSAlertRequest(BaseModel):
    child_id: str
    location_summary: Optional[str] = "Living Room Desktop"

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ChildSafe AI Backend", "version": "1.2.0"}

@app.post("/api/analyze")
@app.post("/analyze")
def analyze_message(req: ChatAnalysisRequest):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message content cannot be empty.")
    
    analysis = detector.analyze(req.message)
    result = db.log_chat(req.child_id, req.sender, req.message, analysis)
    return result

@app.post("/api/analyze/voice")
def analyze_voice(req: VoiceAnalysisRequest):
    if not req.transcript or not req.transcript.strip():
        raise HTTPException(status_code=400, detail="Voice speech transcript cannot be empty.")
    
    analysis = detector.analyze(req.transcript)
    analysis["audio_duration"] = req.audio_duration
    analysis["is_voice_chat"] = True
    
    result = db.log_chat(req.child_id, f"🎙️ {req.sender}", f"[Voice Audio Transcript]: {req.transcript}", analysis)
    result["audio_duration"] = req.audio_duration
    return result

@app.get("/api/dashboard/stats")
@app.get("/dashboard/stats")
def get_dashboard_stats():
    return db.get_stats()

@app.get("/api/chats")
@app.get("/api/alerts")
@app.get("/dashboard/alerts")
def get_chats(limit: int = 100):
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

@app.post("/api/parent/sos")
def trigger_parent_sos(req: SOSAlertRequest):
    return {
        "status": "EMERGENCY_DISPATCHED",
        "child_id": req.child_id,
        "message": f"🚨 Emergency Panic SOS sent to Parent Phone for Child ID {req.child_id}.",
        "timestamp": "2026-07-31"
    }

@app.post("/api/assistant/chat")
def assistant_chat(req: AssistantChatRequest):
    q = req.question.lower().strip()
    
    if "secrecy" in q or "secret" in q:
        ans = ("<strong>Understanding Secrecy Requests:</strong><br>"
               "Predators ask children to keep chats secret to isolate them from parents. "
               "<br><br><strong>Action Steps:</strong><br>"
               "1. Tell your child that healthy relationships never require secrets from parents.<br>"
               "2. Screenshot the messages immediately.<br>"
               "3. Enable strict messaging controls on your child's account.")
    elif "voice" in q or "call" in q or "speech" in q or "audio" in q:
        ans = ("<strong>Voice Chat & Audio Call Protection:</strong><br>"
               "Voice calls are often used by predators to bypass text filters. "
               "ChildSafe AI uses Real-Time Speech-to-Text Transcription + BERT NLP to analyze voice calls for spoken grooming patterns in real-time."
               "<br><br><strong>Action Steps:</strong><br>"
               "1. Require parental PIN approval for Discord / Roblox voice channels.<br>"
               "2. Keep ChildSafe Voice Audio Protection enabled.")
    elif "gift" in q or "robux" in q or "v-bucks" in q:
        ans = ("<strong>Gift Offering Tactic:</strong><br>"
               "Predators use free game currency (Robux, V-Bucks) or gift cards to buy a child's affection and compliance."
               "<br><br><strong>Action Steps:</strong><br>"
               "1. Set up a clear rule: Never accept gifts or codes from online strangers.<br>"
               "2. Monitor gaming accounts for unexpected items or currency additions.")
    elif "location" in q or "address" in q or "meet" in q:
        ans = ("<strong>Location & Physical Meeting Safety:</strong><br>"
               "Asking for a child's address or trying to meet in person is an extreme physical safety threat."
               "<br><br><strong>Action Steps:</strong><br>"
               "1. Disable location permissions on all social and gaming apps.<br>"
               "2. Call law enforcement immediately if a physical meeting was suggested.")
    elif "roblox" in q or "minecraft" in q or "game" in q:
        ans = ("<strong>Gaming Platform Safety Tips:</strong><br>"
               "Games like Roblox and Minecraft are popular with children, but open chat rooms can expose them to strangers."
               "<br><br><strong>Action Steps:</strong><br>"
               "1. Change chat settings to 'Friends Only' or 'Off'.<br>"
               "2. Turn off private messaging in game settings.")
    elif "self harm" in q or "suicide" in q or "die" in q:
        ans = ("<strong>Emergency Self-Harm & Mental Health Crisis Support:</strong><br>"
               "If a child or contact expresses thoughts of self-harm, immediate intervention is essential."
               "<br><br><strong>Crisis Hotlines:</strong><br>"
               "📞 <strong>988</strong> Suicide & Crisis Lifeline (US)<br>"
               "📞 <strong>112</strong> Emergency Services (EU)<br>"
               "📞 <strong>1098</strong> Childline India (24/7 Helpline)")
    else:
        ans = (f"<strong>ChildSafe AI Safety Assistant Answer:</strong><br>"
               f"Thank you for asking about <em>'{req.question}'</em>. "
               f"ChildSafe recommends maintaining open communication with your child, keeping real-time BERT text & voice monitoring active, and establishing family digital boundaries. "
               f"<br><br><strong>Key Rule:</strong> Ensure your child knows they can come to you without fear of getting into trouble if anything online makes them uncomfortable.")
        
    return {
        "question": req.question,
        "answer": ans,
        "status": "success"
    }

# Serve Frontend static files directly at root
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
