
import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


# --------------------------------------------------
# 1. LOAD INDEPENDENT TEST DATA
# --------------------------------------------------

df = pd.read_csv("dataset/independent_test.csv")

X = df["text"]
y = df["intent"]


# --------------------------------------------------
# 2. LOAD CANDIDATE MODEL V2
# --------------------------------------------------

model = joblib.load(
    "models/intent_model_candidate_v2.pkl"
)

vectorizer = joblib.load(
    "models/tfidf_vectorizer_candidate_v2.pkl"
)


# --------------------------------------------------
# 3. PREDICT INTENTS
# --------------------------------------------------

X_vectorized = vectorizer.transform(X)

predictions = model.predict(X_vectorized)


# --------------------------------------------------
# 4. EVALUATE MODEL
# --------------------------------------------------

accuracy = accuracy_score(y, predictions)

print("\nENQUIRYAI 2.0 - CANDIDATE V2 DIAGNOSTIC TEST")
print("=" * 55)

print("Total test samples:", len(df))

print("Correct predictions:", (y == predictions).sum())

print("Incorrect predictions:", (y != predictions).sum())

print("Accuracy:", round(accuracy * 100, 2), "%")


# --------------------------------------------------
# 5. CLASSIFICATION REPORT
# --------------------------------------------------

print("\nCLASSIFICATION REPORT")
print("=" * 55)

print(
    classification_report(
        y,
        predictions,
        zero_division=0
    )
)


# --------------------------------------------------
# 6. CONFUSION MATRIX
# --------------------------------------------------

print("\nCONFUSION MATRIX")
print("=" * 55)

print(
    confusion_matrix(
        y,
        predictions,
        labels=model.classes_
    )
)

print("\nClass order:")
print(list(model.classes_))


# --------------------------------------------------
# 7. INCORRECT PREDICTIONS
# --------------------------------------------------

print("\nINCORRECT PREDICTIONS")
print("=" * 55)

results = pd.DataFrame({
    "Actual": y.values,
    "Predicted": predictions,
    "Enquiry": X.values
})

incorrect = results[
    results["Actual"] != results["Predicted"]
]

if incorrect.empty:

    print("All predictions are correct.")

else:

    for _, row in incorrect.iterrows():

        print("\n----------------------------------------")

        print("Enquiry:", row["Enquiry"])

        print("Actual:", row["Actual"])

        print("Predicted:", row["Predicted"])


print("\nDIAGNOSTIC TEST COMPLETED.")
