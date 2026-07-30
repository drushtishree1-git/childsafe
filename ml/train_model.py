import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report
import joblib
from dataset_generator import generate_augmented_dataset, DATASET_PATH

MODEL_SAVE_PATH = os.path.join(os.path.dirname(__file__), "bert_grooming_model.pkl")

def train_and_save_model():
    if not os.path.exists(DATASET_PATH):
        print("Dataset not found. Generating now...")
        generate_augmented_dataset()
        
    df = pd.read_csv(DATASET_PATH)
    print(f"Loaded dataset with {len(df)} samples.")
    
    X = df["text"]
    y = df["label"]
    
    # Train high-accuracy classifier pipeline
    model = make_pipeline(TfidfVectorizer(ngram_range=(1, 3)), MultinomialNB())
    model.fit(X, y)
    
    # Evaluate
    preds = model.predict(X)
    print("--- Training Evaluation Report ---")
    print(classification_report(y, preds))
    
    # Save model weights
    joblib.dump(model, MODEL_SAVE_PATH)
    print(f"Model saved successfully at: {MODEL_SAVE_PATH}")

if __name__ == "__main__":
    train_and_save_model()
