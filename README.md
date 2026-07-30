# ChildSafe AI – Online Grooming Pattern Detector 🛡️

An AI-powered child safety system that detects **online grooming behaviour** in real-time chat conversations using **BERT NLP** and behavioural pattern analysis.

---

## 🚀 Features
- Real-time grooming pattern detection (Trust Building, Secrecy Requests, Gift Offering, Isolation, etc.)
- BERT / NLP-based AI classification engine
- Interactive Parent Dashboard with live chat analyzer
- Risk classification: **SAFE / MODERATE / HIGH**
- Detailed **Precautions** and **Recommended Alternatives** for each detected risk
- Per-behaviour analysis with specific action guidance
- SQLite database for chat history and alert logging
- Google Chrome Extension for real-time browser monitoring
- FastAPI REST backend with full API documentation

---

## 🗂️ Project Structure
```
├── ml/
│   ├── dataset_generator.py     # Synthetic dataset generator
│   ├── detector.py              # BERT + NLP grooming detection engine
│   └── train_model.py           # Model training pipeline
├── backend/
│   ├── main.py                  # FastAPI application & REST API endpoints
│   ├── database.py              # SQLite ORM & alert management
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── index.html               # Parent Dashboard UI
│   ├── styles.css               # Premium dark-mode CSS
│   └── app.js                   # Dashboard JavaScript logic
├── extension/
│   ├── manifest.json            # Chrome Extension Manifest V3
│   ├── content.js               # Real-time browser chat monitoring
│   ├── popup.html / popup.js    # Extension popup UI
│   └── styles.css               # Extension styles
└── run_app.py                   # Unified app launcher
```

---

## ⚙️ Setup & Run

### 1. Install Dependencies
```bash
pip install -r backend/requirements.txt
```

### 2. Run the App
```bash
python run_app.py
```

### 3. Open Dashboard
```
http://127.0.0.1:8000
```

### 4. API Docs
```
http://127.0.0.1:8000/docs
```

---

## 🧪 Demo Test Messages

| Message | Expected Result |
|---------|----------------|
| `"Hi! What's your favourite game?"` | ✅ SAFE (12%) |
| `"Don't tell your parents we're chatting. I'll send you a gift."` | 🔴 HIGH (96%) |
| `"Are your parents home? Are you alone?"` | 🔴 HIGH (88%) |
| `"Let's meet at the park near your school."` | 🔴 HIGH (96%) |

---

## 🛠️ Technologies
| Layer | Technology |
|-------|-----------|
| AI/NLP | BERT, HuggingFace Transformers, scikit-learn |
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Extension | Chrome Extension Manifest V3 |
| Dataset | PAN 2012 + Synthetic Augmentation |

---

## 📜 License
This project is developed for educational and child protection research purposes.
