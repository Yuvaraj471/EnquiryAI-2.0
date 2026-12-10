from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.intent_classifier import predict_intent
from backend.information_extractor import extract_customer_information
from backend.lead_scorer import calculate_lead_score
from backend.response_generator import generate_customer_response

from database.db import initialize_db, save_enquiry

# Initialize FastAPI
app = FastAPI(
    title="EnquiryAI 2.0",
    description="Intelligent Lead Management and Qualification System",
    version="2.0"
)


# Request model
class EnquiryRequest(BaseModel):

    enquiry: str = Field(
        min_length=5,
        max_length=5000
    )


# Initialize database
@app.on_event("startup")
def startup():

    initialize_db()


# Home endpoint
@app.get("/")
def home():

    return {
        "project": "EnquiryAI 2.0",
        "status": "Running",
        "message": "Intelligent Lead Management API"
    }


# Process customer enquiry
@app.post("/enquiries")
def process_enquiry(request: EnquiryRequest):

    try:

        enquiry = request.enquiry

        # Step 1: Predict customer intent
        intent, confidence = predict_intent(enquiry)

        # Step 2: Extract customer information
        customer_data = extract_customer_information(enquiry)

        if not isinstance(customer_data, dict):
            raise HTTPException(
                status_code=502,
                detail="Customer information extraction failed."
            )

        # Step 3: Calculate lead score
        lead_result = calculate_lead_score(customer_data)

        # Step 4: Generate AI response
        ai_response = generate_customer_response(
            enquiry,
            intent,
            customer_data,
            lead_result
        )

        if not ai_response:
            raise HTTPException(
                status_code=502,
                detail="AI response generation failed."
            )

        # Step 5: Save enquiry in database
        enquiry_id = save_enquiry(
            enquiry,
            intent,
            confidence,
            customer_data,
            lead_result,
            ai_response
        )

        # Step 6: Return final result
        return {

            "success": True,

            "enquiry_id": enquiry_id,

            "intent": intent,

            "confidence": round(confidence, 2),

            "customer_information": customer_data,

            "lead_information": lead_result,

            "ai_response": ai_response

        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Enquiry processing failed: {str(error)}"
        )