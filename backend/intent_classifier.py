
import os
import joblib

# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# --------------------------------------------------
# CANDIDATE MODEL V3
# --------------------------------------------------

MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "models",
    "intent_model_candidate_v3.pkl"
)

VECTORIZER_PATH = os.path.join(
    PROJECT_ROOT,
    "models",
    "tfidf_vectorizer_candidate_v3.pkl"
)

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)


# --------------------------------------------------
# INTENT PREDICTION
# --------------------------------------------------

def predict_intent(enquiry):

    if not isinstance(enquiry, str) or not enquiry.strip():
        raise ValueError("Enquiry must be a non-empty string.")

    enquiry_vector = vectorizer.transform([enquiry])

    prediction = model.predict(enquiry_vector)[0]

    probabilities = model.predict_proba(enquiry_vector)[0]

    confidence = max(probabilities) * 100

    return prediction, confidence


# --------------------------------------------------
# TESTING
# --------------------------------------------------

if __name__ == "__main__":

    test_enquiries = [
        "What is the estimated cost of developing a CRM?",
        "I would like to schedule a meeting with your team.",
        "We are looking for a business partnership.",
        "Our website is experiencing a technical issue.",
        "Tell me more about your company."
    ]

    for enquiry in test_enquiries:

        intent, confidence = predict_intent(enquiry)

        print("\nEnquiry:", enquiry)
        print("Predicted Intent:", intent)
        print("Confidence:", round(confidence, 2), "%")
