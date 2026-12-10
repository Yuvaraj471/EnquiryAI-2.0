import pandas as pd
import random
import os

random.seed(42)

# Customer enquiry samples
data = {
    "Service Request": [
        "I need SEO services for my business.",
        "Can you develop a website for my company?",
        "I am looking for social media management.",
        "We need a mobile application for our business.",
        "Can you help us with digital marketing?",
        "I want to automate our customer support process.",
        "We need an AI chatbot for our website.",
        "Can you manage our Google advertisements?",
        "I need a professional website redesign.",
        "We are looking for an email marketing solution."
    ],

    "Pricing Enquiry": [
        "What is the price of your SEO package?",
        "How much do you charge for website development?",
        "Can you share your service pricing?",
        "What is the monthly cost of your marketing services?",
        "Do you have affordable packages?",
        "How much does an AI chatbot cost?",
        "Can I get a quotation for your services?",
        "What are your website development charges?",
        "Please share your pricing details.",
        "Do you offer any discounts on your packages?"
    ],

    "Meeting Request": [
        "Can we schedule a meeting tomorrow?",
        "I would like to book a consultation.",
        "Are you available for a discussion this week?",
        "Can we arrange a video call?",
        "I want to discuss my project with your team.",
        "Please let me know your available meeting slots.",
        "Can we schedule a demo session?",
        "I would like to speak with your sales team.",
        "Can we arrange a meeting next Monday?",
        "Please book an appointment for me."
    ],

    "Support Request": [
        "I am unable to log into my account.",
        "The website is not working properly.",
        "I am facing an issue with your service.",
        "My payment was completed but I received no confirmation.",
        "I need help resolving a technical problem.",
        "The application keeps showing an error.",
        "I cannot access my dashboard.",
        "My account is not updating correctly.",
        "I need assistance with an existing project.",
        "The service stopped working unexpectedly."
    ],

    "Partnership": [
        "We are interested in partnering with your company.",
        "Would you be interested in a business collaboration?",
        "I want to explore a partnership opportunity.",
        "Our company would like to collaborate with you.",
        "Can we discuss a strategic partnership?",
        "We are looking for technology partners.",
        "I would like to become your business partner.",
        "Let's explore a possible collaboration.",
        "Our organization is interested in working together.",
        "We have a partnership proposal for your team."
    ],

    "General Enquiry": [
        "Can you tell me more about your company?",
        "What services does your company provide?",
        "Where is your office located?",
        "How long have you been in business?",
        "Do you work with small businesses?",
        "Can you share more information about your team?",
        "What industries do you serve?",
        "Do you have any previous projects to showcase?",
        "How can I contact your company?",
        "I would like to know more about your business."
    ]
}

# Variations to increase dataset diversity
prefixes = [
    "Hello, ",
    "Hi, ",
    "Good morning, ",
    "I wanted to ask, ",
    "I am interested in knowing, "
]

suffixes = [
    "",
    " Please let me know.",
    " I would appreciate your response.",
    " Could you provide more details?",
    " Thank you for your assistance."
]

rows = []

for intent, enquiries in data.items():

    for enquiry in enquiries:

        # Original enquiry
        rows.append({
            "text": enquiry,
            "intent": intent
        })

        # Generate variations
        for prefix in prefixes:
            for suffix in suffixes:

                modified = prefix + enquiry + suffix

                rows.append({
                    "text": modified,
                    "intent": intent
                })

# Shuffle dataset
random.shuffle(rows)

# Convert into DataFrame
df = pd.DataFrame(rows)

# Remove duplicate enquiries
df.drop_duplicates(subset=["text"], inplace=True)

# Save dataset
os.makedirs("dataset", exist_ok=True)

df.to_csv("dataset/enquiries.csv", index=False)

print("\nENQUIRYAI 2.0 - DATASET CREATED")
print("--------------------------------")
print("Total enquiries:", len(df))

print("\nCategory distribution:")
print(df["intent"].value_counts())

print("\nFirst five samples:")
print(df.head())
