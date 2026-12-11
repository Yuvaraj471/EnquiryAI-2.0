
import pandas as pd
import joblib

from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline

# LOAD DATASET
df = pd.read_csv("dataset/enquiries.csv")

X = df["text"]
y = df["intent"]

# LOAD CANDIDATE V2
model = joblib.load("models/intent_model_candidate_v2.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer_candidate_v2.pkl")

# CREATE PIPELINE
base_pipeline = Pipeline([
    ("tfidf", vectorizer),
    ("classifier", model)
])

# CREATE CALIBRATED MODEL
calibrated_model = CalibratedClassifierCV(
    estimator=base_pipeline,
    method="sigmoid",
    cv=3
)

# STRATIFIED CROSS-VALIDATION
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# EVALUATE
scoring = [
    "accuracy",
    "precision_macro",
    "recall_macro",
    "f1_macro"
]

results = cross_validate(
    calibrated_model,
    X,
    y,
    cv=cv,
    scoring=scoring
)

# DISPLAY RESULTS
print("\nENQUIRYAI 2.0 - CALIBRATED MODEL EVALUATION")
print("=" * 55)

for metric in scoring:

    scores = results["test_" + metric]

    print("\n" + metric.upper())
    print("Fold scores:",
          [round(score * 100, 2) for score in scores])

    print("Mean:",
          round(scores.mean() * 100, 2), "%")

    print("Standard deviation:",
          round(scores.std() * 100, 2), "%")

# TRAIN FINAL CALIBRATED MODEL
calibrated_model.fit(X, y)

# SAVE EXPERIMENTAL MODEL
joblib.dump(
    calibrated_model,
    "models/intent_model_calibrated_v2.pkl"
)

print("\nCalibrated model saved successfully.")
print("Original Candidate V2 remains unchanged.")

print("\nCALIBRATION EXPERIMENT COMPLETED.")
