import os
import re
from typing import List, Dict, Any

KNOWLEDGE_BASE = [
    {
        "id": "kb-unicef-01",
        "source": "UNICEF Child Online Safety Guidelines",
        "topic": "Online Grooming & Secrecy",
        "content": "Healthy relationships never require a child to keep secrets from their parents. Predators use secrecy requests to isolate children from trusted adults before making harmful demands."
    },
    {
        "id": "kb-ncmec-01",
        "source": "NCMEC (National Center for Missing & Exploited Children)",
        "topic": "Gift Luring & Gaming In-Game Currency",
        "content": "Offering free in-game currency (Robux, V-Bucks, skin codes) or gift cards is a common coercion tactic used to build false obligation and manipulate children."
    },
    {
        "id": "kb-who-01",
        "source": "World Health Organization (WHO)",
        "topic": "Child Mental Health & Screen Time",
        "content": "Children aged 8-14 benefit from balanced screen time limits (under 2 hours of non-educational screen time daily) paired with daily emotional check-ins and open parental dialogue."
    },
    {
        "id": "kb-childline-01",
        "source": "Childline & Cyber Crime Helpline",
        "topic": "Emergency Crisis & Self-Harm Support",
        "content": "If a child shows signs of severe distress or self-harm, immediate non-judgmental support is essential. Access 24/7 crisis hotlines: 988 (US), 112 (EU), or 1098 (India Childline)."
    },
    {
        "id": "kb-cyber-01",
        "source": "Cybersecurity & Infrastructure Security Agency (CISA)",
        "topic": "Scams, Phishing & Fake Giveaways",
        "content": "Online scams targeting youth often involve fake scholarship offers, QR code giveaways, or OTP requests. Never share passwords, OTP codes, or personal addresses."
    },
    {
        "id": "kb-edu-01",
        "source": "UNESCO Digital Literacy & Fake News Guide",
        "topic": "Fake News & Credibility Verification",
        "content": "Verify news claims by cross-referencing official educational sources, checking author credentials, and identifying sensationalist or unsupported emotional claims."
    }
]

class RAGEngine:
    def __init__(self):
        self.docs = KNOWLEDGE_BASE

    def search(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        clean_q = query.lower()
        scored_docs = []

        for doc in self.docs:
            text = f"{doc['topic']} {doc['content']} {doc['source']}".lower()
            words = [w for w in re.findall(r'\w+', clean_q) if len(w) > 2]
            score = 0
            for w in words:
                if w in text:
                    score += 1.5 if w in doc['topic'].lower() else 1.0

            if score > 0:
                scored_docs.append((score, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        results = [doc for _, doc in scored_docs[:top_k]]

        if not results:
            results = [self.docs[0], self.docs[3]]

        return results

    def format_citations(self, docs: List[Dict[str, Any]]) -> str:
        citations = []
        for d in docs:
            citations.append(f"📌 [{d['source']}]: \"{d['topic']} – {d['content'][:110]}...\"")
        return "\n".join(citations)

rag_engine = RAGEngine()

if __name__ == "__main__":
    res = rag_engine.search("how to deal with secret requests from strangers")
    print(f"Found {len(res)} results:")
    for r in res:
        print(f" - {r['source']}: {r['topic']}")
