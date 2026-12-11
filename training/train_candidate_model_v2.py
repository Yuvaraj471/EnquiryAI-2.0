
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATASET_PATH = os.path.join(
    PROJECT_ROOT,
    "dataset",
    "enquiries.csv"
)

MODEL_DIR = os.path.join(
    PROJECT_ROOT,
    "models"
)

os.makedirs(MODEL_DIR, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATASET V3
# --------------------------------------------------

df = pd.read_csv(DATASET_PATH)

df = df.dropna(
    subset=["text", "intent"]
)

X = df["text"].astype(str)
y = df["intent"].astype(str)


print("\nENQUIRYAI 2.0 - CANDIDATE MODEL V3")
print("=" * 60)

print("Dataset samples:", len(df))
print("Intent categories:", y.nunique())


# --------------------------------------------------
# 3. SPLIT DATASET
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


print("\nDATASET SPLIT")
print("=" * 60)

print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))


# --------------------------------------------------
# 4. TF-IDF VECTORIZATION
# --------------------------------------------------

vectorizer = TfidfVectorizer(
    lowercase=True,
    ngram_range=(1, 2),
    max_features=5000,
    sublinear_tf=True
)

X_train_vectorized = vectorizer.fit_transform(
    X_train
)

X_test_vectorized = vectorizer.transform(
    X_test
)


# --------------------------------------------------
# 5. TRAIN CANDIDATE MODEL V3
# --------------------------------------------------

model = LogisticRegression(
    max_iter=2000,
    C=1.0,
    class_weight="balanced",
    random_state=42
)

model.fit(
    X_train_vectorized,
    y_train
)


# --------------------------------------------------
# 6. CANDIDATE V3 PREDICTIONS
# --------------------------------------------------

candidate_v3_predictions = model.predict(
    X_test_vectorized
)


# --------------------------------------------------
# 7. LOAD ORIGINAL MODEL
# --------------------------------------------------

original_model_path = os.path.join(
    MODEL_DIR,
    "intent_model.pkl"
)

original_vectorizer_path = os.path.join(
    MODEL_DIR,
    "tfidf_vectorizer.pkl"
)

original_model = joblib.load(
    original_model_path
)

original_vectorizer = joblib.load(
    original_vectorizer_path
)


# --------------------------------------------------
# 8. LOAD CANDIDATE MODEL V2
# --------------------------------------------------

candidate_v2_path = os.path.join(
    MODEL_DIR,
    "intent_model_candidate_v2.pkl"
)

candidate_v2_vectorizer_path = os.path.join(
    MODEL_DIR,
    "tfidf_vectorizer_candidate_v2.pkl"
)

candidate_v2_model = joblib.load(
    candidate_v2_path
)

candidate_v2_vectorizer = joblib.load(
    candidate_v2_vectorizer_path
)


# --------------------------------------------------
# 9. PREDICTIONS FROM ALL MODELS
# --------------------------------------------------

original_features = original_vectorizer.transform(
    X_test
)

original_predictions = original_model.predict(
    original_features
)


candidate_v2_features = candidate_v2_vectorizer.transform(
    X_test
)

candidate_v2_predictions = candidate_v2_model.predict(
    candidate_v2_features
)


# --------------------------------------------------
# 10. MODEL PERFORMANCE COMPARISON
# --------------------------------------------------

models = {
    "Original Model": original_predictions,
    "Candidate V2": candidate_v2_predictions,
    "Candidate V3": candidate_v3_predictions
}

comparison_results = []

for model_name, predictions in models.items():

    comparison_results.append({

        "Model": model_name,

        "Accuracy": round(
            accuracy_score(y_test, predictions) * 100,
            2
        ),

        "Precision": round(
            precision_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            ) * 100,
            2
        ),

        "Recall": round(
            recall_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            ) * 100,
            2
        ),

        "F1 Score": round(
            f1_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            ) * 100,
            2
        )
    })


comparison_df = pd.DataFrame(
    comparison_results
)


print("\nMODEL PERFORMANCE COMPARISON")
print("=" * 60)

print(
    comparison_df.to_string(index=False)
)


# --------------------------------------------------
# 11. CANDIDATE V3 CLASSIFICATION REPORT
# --------------------------------------------------

print("\nCANDIDATE MODEL V3 CLASSIFICATION REPORT")
print("=" * 60)

print(
    classification_report(
        y_test,
        candidate_v3_predictions,
        zero_division=0
    )
)


# --------------------------------------------------
# 12. CANDIDATE V3 CONFUSION MATRIX
# --------------------------------------------------

print("\nCANDIDATE MODEL V3 CONFUSION MATRIX")
print("=" * 60)

matrix = confusion_matrix(
    y_test,
    candidate_v3_predictions,
    labels=model.classes_
)

print(matrix)

print("\nClass order:")
print(list(model.classes_))


# --------------------------------------------------
# 13. PRICING AND PARTNERSHIP EVALUATION
# --------------------------------------------------

print("\nPRICING VS PARTNERSHIP EVALUATION")
print("=" * 60)

results = pd.DataFrame({

    "Actual Intent": y_test.values,

    "Predicted Intent": candidate_v3_predictions,

    "Enquiry": X_test.values

})

pricing_partnership = results[
    results["Actual Intent"].isin([
        "Pricing Enquiry",
        "Partnership"
    ])
]

print(
    classification_report(
        pricing_partnership["Actual Intent"],
        pricing_partnership["Predicted Intent"],
        labels=[
            "Pricing Enquiry",
            "Partnership"
        ],
        zero_division=0
    )
)


# --------------------------------------------------
# 14. INCORRECT CANDIDATE V3 PREDICTIONS
# --------------------------------------------------

print("\nINCORRECT CANDIDATE MODEL V3 PREDICTIONS")
print("=" * 60)

incorrect = results[
    results["Actual Intent"] != results["Predicted Intent"]
]

if incorrect.empty:

    print("No incorrect predictions.")

else:

    print("Total incorrect predictions:", len(incorrect))

    for index, row in incorrect.iterrows():

        print("\n----------------------------------------")

        print("Sample:", index)

        print("Enquiry:", row["Enquiry"])

        print("Actual:", row["Actual Intent"])

        print("Predicted:", row["Predicted Intent"])


# --------------------------------------------------
# 15. TEST THE CRM PRICING ENQUIRY
# --------------------------------------------------

print("\nCRM PRICING ENQUIRY TEST")
print("=" * 60)

crm_test = (
    "Hello, I am Prethi from BrightTech Solutions. "
    "We are looking for a custom CRM system to manage "
    "our sales team. Could you share your estimated "
    "development cost? Our budget is around 75000 "
    "rupees and we would like to start within two months."
)

crm_features = vectorizer.transform([
    crm_test
])

crm_prediction = model.predict(
    crm_features
)[0]

crm_probabilities = model.predict_proba(
    crm_features
)[0]

crm_confidence = max(crm_probabilities) * 100

print("Enquiry:", crm_test)

print("Predicted Intent:", crm_prediction)

print("Confidence:", round(crm_confidence, 2), "%")

print("\nClass probabilities:")

for intent, probability in zip(
    model.classes_,
    crm_probabilities
):

    print(
        intent,
        ":",
        round(probability * 100, 2),
        "%"
    )


# --------------------------------------------------
# 16. SAVE CANDIDATE MODEL V3
# --------------------------------------------------

model_path = os.path.join(
    MODEL_DIR,
    "intent_model_candidate_v3.pkl"
)

vectorizer_path = os.path.join(
    MODEL_DIR,
    "tfidf_vectorizer_candidate_v3.pkl"
)

joblib.dump(
    model,
    model_path
)

joblib.dump(
    vectorizer,
    vectorizer_path
)


# --------------------------------------------------
# 17. SAVE COMPARISON REPORT
# --------------------------------------------------

report_path = os.path.join(
    MODEL_DIR,
    "model_comparison_v3.csv"
)

comparison_df.to_csv(
    report_path,
    index=False
)


# --------------------------------------------------
# 18. COMPLETION
# --------------------------------------------------

print("\n" + "=" * 60)

print("CANDIDATE MODEL V3 TRAINING COMPLETED")

print("\nSaved model:", model_path)

print("Saved vectorizer:", vectorizer_path)

print("Saved comparison:", report_path)

print("\nOriginal production model remains unchanged.")

print("Candidate V2 remains unchanged.")

print("\nMODEL V3 TRAINING AND EVALUATION COMPLETED.")
