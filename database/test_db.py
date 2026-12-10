from db import initialize_db, save_enquiry, get_all_enquiries

# Sample customer enquiry
enquiry = """
I need an AI chatbot for my e-commerce website.
My budget is 50000 rupees.
"""

intent = "Service Request"

confidence = 66.83

customer_data = {
    "customer_name": "Rahul",
    "email": "rahul@gmail.com",
    "company": "ABC Technologies",
    "required_service": "AI chatbot development",
    "budget": "50000 rupees",
    "timeline": "one month",
    "requirements": "E-commerce chatbot"
}

lead_result = {
    "lead_score": 90,
    "priority": "Hot Lead"
}

ai_response = """
Hello Rahul,

Thank you for contacting us.
We would be happy to discuss your requirements.
"""


# Initialize database
initialize_db()

# Save enquiry
enquiry_id = save_enquiry(
    enquiry,
    intent,
    confidence,
    customer_data,
    lead_result,
    ai_response
)

print("\nEnquiry saved successfully!")
print("Enquiry ID:", enquiry_id)


# Retrieve enquiries
records = get_all_enquiries()

print("\nSAVED CUSTOMER RECORDS")
print("----------------------")

for record in records:

    print("ID:", record["id"])
    print("Customer:", record["customer_name"])
    print("Intent:", record["intent"])
    print("Priority:", record["priority"])
    print("Lead Score:", record["lead_score"])
    print("----------------------")