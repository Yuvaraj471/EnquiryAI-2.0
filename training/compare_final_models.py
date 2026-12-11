
import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# LOAD TEST DATA
df = pd.read_csv("dataset/independent_test.csv")

X = df["text"]
y = df["intent"]

# LOAD MODELS
models = {
    "Original Model": (
        "models/intent_model.pkl",
        "models/tfidf_vectorizer.pkl"
    ),
    "Candidate V2": (
        "models/intent_model_candidate_v2.pkl",
        "models/tfidf_vectorizer_candidate_v2.pkl"
    ),
    "Calibrated V2": (
        "models/intent_model_calibrated_v2.pkl",
        None
    )
}

print("\nENQUIRYAI 2.0 - FINAL MODEL COMPARISON")
print("=" * 65)

for name, paths in models.items():

    model = joblib.load(paths[0])

    if name == "Calibrated V2":
        predictions = model.predict(X)
    else:
        vectorizer = joblib.load(paths[1])
        X_vectorized = vectorizer.transform(X)
        predictions = model.predict(X_vectorized)

    print("\n", name)
    print("-" * 45)

    print("Accuracy:",
          round(accuracy_score(y, predictions) * 100, 2), "%")

    print("Precision:",
          round(precision_score(
              y, predictions, average="macro", zero_division=0
          ) * 100, 2), "%")

    print("Recall:",
          round(recall_score(
              y, predictions, average="macro", zero_division=0
          ) * 100, 2), "%")

    print("F1 Score:",
          round(f1_score(
              y, predictions, average="macro", zero_division=0
          ) * 100, 2), "%")

print("\nFINAL COMPARISON COMPLETED.")
