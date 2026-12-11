
import pandas as pd
import joblib

from sklearn.metrics import accuracy_score
from sklearn.calibration import calibration_curve

# LOAD DATASET
df = pd.read_csv("dataset/enquiries.csv")

X = df["text"]
y = df["intent"]

# LOAD CANDIDATE V2
model = joblib.load("models/intent_model_candidate_v2.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer_candidate_v2.pkl")

# PREDICTIONS
X_vectorized = vectorizer.transform(X)

predictions = model.predict(X_vectorized)
probabilities = model.predict_proba(X_vectorized)

confidence = probabilities.max(axis=1) * 100

# RESULTS
results = pd.DataFrame({
    "Actual": y,
    "Predicted": predictions,
    "Confidence": confidence,
    "Correct": y.values == predictions
})

print("\nENQUIRYAI 2.0 - CONFIDENCE ANALYSIS")
print("=" * 55)

print("\nOverall Accuracy:",
      round(accuracy_score(y, predictions) * 100, 2), "%")

print("\nAverage Confidence:",
      round(confidence.mean(), 2), "%")

print("\nAverage Confidence - Correct Predictions:",
      round(results[results["Correct"]]["Confidence"].mean(), 2), "%")

print("\nAverage Confidence - Incorrect Predictions:",
      round(results[~results["Correct"]]["Confidence"].mean(), 2), "%")

print("\nCONFIDENCE DISTRIBUTION")
print("=" * 55)

bins = [0, 40, 60, 80, 100]

results["Confidence Range"] = pd.cut(
    results["Confidence"],
    bins=bins,
    labels=["0-40%", "40-60%", "60-80%", "80-100%"],
    include_lowest=True
)

print(results.groupby(
    "Confidence Range",
    observed=False
)["Correct"].agg(["count", "mean"]))

print("\nCONFIDENCE ANALYSIS COMPLETED.")
