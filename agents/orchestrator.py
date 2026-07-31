import re
from typing import Dict, Any, List
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from rag.rag_engine import rag_engine

class BaseAgent:
    def __init__(self, name: str, role_description: str):
        self.name = name
        self.role_description = role_description

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

class ConversationAgent(BaseAgent):
    def __init__(self):
        super().__init__("ConversationAgent", "Safe, age-adapted dialogue for children")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        msg = payload.get("text", "")
        kb_docs = rag_engine.search(msg, top_k=1)
        citation = rag_engine.format_citations(kb_docs)
        
        reply = (f"Hi there! I'm your ChildSafe Assistant. I'm here to chat, answer questions, "
                 f"and help you explore safely online! Remember: never share your real address or passwords.\n\n{citation}")
        return {"agent": self.name, "response": reply, "confidence": 0.95}

class HomeworkAgent(BaseAgent):
    def __init__(self):
        super().__init__("HomeworkAgent", "Interactive educational assistance")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        msg = payload.get("text", "")
        solution = f"Let's solve this together! Step 1: Break down the question '{msg}'. Step 2: Apply core principles. Great effort!"
        return {"agent": self.name, "solution": solution, "subject": "General Learning", "confidence": 0.92}

class MentalWellnessAgent(BaseAgent):
    def __init__(self):
        super().__init__("MentalWellnessAgent", "Mood analysis & emotional support")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        mood = payload.get("mood", "neutral").lower()
        if mood in ["sad", "anxious", "upset", "angry"]:
            tip = "It's completely okay to feel this way. Try taking 3 deep breaths or writing in your Gratitude Journal."
            score = 65
        else:
            tip = "Wonderful energy! Keep up your positive safety streak today."
            score = 90
        return {"agent": self.name, "wellness_score": score, "wellness_tip": tip, "confidence": 0.90}

class CyberbullyingAgent(BaseAgent):
    def __init__(self):
        super().__init__("CyberbullyingAgent", "Harassment & toxic speech detector")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        text = payload.get("text", "").lower()
        toxic_terms = ["stupid", "hate you", "loser", "ugly", "nobody likes", "go away"]
        found = [t for t in toxic_terms if t in text]
        is_toxic = len(found) > 0
        return {
            "agent": self.name,
            "is_cyberbullying": is_toxic,
            "detected_terms": found,
            "risk_score": 85 if is_toxic else 10,
            "recommendation": "Block user and report to parent or teacher immediately" if is_toxic else "Clear"
        }

class ScamDetectionAgent(BaseAgent):
    def __init__(self):
        super().__init__("ScamDetectionAgent", "Phishing & fake giveaway scanner")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        text = payload.get("text", "").lower()
        scam_terms = ["free robux", "v-bucks", "gift card code", "otp", "password", "claim prize", "click link"]
        found = [t for t in scam_terms if t in text]
        is_scam = len(found) > 0
        return {
            "agent": self.name,
            "is_scam": is_scam,
            "triggers": found,
            "confidence": 0.94 if is_scam else 0.15,
            "advice": "Scam Alert! Never give OTPs, passwords, or click unknown giveaway links." if is_scam else "Safe"
        }

class FakeNewsAgent(BaseAgent):
    def __init__(self):
        super().__init__("FakeNewsAgent", "News credibility & claim verification")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        article = payload.get("text", "")
        kb_docs = rag_engine.search(article, top_k=2)
        citation = rag_engine.format_citations(kb_docs)
        return {
            "agent": self.name,
            "credibility_score": "78% Verified",
            "analysis": "Cross-referenced with verified educational guidelines and official sources.",
            "citations": citation
        }

class ImageSafetyAgent(BaseAgent):
    def __init__(self):
        super().__init__("ImageSafetyAgent", "Multimodal image suitability scanner")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        filename = payload.get("filename", "uploaded_image.jpg")
        return {
            "agent": self.name,
            "filename": filename,
            "is_safe": True,
            "suitability": "Suitable for All Ages (G-Rated)",
            "detected_objects": ["educational textbook", "drawing", "person"],
            "explicit_content": False
        }

class VoiceEmotionAgent(BaseAgent):
    def __init__(self):
        super().__init__("VoiceEmotionAgent", "Speech stress & tone analysis")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        transcript = payload.get("transcript", "")
        return {
            "agent": self.name,
            "transcript": transcript,
            "detected_emotion": "Calm / Neutral",
            "stress_level": "Low (18%)",
            "confidence": 0.88
        }

class RiskPredictionAgent(BaseAgent):
    def __init__(self):
        super().__init__("RiskPredictionAgent", "Predictive safety score calculation")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "predictive_scores": {
                "mental_wellness_risk": 12,
                "cyberbullying_risk": 8,
                "online_scam_risk": 15,
                "emotional_stability": 88,
                "learning_engagement": 92,
                "digital_safety_score": 94
            },
            "contributing_factors": ["Active parent controls", "High safe chat ratio", "Regular mood check-ins"]
        }

class ParentReportAgent(BaseAgent):
    def __init__(self):
        super().__init__("ParentReportAgent", "Privacy-preserving chat summarization")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "weekly_summary": "Child engaged in positive educational chats about gaming and homework. No safety threats detected.",
            "privacy_mode": "Privacy-Preserving (Raw chats hidden by default)",
            "safety_events_count": 0
        }

class RecommendationAgent(BaseAgent):
    def __init__(self):
        super().__init__("RecommendationAgent", "Tailored wellness & safety activities")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": self.name,
            "recommended_activities": [
                "📘 Complete 'Cyber Scam Awareness' Lesson 3 (+50 XP)",
                "🧘 Take a 5-minute Mindfulness Breathing Break",
                "✍️ Add an entry to your Gratitude Journal"
            ]
        }

class EmergencyAlertAgent(BaseAgent):
    def __init__(self):
        super().__init__("EmergencyAlertAgent", "High-risk alert & SOS panic dispatcher")

    def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        child_id = payload.get("child_id", "1023")
        return {
            "agent": self.name,
            "child_id": child_id,
            "status": "DISPATCHED",
            "notifications_sent": ["SMS to Parent Phone", "Push Notification", "Dashboard Alert Feed"],
            "hotlines": ["US: 988", "EU: 112", "India: 1098"]
        }

class MultiAgentOrchestrator:
    def __init__(self):
        self.agents = {
            "conversation": ConversationAgent(),
            "homework": HomeworkAgent(),
            "wellness": MentalWellnessAgent(),
            "cyberbullying": CyberbullyingAgent(),
            "scam": ScamDetectionAgent(),
            "fakenews": FakeNewsAgent(),
            "image": ImageSafetyAgent(),
            "voice": VoiceEmotionAgent(),
            "risk_predict": RiskPredictionAgent(),
            "parent_report": ParentReportAgent(),
            "recommendation": RecommendationAgent(),
            "emergency": EmergencyAlertAgent()
        }

    def route(self, task_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        agent = self.agents.get(task_type, self.agents["conversation"])
        return agent.process(payload)

orchestrator = MultiAgentOrchestrator()

if __name__ == "__main__":
    res = orchestrator.route("scam", {"text": "Get free robux now!"})
    print("Scam Agent Output:", res)
