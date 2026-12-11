
import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Load independent test dataset
df = pd.read_csv("dataset/independent_test.csv")

X_test = df["text"]
y_test = df["intent"]

# Load existing trained model and vectorizer
model = joblib.load("models/intent_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")

# Convert enquiries into numerical features
X_test_vectorized = vectorizer.transform(X_test)

# Predict intents
y_pred = model.predict(X_test_vectorized)

# Calculate accuracy
accuracy = accuracy_score(y_test, y_pred)

print("\nENQUIRYAI 2.0 - INDEPENDENT MODEL EVALUATION")
print("=" * 50)

print("Total independent test samples:", len(X_test))
print("Correct predictions:", sum(y_test == y_pred))
print("Incorrect predictions:", sum(y_test != y_pred))

print("\nAccuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_test,
    y_pred,
    labels=model.classes_
))

# Display incorrect predictions
results = pd.DataFrame({
    "Actual Intent": y_test,
    "Predicted Intent": y_pred,
    "Enquiry": X_test
})

incorrect = results[
    results["Actual Intent"] != results["Predicted Intent"]
]

print("\nINCORRECT PREDICTIONS")
print("=" * 50)

if incorrect.empty:
    print("All predictions are correct!")
else:
    print(incorrect.to_string(index=False))

print("\nIndependent evaluation completed!")
