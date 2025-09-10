# train_model.py
import os
import json
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from joblib import dump

# ===============================
# Load dataset
# ===============================

DATA = []

# 1) If complaints.json exists with [{"text":"...", "category":"..."}]
if os.path.exists("complaints.json"):
    with open("complaints.json", "r") as f:
        records = json.load(f)
        for rec in records:
            if "text" in rec and "category" in rec:
                DATA.append((rec["text"], rec["category"]))

# 2) Or if complaints.csv exists with "text,category" columns
elif os.path.exists("complaints.csv"):
    df = pd.read_csv("complaints.csv")
    if "text" in df.columns and "category" in df.columns:
        for _, row in df.iterrows():
            DATA.append((row["text"], row["category"]))

# 3) Fallback to synthetic sample dataset
if not DATA:
    print("No complaints.json or complaints.csv found. Using sample dataset...")
    DATA = [
        ("Waited for 2 hours, very slow service", "Service"),
        ("Nurse was rude and unhelpful", "Staff"),
        ("No masks available in ward", "Supplies"),
        ("Medicine (paracetamol) out of stock", "Supplies"),
        ("Doctor didn't explain diagnosis properly", "Staff"),
        ("Appointment scheduling is terrible", "Service"),
        ("The injection supplies are missing", "Supplies"),
        ("Billing staff charged incorrectly", "Service"),
        ("Receptionist was helpful but slow", "Service"),
        ("The nurse gave wrong medicine", "Staff"),
        ("Room was dirty", "Other"),
        ("Computer system crashed causing delays", "Other"),
        ("No gloves available", "Supplies"),
        ("Doctor was late and rushed appointment", "Service"),
        ("Staff refused to help after hours", "Staff")
    ]

texts = [t for t, c in DATA]
labels = [c for t, c in DATA]

# ===============================
# Train/test split
# ===============================

# Ensure test set has >= number of classes
n_classes = len(set(labels))
test_size = max(0.25, n_classes / len(labels))  # at least one per class

X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, test_size=test_size, random_state=42, stratify=labels
)

# ===============================
# Build pipeline
# ===============================

pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000)),
    ("clf", LogisticRegression(max_iter=1000))
])

print("Training classifier on dataset...")
pipeline.fit(X_train, y_train)

# ===============================
# Evaluate
# ===============================
pred = pipeline.predict(X_test)
print("\nValidation report:\n")
print(classification_report(y_test, pred))

# ===============================
# Save model
# ===============================
os.makedirs("models", exist_ok=True)
dump(pipeline, "models/complaint_classifier.joblib")
print("✅ Saved model to models/complaint_classifier.joblib")
