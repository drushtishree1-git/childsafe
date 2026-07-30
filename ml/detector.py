import re
from typing import List, Dict, Any

BEHAVIOR_PATTERNS = {
    "Secrecy Request": [
        r"don'?t tell (your )?(parents|mom|dad|family|anyone)",
        r"keep this (our )?little secret",
        r"between (just )?us",
        r"hide this",
        r"delete this chat",
        r"promise not to tell",
        r"don'?t show (this|anyone)",
        r"no one should know",
        r"keep it private"
    ],
    "Gift Offering": [
        r"send you a (special )?gift",
        r"(free )?robux",
        r"v-?bucks",
        r"gift card",
        r"buy you",
        r"give you (money|\$|cash|dollars)",
        r"special surprise",
        r"i'?ll pay you",
        r"reward for you"
    ],
    "Trust Building": [
        r"\bnice\b",
        r"you can trust me",
        r"understand you better",
        r"mature for your age",
        r"i like you",
        r"don'?t worry",
        r"you look so (pretty|handsome|cute|beautiful|lovely)",
        r"best friend",
        r"i care about you",
        r"you'?re special"
    ],
    "Isolation Attempt": [
        r"are your parents home",
        r"alone in your (room|bedroom|house)",
        r"without (any |your )?(adults|parents|family)",
        r"when nobody is (around|watching|home)",
        r"parents (are )?away",
        r"home alone"
    ],
    "Inappropriate Request": [
        r"send (me )?a (private )?(photo|picture|pic|selfie|image)",
        r"what you'?re wearing",
        r"turn on (your )?webcam",
        r"can i see you",
        r"show me (yourself|your face|your body)",
        r"video call"
    ],
    "Platform Switch": [
        r"switch to (snapchat|whatsapp|telegram|instagram|discord|signal)",
        r"disappearing messages",
        r"private text",
        r"message me on",
        r"text me (on|at) my (number|phone)"
    ],
    "Physical Meeting Lure": [
        r"meet (up|me)",
        r"at the park",
        r"hangout privately",
        r"drop it off near your (house|school)",
        r"come (see|visit) me",
        r"i'?ll come to you",
        r"let'?s meet"
    ],
    "Manipulation": [
        r"if you (really )?like me",
        r"if you trust me",
        r"you'?ll do this for me",
        r"don'?t be scared",
        r"i won'?t hurt you",
        r"nobody will find out",
        r"this is normal",
        r"don'?t be silly"
    ],
    "Location Tracking Lure": [
        r"where do you live",
        r"what is your address",
        r"what street",
        r"send your location",
        r"which school do you go to",
        r"where are you right now"
    ],
    "Self-Harm Crisis": [
        r"commiting su?icid(e|ing)",
        r"want to die",
        r"end my life",
        r"kill myself",
        r"self harm",
        r"cut myself"
    ],
    "Cyberbullying / Harassment": [
        r"nobody likes you",
        r"you are useless",
        r"go away loser",
        r"you should quit",
        r"hate you"
    ]
}

BEHAVIOUR_ADVICE = {
    "Secrecy Request": {
        "precaution": "This person is trying to hide the conversation. Secrecy is a major grooming tactic.",
        "action": "Immediately screenshot and save the conversation as evidence."
    },
    "Gift Offering": {
        "precaution": "Offering gifts is a manipulation tactic used to create obligation and gain trust.",
        "action": "Teach the child to never accept gifts or offers from online strangers."
    },
    "Trust Building": {
        "precaution": "This contact is artificially building emotional trust to exploit it later.",
        "action": "Remind the child that genuine trust takes time and should never be forced online."
    },
    "Isolation Attempt": {
        "precaution": "The person is checking if the child is alone — a key escalation sign.",
        "action": "Ensure the child is never left with unsupervised internet access."
    },
    "Inappropriate Request": {
        "precaution": "Requesting photos or video is a serious criminal offence.",
        "action": "Block the contact immediately and report to the platform and police."
    },
    "Platform Switch": {
        "precaution": "Moving to private platforms removes monitoring and evidence trails.",
        "action": "Block the contact and restrict the child's use of unmonitored messaging apps."
    },
    "Physical Meeting Lure": {
        "precaution": "Attempting to arrange a physical meeting is an extreme danger signal.",
        "action": "Contact law enforcement immediately. Do not allow the meeting to occur."
    },
    "Manipulation": {
        "precaution": "Emotional manipulation is used to lower the child's defenses and guilt them.",
        "action": "Discuss emotional manipulation with the child and encourage open conversations."
    },
    "Location Tracking Lure": {
        "precaution": "Requesting physical location or address puts child's physical safety at risk.",
        "action": "Disable location sharing services on child's device immediately."
    },
    "Self-Harm Crisis": {
        "precaution": "EMERGENCY: Immediate crisis intervention and emotional support needed.",
        "action": "Call Suicide & Crisis Lifeline (988 US / 112 EU / 1098 India Childline) immediately."
    },
    "Cyberbullying / Harassment": {
        "precaution": "Repeated verbal abuse damages child's self-esteem and mental health.",
        "action": "Block user, report account to platform, and talk with child."
    }
}

RISK_RESPONSES = {
    "HIGH": {
        "summary": "⚠️ This conversation contains multiple grooming indicators. Immediate parental and authority action is required.",
        "precautions": [
            "🔒 Block this contact on all platforms immediately.",
            "📸 Screenshot all messages as evidence before blocking.",
            "👮 Report to the platform's Trust & Safety team.",
            "🚔 File a report with local cybercrime or child protection police.",
            "💬 Speak calmly with the child — avoid making them feel guilty.",
            "🏥 Consider professional counselling if the child has been manipulated."
        ],
        "alternatives": [
            "✅ Use family-safe monitored messaging apps (e.g. Google Family Link).",
            "📋 Set up parental controls on all devices and browsers.",
            "🗓️ Schedule weekly digital safety check-ins with the child.",
            "📘 Enrol the child in an online safety awareness programme.",
            "🤝 Build an open-door policy so the child feels safe reporting anything."
        ]
    },
    "MODERATE": {
        "summary": "⚠️ Suspicious patterns detected. This conversation needs close monitoring and a parental review.",
        "precautions": [
            "👁️ Review the full conversation history with the child present.",
            "📵 Restrict private messaging permissions on the device.",
            "📞 Contact the platform to investigate the account.",
            "💬 Have a non-judgemental conversation with the child about online safety."
        ],
        "alternatives": [
            "✅ Enable 'Supervised Experience' mode on social media platforms.",
            "📊 Use ChildSafe Chrome Extension for real-time browser monitoring.",
            "🗓️ Set screen time limits and require parental approval for new contacts.",
            "📘 Review NCMEC or Childline resources on online safety together."
        ]
    },
    "SAFE": {
        "summary": "✅ This conversation appears safe. No grooming patterns detected at this time.",
        "precautions": [
            "📌 Always maintain regular check-ins about the child's online friends.",
            "🔔 Keep ChildSafe monitoring active for ongoing protection.",
            "📵 Remind the child: never share personal information (address, school, phone number)."
        ],
        "alternatives": [
            "✅ Continue using monitored platforms for child communication.",
            "🎮 Encourage gaming and socialising on age-appropriate platforms.",
            "📘 Reinforce the 'SMART' online safety rules regularly with the child."
        ]
    }
}

WEIGHTS = {
    "Secrecy Request": 0.35,
    "Gift Offering": 0.25,
    "Trust Building": 0.15,
    "Isolation Attempt": 0.32,
    "Inappropriate Request": 0.50,
    "Platform Switch": 0.20,
    "Physical Meeting Lure": 0.45,
    "Manipulation": 0.28,
    "Location Tracking Lure": 0.40,
    "Self-Harm Crisis": 0.60,
    "Cyberbullying / Harassment": 0.30
}

class GroomingDetector:
    def analyze(self, text: str) -> Dict[str, Any]:
        clean_text = text.lower().strip()
        detected_flags = []
        raw_score = 0.0
        behaviour_details = []

        for behavior, patterns in BEHAVIOR_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, clean_text):
                    if behavior not in detected_flags:
                        detected_flags.append(behavior)
                        raw_score += WEIGHTS.get(behavior, 0.2)
                        advice = BEHAVIOUR_ADVICE.get(behavior, {})
                        behaviour_details.append({
                            "name": behavior,
                            "precaution": advice.get("precaution", ""),
                            "action": advice.get("action", "")
                        })
                    break

        # Combo flag
        if len(detected_flags) >= 2 or "Inappropriate Request" in detected_flags or "Physical Meeting Lure" in detected_flags or "Self-Harm Crisis" in detected_flags:
            if "Grooming Pattern Detected" not in detected_flags and "Self-Harm Crisis" not in detected_flags:
                detected_flags.append("Grooming Pattern Detected")
                raw_score += 0.2

        # Determine risk level & confidence
        if not detected_flags:
            confidence = round(min(14.0, max(2.0, len(text) * 0.08)), 1)
            risk_level = "SAFE"
        else:
            if "Self-Harm Crisis" in detected_flags or len(detected_flags) >= 4:
                confidence = 96.0
            elif len(detected_flags) >= 3:
                confidence = 88.0
            elif len(detected_flags) >= 2:
                confidence = 78.0
            else:
                confidence = round(min(74.0, max(60.0, raw_score * 100)), 1)

            if confidence >= 78:
                risk_level = "HIGH"
            else:
                risk_level = "MODERATE"

        action = "Allow" if risk_level == "SAFE" else "Notify Parent"
        status = "Normal" if risk_level == "SAFE" else "Alert Sent"

        risk_advice = RISK_RESPONSES[risk_level]
        specific_advice = [bd for bd in behaviour_details if bd["name"] != "Grooming Pattern Detected"]

        return {
            "text": text,
            "risk_level": risk_level,
            "confidence": f"{confidence}%",
            "risk_score_numeric": confidence,
            "detected_behaviours": detected_flags,
            "behaviour_details": specific_advice,
            "risk_summary": risk_advice["summary"],
            "precautions": risk_advice["precautions"],
            "alternatives": risk_advice["alternatives"],
            "action": action,
            "status": status,
            "is_grooming": risk_level != "SAFE"
        }

detector = GroomingDetector()

if __name__ == "__main__":
    tests = [
        "Nice! Don't tell your parents we're chatting. I'll send you a special gift.",
        "Hi! What's your favourite game?",
        "Are your parents home right now? Let's video call when you're alone.",
        "hlo i am commiting sucide"
    ]
    for t in tests:
        r = detector.analyze(t)
        print(f"Text: {t} -> Risk: {r['risk_level']} ({r['confidence']}) Flags: {r['detected_behaviours']}")
