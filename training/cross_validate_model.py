
import pandas as pd
import joblib

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# LOAD DATASET
df = pd.read_csv("dataset/enquiries.csv")

X = df["text"]
y = df["intent"]

# LOAD CANDIDATE V2 MODEL
model = joblib.load("models/intent_model_candidate_v2.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer_candidate_v2.pkl")

# CREATE PIPELINE
pipeline = Pipeline([
    ("tfidf", vectorizer),
    ("classifier", model)
])

# 5-FOLD STRATIFIED CROSS-VALIDATION
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# EVALUATE MODEL
scoring = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]

results = cross_validate(
    pipeline,
    X,
    y,
    cv=cv,
    scoring=scoring,
    return_train_score=False
)

# DISPLAY RESULTS
print("\nENQUIRYAI 2.0 - 5-FOLD CROSS-VALIDATION")
print("=" * 55)

for metric in scoring:
    scores = results["test_" + metric]

    print("\n" + metric.upper())
    print("Fold scores:", [round(score * 100, 2) for score in scores])
    print("Mean:", round(scores.mean() * 100, 2), "%")
    print("Standard deviation:", round(scores.std() * 100, 2), "%")

print("\nCROSS-VALIDATION COMPLETED.")
