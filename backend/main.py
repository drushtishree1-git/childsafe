import os
import sys
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from ml.detector import detector
from agents.orchestrator import orchestrator
from rag.rag_engine import rag_engine
import backend.database as db
import backend.auth as auth

app = FastAPI(
    title="ChildSafe AI – Full-Stack Enterprise Platform API",
    description="Intelligent Child Safety Ecosystem: Multi-Agent AI Orchestration, RAG Knowledge Base, Predictive Safety Analytics, and 5-Role Secure Dashboards.",
    version="2.0.0"
)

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

# --- Request Models ---
class LoginRequest(BaseModel):
    email: str
    password: str

class ChatAnalysisRequest(BaseModel):
    message: str
    child_id: Optional[str] = "1023"
    sender: Optional[str] = "User A"

class VoiceAnalysisRequest(BaseModel):
    transcript: str
    audio_duration: Optional[str] = "4.2s"
    child_id: Optional[str] = "1023"
    sender: Optional[str] = "Voice Call Contact"

class AgentRequest(BaseModel):
    task_type: str
    payload: Dict[str, Any]

class RAGSearchRequest(BaseModel):
    query: str

class MoodRequest(BaseModel):
    child_id: str
    mood: str
    note: Optional[str] = ""

class SOSAlertRequest(BaseModel):
    child_id: str
    location_summary: Optional[str] = "Living Room Desktop"

# --- Endpoints ---

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "ChildSafe AI Enterprise Engine",
        "version": "2.0.0",
        "features": ["12 LangGraph Agents", "RAG Pipeline", "JWT RBAC Auth", "5 Role Dashboards"]
    }

# 1. Authentication
@app.post("/api/auth/login")
def login(req: LoginRequest):
    user_role = "parent"
    name = "Parent Admin"
    
    if "child" in req.email:
        user_role = "child"
        name = "Alex"
    elif "teacher" in req.email:
        user_role = "teacher"
        name = "Ms. Davis"
    elif "counselor" in req.email:
        user_role = "counselor"
        name = "Dr. Vance"
    elif "admin" in req.email:
        user_role = "admin"
        name = "System Admin"

    token = auth.create_access_token("1023", user_role, name)
    db.log_audit(name, "USER_LOGIN", f"User logged in with role {user_role}")
    return {
        "token": token,
        "user": {"id": "1023", "name": name, "role": user_role, "email": req.email}
    }

# 2. Main Chat Analysis
@app.post("/api/analyze")
@app.post("/analyze")
def analyze_message(req: ChatAnalysisRequest):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message content cannot be empty.")
    
    analysis = detector.analyze(req.message)
    result = db.log_chat(req.child_id, req.sender, req.message, analysis)
    
    if analysis["risk_level"] == "HIGH":
        db.log_audit("AI_DETECTOR", "HIGH_RISK_ALERT", f"High risk detected for child {req.child_id}")
        orchestrator.route("emergency", {"child_id": req.child_id})
        
    return result

# 3. Voice Chat Analysis
@app.post("/api/analyze/voice")
def analyze_voice(req: VoiceAnalysisRequest):
    if not req.transcript or not req.transcript.strip():
        raise HTTPException(status_code=400, detail="Voice transcript cannot be empty.")
    
    analysis = detector.analyze(req.transcript)
    analysis["audio_duration"] = req.audio_duration
    analysis["is_voice_chat"] = True
    
    result = db.log_chat(req.child_id, f"🎙️ {req.sender}", f"[Voice Transcript]: {req.transcript}", analysis)
    result["audio_duration"] = req.audio_duration
    return result

# 4. LangGraph Multi-Agent Orchestrator
@app.post("/api/agents/dispatch")
def dispatch_agent(req: AgentRequest):
    result = orchestrator.route(req.task_type, req.payload)
    return {"status": "success", "task_type": req.task_type, "result": result}

# 5. RAG Knowledge Pipeline Search
@app.post("/api/rag/search")
def search_rag(req: RAGSearchRequest):
    docs = rag_engine.search(req.query)
    citations = rag_engine.format_citations(docs)
    return {"query": req.query, "documents": docs, "formatted_citations": citations}

# 6. Child Mood Journaling
@app.post("/api/child/mood")
def record_mood(req: MoodRequest):
    res = db.log_mood(req.child_id, req.mood, req.note)
    wellness_res = orchestrator.route("wellness", {"mood": req.mood})
    return {"record": res, "ai_wellness": wellness_res}

# 7. Role-Based Dashboards APIs

@app.get("/api/dashboard/stats")
@app.get("/dashboard/stats")
def get_dashboard_stats():
    return db.get_stats()

@app.get("/api/dashboard/teacher")
def get_teacher_dashboard():
    return {
        "classroom_name": "Grade 6 - Section A",
        "total_students": 28,
        "engagement_score": "92%",
        "aggregated_wellness": "High (88%)",
        "flagged_incidents": 1,
        "ai_recommendations": [
            "Conduct a 15-min digital literacy session on online password safety.",
            "Encourage group participation in the Weekly Safety Challenge."
        ]
    }

@app.get("/api/dashboard/counselor")
def get_counselor_dashboard():
    queue = db.get_counselor_queue()
    return {
        "high_risk_queue_count": len(queue),
        "queue_items": queue,
        "intervention_status": "Active Review",
        "ai_risk_summary": "Child ID 1023 triggered High Risk (96%) Secrecy & Gift Luring pattern."
    }

@app.get("/api/dashboard/admin")
def get_admin_dashboard():
    stats = db.get_stats()
    audit_logs = db.get_audit_logs()
    return {
        "system_stats": stats,
        "ai_model": "BERT + 12 LangGraph Agents",
        "active_users": 5,
        "audit_logs": audit_logs,
        "api_health": "100% Operational"
    }

@app.get("/api/chats")
@app.get("/api/alerts")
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
    res = orchestrator.route("emergency", {"child_id": req.child_id})
    db.log_audit("PARENT", "EMERGENCY_SOS_DISPATCH", f"SOS triggered for child {req.child_id}")
    return res

# Static files
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
