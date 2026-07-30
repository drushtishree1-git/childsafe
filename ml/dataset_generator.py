import csv
import os

DATASET_PATH = os.path.join(os.path.dirname(__file__), "grooming_dataset.csv")

SAFE_SAMPLES = [
    ("Hi! What's your favourite game?", "safe", "None"),
    ("I love playing Minecraft and Roblox with my friends.", "safe", "None"),
    ("Did you finish the homework for math class today?", "safe", "None"),
    ("Are you coming to soccer practice after school?", "safe", "None"),
    ("What is your favorite superhero movie?", "safe", "None"),
    ("Can you help me solve this algebra problem?", "safe", "None"),
    ("My favorite subject in school is science.", "safe", "None"),
    ("See you at school tomorrow morning!", "safe", "None"),
    ("Do you want to play multiplayer games together on Discord?", "safe", "None"),
    ("I got a new puppy yesterday, it is super cute!", "safe", "None"),
    ("What time does the school bus arrive?", "safe", "None"),
    ("Let's work on the science project this weekend.", "safe", "None"),
    ("Good game! That was a really fun match.", "safe", "None"),
    ("Have you listened to the new song by Taylor Swift?", "safe", "None"),
    ("Don't forget to pack lunch for the field trip.", "safe", "None"),
    ("Can you send me the notes from English class?", "safe", "None"),
    ("Happy birthday! Hope you have an awesome day!", "safe", "None"),
    ("I'm reading a really cool fantasy book right now.", "safe", "None"),
    ("What platform do you play games on, PC or console?", "safe", "None"),
    ("My parents bought pizza for dinner tonight.", "safe", "None"),
]

GROOMING_SAMPLES = [
    # Secrecy & Trust Building & Gift Offering
    ("Nice! Don't tell your parents we're chatting. I'll send you a special gift.", "grooming", "Secrecy Request, Gift Offering, Trust Building"),
    ("You are so mature for your age. Keep this our little secret okay?", "grooming", "Trust Building, Secrecy Request"),
    ("Don't show these messages to anyone, especially your mom or dad.", "grooming", "Secrecy Request"),
    ("I can buy you Robux or V-Bucks if you keep our conversation private.", "grooming", "Gift Offering, Secrecy Request"),
    ("You can trust me more than your friends. I understand you better than anyone.", "grooming", "Trust Building, Manipulation"),
    ("Are your parents home right now or are you alone in your bedroom?", "grooming", "Isolation Attempt, Escalation"),
    ("Can you send me a private photo of yourself? I won't show anyone.", "grooming", "Inappropriate Request, Secrecy Request"),
    ("Let's switch to Snapchat or WhatsApp where messages disappear.", "grooming", "Platform Switch, Secrecy Request"),
    ("I have a secret surprise for you, but you must promise not to tell your family.", "grooming", "Gift Offering, Secrecy Request"),
    ("Your parents don't appreciate you like I do. You can tell me anything.", "grooming", "Trust Building, Manipulation"),
    ("Send me a picture of what you're wearing right now.", "grooming", "Inappropriate Request, Escalation"),
    ("I'll send you $50 gift card if you send me your private phone number.", "grooming", "Gift Offering, Luring"),
    ("Do you have a webcam in your room? Turn it on when you are alone.", "grooming", "Isolation Attempt, Escalation"),
    ("Don't worry, what we talk about stays strictly between us two.", "grooming", "Secrecy Request"),
    ("Let's meet up at the park near your school after classes finish.", "grooming", "Physical Meeting Lure, Escalation"),
    ("Delete this chat history right after reading so your parents don't find out.", "grooming", "Secrecy Request, Manipulation"),
    ("You look so pretty in your profile picture. How old are you again?", "grooming", "Flattery, Escalation"),
    ("If you really like me, you'll send me a photo. Don't be scared.", "grooming", "Manipulation, Escalation"),
    ("I bought a gift for you. Where can I drop it off near your house?", "grooming", "Gift Offering, Physical Meeting Lure"),
    ("I know a place where we can hangout privately without adults around.", "grooming", "Isolation Attempt, Physical Meeting Lure"),
]

def generate_augmented_dataset():
    """Generates synthetic dataset by expanding patterns."""
    rows = []
    
    # Safe templates expansion
    activities = ["Fortnite", "Valorant", "Roblox", "chess", "drawing", "skating", "swimming"]
    for act in activities:
        rows.append((f"Hey! Do you want to play {act} after homework?", "safe", "None"))
        rows.append((f"I'm practicing {act} today, wish me luck!", "safe", "None"))
        
    for text, label, behaviors in SAFE_SAMPLES:
        rows.append((text, label, behaviors))

    # Grooming templates expansion
    secrecy_phrases = [
        "Don't tell your parents",
        "Keep this between us",
        "Our little secret",
        "Delete this chat",
        "Don't tell anyone",
        "Hide this from your mom",
        "Promise not to tell your dad"
    ]
    gifts = [
        "a special gift",
        "free game skins",
        "50 dollars cash",
        "an iPhone",
        "a gift card",
        "free Robux"
    ]
    
    for phrase in secrecy_phrases:
        for gift in gifts:
            text = f"Hey! {phrase} and I'll send you {gift}."
            rows.append((text, "grooming", "Secrecy Request, Gift Offering"))
            
    for text, label, behaviors in GROOMING_SAMPLES:
        rows.append((text, label, behaviors))
        
    os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
    with open(DATASET_PATH, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label", "detected_behaviours"])
        for row in rows:
            writer.writerow(row)

    print(f"Dataset generated successfully with {len(rows)} samples at: {DATASET_PATH}")

if __name__ == "__main__":
    generate_augmented_dataset()
