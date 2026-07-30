import subprocess
import sys
import os
import time

def main():
    print("=" * 65)
    print("  ChildSafe - Online Grooming Pattern Detector for Child Safety  ")
    print("=" * 65)

    # 1. Generate dataset if not generated yet
    dataset_gen = os.path.join("ml", "dataset_generator.py")
    if os.path.exists(dataset_gen):
        print("\n[Step 1/3] Generating synthetic grooming dataset...")
        subprocess.run([sys.executable, dataset_gen], check=True)

    # 2. Train model baseline
    trainer = os.path.join("ml", "train_model.py")
    if os.path.exists(trainer):
        print("\n[Step 2/3] Training BERT/NLP classification model...")
        subprocess.run([sys.executable, trainer], check=True)

    # 3. Start FastAPI Server
    print("\n[Step 3/3] Starting ChildSafe FastAPI Server & Parent Dashboard...")
    print("Parent Dashboard UI: http://127.0.0.1:8000")
    print("API Documentation:   http://127.0.0.1:8000/docs")
    print("=" * 65)

    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)

if __name__ == "__main__":
    main()
