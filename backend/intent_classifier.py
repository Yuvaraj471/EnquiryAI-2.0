import joblib

# Load trained model
model = joblib.load("models/intent_model.pkl")

# Load TF-IDF vectorizer
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")


def predict_intent(enquiry):

    # Convert enquiry into numerical features
    enquiry_vector = vectorizer.transform([enquiry])

    # Predict intent
    prediction = model.predict(enquiry_vector)[0]

    # Get prediction confidence
    probabilities = model.predict_proba(enquiry_vector)[0]

    confidence = max(probabilities) * 100

    return prediction, confidence


# Test the classifier
if __name__ == "__main__":

    test_enquiries = [
        "I want to build an AI chatbot for my online store.",
        "Can you send me your quotation?",
        "I would like to arrange a call with your team.",
        "My website keeps showing an error.",
        "We want to collaborate on an AI project.",
        "Tell me about your company's background.",
        "I need help improving my business website.",
        "What is the monthly subscription fee?",
        "Can someone contact me to discuss my requirements?",
        "I cannot access my existing account."
    ]

    print("\nENQUIRYAI 2.0 - INTENT PREDICTION")
    print("----------------------------------")

    for enquiry in test_enquiries:

        intent, confidence = predict_intent(enquiry)

        print("\nCustomer Enquiry:", enquiry)
        print("Predicted Intent:", intent)
        print("Confidence:", round(confidence, 2), "%")