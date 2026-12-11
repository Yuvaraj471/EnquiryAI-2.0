
import pandas as pd
import joblib

from sklearn.metrics import accuracy_score

# LOAD TEST DATA
df = pd.read_csv("dataset/independent_test.csv")

X = df["text"]
y = df["intent"]

# LOAD MODEL
model = joblib.load("models/intent_model_candidate_v2.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer_candidate_v2.pkl")

# PREDICTIONS
X_vectorized = vectorizer.transform(X)

predictions = model.predict(X_vectorized)
probabilities = model.predict_proba(X_vectorized)

# CONFIDENCE
confidence = probabilities.max(axis=1) * 100

results = pd.DataFrame({
    "Actual": y,
    "Predicted": predictions,
    "Confidence": confidence,
    "Correct": y.values == predictions
})

# DISPLAY RESULTS
print("\nENQUIRYAI 2.0 - HOLDOUT CONFIDENCE ANALYSIS")
print("=" * 55)

print("\nAccuracy:",
      round(accuracy_score(y, predictions) * 100, 2), "%")

print("Average Confidence:",
      round(confidence.mean(), 2), "%")

print("\nINDIVIDUAL PREDICTIONS")
print("=" * 55)

for _, row in results.iterrows():
    print("\nEnquiry:", row["Actual"])
    print("Predicted:", row["Predicted"])
    print("Confidence:", round(row["Confidence"], 2), "%")
    print("Correct:", row["Correct"])

print("\nCORRECT PREDICTION CONFIDENCE:",
      round(results[results["Correct"]]["Confidence"].mean(), 2), "%")

print("INCORRECT PREDICTION CONFIDENCE:",
      round(results[~results["Correct"]]["Confidence"].mean(), 2)
      if (~results["Correct"]).any() else "No incorrect predictions")

print("\nHOLDOUT ANALYSIS COMPLETED.")
