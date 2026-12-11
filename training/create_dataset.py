
import os
import random
import pandas as pd


# --------------------------------------------------
# ENQUIRYAI 2.0 - IMPROVED DATASET V3
# 50 manually written examples per intent
# Total: 300 enquiries
# Improved pricing and intent distinction examples
# --------------------------------------------------

random.seed(42)


data = {

    # --------------------------------------------------
    # 1. SERVICE REQUEST
    # New development, implementation or creation
    # --------------------------------------------------

    "Service Request": [

        "I need a website developed for my new business.",
        "Our company wants to build an online shopping platform.",
        "Can you create an AI chatbot for customer enquiries?",
        "We are looking for an agency to manage our social media.",
        "I want to develop a mobile application for food delivery.",
        "Our business needs an SEO solution to improve visibility.",
        "Can you build a CRM system for managing customers?",
        "We need help setting up automated email marketing campaigns.",
        "I want a complete redesign of our company website.",
        "We want to implement an AI-powered recommendation system.",
        "Can your team develop a custom inventory management application?",
        "I need a digital marketing strategy for my startup.",
        "We are planning to automate our business operations using AI.",
        "Our organization requires a cloud-based employee management system.",
        "Can you create a landing page for our upcoming product?",
        "We want to integrate an online payment gateway into our website.",
        "I am searching for developers to create a learning platform.",
        "Our company needs a data analytics dashboard.",
        "We want to implement an automated lead generation system.",
        "Can you develop a booking platform for our service business?",
        "We need a custom web application for managing hospital appointments.",
        "I want to create an online portfolio for my photography business.",
        "Our startup needs an application for tracking customer orders.",
        "Can your team build a property management platform?",
        "We want to launch a new e-commerce website.",
        "I am looking for developers to build an online examination system.",
        "Our business needs an automated customer onboarding workflow.",
        "Can you develop a chatbot for our educational institution?",
        "We want to create a website for our upcoming event.",
        "I need a custom software solution for managing warehouse operations.",
        "Our company wants to implement an AI-based document processing system.",
        "Can you build a mobile application for our fitness center?",
        "We need a website that supports online appointment bookings.",
        "I want to develop a platform for connecting tutors and students.",
        "Our organization requires a custom payroll management system.",
        "We are interested in building an AI-powered analytics platform.",
        "Can your team create a dashboard for monitoring business performance?",
        "I need an automated system for managing customer feedback.",
        "We want to develop a restaurant ordering and delivery application.",
        "Our company is planning to build a recruitment management portal.",
        "Can you implement a digital marketing solution for our brand?",
        "We need a custom application to manage our school activities.",
        "I want to build a subscription-based website for my business.",
        "Our startup needs a platform for managing freelance projects.",
        "Can you create an automated invoice generation system?",
        "We want to develop a mobile application for our retail store.",
        "Our business requires an AI solution for processing customer requests.",
        "I need a new website with product catalog and shopping features.",
        "Can you build an employee attendance tracking application?",
        "We are planning to implement a complete CRM solution."
    ],


    # --------------------------------------------------
    # 2. PRICING ENQUIRY
    # Direct and indirect cost, quotation, budget and fees
    # --------------------------------------------------

    "Pricing Enquiry": [

        "Could you provide an estimate for developing a business website?",
        "What is the expected investment for an AI chatbot?",
        "I would like to compare the prices of your marketing packages.",
        "Can you send me a quotation for a mobile application?",
        "What budget should we allocate for a custom CRM solution?",
        "Do you charge separately for website maintenance?",
        "How much would it cost to automate our sales process?",
        "Are there monthly subscription fees for your services?",
        "Could you share the price of your SEO services?",
        "We need to understand your charges before proceeding.",
        "What is the approximate development cost for an e-commerce platform?",
        "Do you have different pricing plans for startups?",
        "Can you provide a cost breakdown for this project?",
        "Would the price change depending on the number of application features?",
        "What payment options are available for your development packages?",
        "Is there a separate charge for integrating third-party APIs?",
        "We have a fixed budget and want to know whether your services fit it.",
        "Could you share your hourly development rates?",
        "Are discounts available for long-term business contracts?",
        "How much would your team charge for ongoing technical support?",
        "What is the minimum price for developing a mobile application?",
        "Can I get a quotation for redesigning my company website?",
        "How much do you charge for managing social media accounts?",
        "What would be the total cost of an AI automation project?",
        "Could you explain the pricing structure of your services?",
        "Do you offer affordable packages for small businesses?",
        "What are your charges for developing a custom dashboard?",
        "How much should we expect to spend on an SEO campaign?",
        "Can you share the estimated budget for an online shopping platform?",
        "Is your chatbot service available under a monthly plan?",
        "What is the cost of adding payment integration to a website?",
        "Do you provide fixed-price software development packages?",
        "Can you give me an approximate quotation before we proceed?",
        "How are development costs calculated for custom applications?",
        "What would be the price difference between basic and premium plans?",
        "Are there any additional charges apart from the development fee?",
        "I want to know your pricing for digital marketing services.",
        "Could you share the implementation charges for a CRM system?",
        "What is your hourly rate for software development?",
        "Can you provide a budget estimate for our proposed project?",
        "How much does your company charge for website hosting?",
        "Do you have a separate maintenance pricing plan?",
        "What is the approximate cost of developing an appointment booking system?",
        "Can you explain the payment milestones for your projects?",
        "We would like to know your charges for AI consulting.",
        "Is there a discount if we purchase multiple services?",
        "What is the total investment required for your automation solution?",
        "Could you send us your latest service price list?",
        "What would we need to invest to get a custom CRM system developed?",
        "Our budget is around 75000 rupees. Could you estimate the cost of building a CRM for our sales team?"
    ],


    # --------------------------------------------------
    # 3. MEETING REQUEST
    # Calls, appointments, demos and discussions
    # --------------------------------------------------

    "Meeting Request": [

        "Can we arrange a meeting with your project manager?",
        "I would like to schedule a call for tomorrow afternoon.",
        "Please share some available slots for a consultation.",
        "Can your team give us a product demonstration next week?",
        "We would like to meet and explain our project requirements.",
        "Is it possible to arrange a discussion with your technical team?",
        "Please book a video conference with your sales representative.",
        "I am available on Friday for a project discussion.",
        "Can we set up an appointment to review the proposal?",
        "Let us arrange a call to discuss the next steps.",
        "I would like to reserve a time slot for a consultation.",
        "Could you schedule a demo for our management team?",
        "When would your team be available for a face-to-face discussion?",
        "We need to arrange a meeting before finalizing the project.",
        "Can someone from your team call me to discuss the requirements?",
        "I would prefer to discuss this project over a video call.",
        "Please confirm a suitable time for our upcoming discussion.",
        "Can we have a quick meeting early next week?",
        "I want to book a consultation with one of your experts.",
        "Would you be available for a project review meeting?",
        "Can we schedule an online presentation of your services?",
        "I would like to speak with your business development team.",
        "Please arrange a call with someone who handles AI projects.",
        "Could we meet on Monday to discuss our requirements?",
        "I want to book a product walkthrough for our employees.",
        "Would it be possible to organize a technical consultation?",
        "Can your representative visit our office for a discussion?",
        "Please let me know your availability for a meeting tomorrow.",
        "We would like to schedule a demonstration of your platform.",
        "Can I book a thirty-minute discussion with your team?",
        "Our management team wants to attend a project presentation.",
        "I would like to arrange a call to clarify a few details.",
        "Could you set up a meeting with your technical experts?",
        "Are you available for a discussion this Thursday?",
        "Please schedule an appointment to review our project proposal.",
        "Can we arrange a Google Meet session next week?",
        "I want to discuss the project scope in a face-to-face meeting.",
        "Would your team be available for a discovery call?",
        "Please suggest a suitable time for a product demonstration.",
        "Can we organize a meeting to discuss our business requirements?",
        "I would like to meet your team before making a decision.",
        "Could you arrange a consultation with your project consultant?",
        "Let us schedule a call to go through the implementation plan.",
        "I need an appointment with your customer relationship manager.",
        "Can we have a meeting to discuss the proposed collaboration?",
        "Please confirm whether your team is free this afternoon.",
        "I would like to arrange a demo session for our directors.",
        "Can you book a discussion with your software development team?",
        "We are interested in a meeting to understand your workflow.",
        "Could we schedule a project kickoff discussion?"
    ],


    # --------------------------------------------------
    # 4. SUPPORT REQUEST
    # Problems, errors and failures in existing systems
    # --------------------------------------------------

    "Support Request": [

        "My account is locked and I cannot log in.",
        "The application crashes whenever I open the dashboard.",
        "I completed a payment but the transaction is still pending.",
        "Our website has stopped loading properly.",
        "The chatbot is giving incorrect responses to customers.",
        "I am unable to reset my account password.",
        "The reports are not generating in our management system.",
        "We are experiencing errors while uploading files.",
        "My subscription is active but I cannot access the service.",
        "The application is running very slowly today.",
        "I noticed that some customer records have disappeared.",
        "The payment gateway is failing during checkout.",
        "Our website contact form is not delivering messages.",
        "I need assistance fixing a bug in our existing application.",
        "The system keeps logging me out automatically.",
        "We cannot access the admin panel after the latest update.",
        "The email notifications are no longer being delivered.",
        "I am facing an issue with the software installation.",
        "Our dashboard is displaying incorrect information.",
        "Please help us resolve the technical issue affecting our service.",
        "The existing mobile application closes unexpectedly.",
        "Customers are unable to complete purchases on our website.",
        "The login page displays an error whenever I enter my credentials.",
        "Our current CRM is not saving updated customer details.",
        "The search feature in our application has stopped working.",
        "I cannot download invoices from my account.",
        "The website is showing a server error.",
        "Our chatbot has stopped responding to customer messages.",
        "The existing inventory system is showing incorrect stock levels.",
        "We are unable to receive password reset emails.",
        "The application freezes when generating large reports.",
        "My payment was deducted but the order was not confirmed.",
        "The admin dashboard is not opening after the software update.",
        "Some pages on our existing website are displaying incorrectly.",
        "Our email automation stopped sending scheduled messages.",
        "I am getting an error while accessing the customer portal.",
        "The system is duplicating customer records.",
        "Our booking application is not confirming appointments.",
        "The website images are not loading correctly.",
        "We cannot connect our existing application to the database.",
        "The software keeps showing an unexpected error message.",
        "I need help recovering data from our existing system.",
        "The notification feature is not working in our application.",
        "Our checkout process fails when customers submit their orders.",
        "The existing dashboard is not updating real-time information.",
        "I am unable to upload documents to the client portal.",
        "The application stopped working after the latest deployment.",
        "Our website is displaying a blank screen.",
        "The user registration process is failing.",
        "Please help us troubleshoot the issue in our current software."
    ],


    # --------------------------------------------------
    # 5. PARTNERSHIP
    # Collaboration, alliances and joint ventures
    # --------------------------------------------------

    "Partnership": [

        "Our startup is interested in forming a strategic alliance with your company.",
        "We would like to become an official technology partner.",
        "Can we explore a joint venture in artificial intelligence?",
        "Our organization has a collaboration proposal for your team.",
        "We are searching for a development partner for a long-term initiative.",
        "Would your company be interested in a co-development agreement?",
        "We want to collaborate on an innovative technology product.",
        "Our business is looking for potential channel partners.",
        "I would like to discuss a mutual business opportunity.",
        "We are interested in establishing a research partnership.",
        "Can our two organizations work together on a shared project?",
        "We would like to invite your company to join our industry consortium.",
        "Our team is exploring strategic alliances with software companies.",
        "We have a proposal for a joint product development initiative.",
        "Would you consider collaborating with us on an AI research project?",
        "We are looking for an implementation partner for our platform.",
        "Our company would like to establish a reseller partnership.",
        "Can we discuss a possible business alliance between our organizations?",
        "We are interested in combining our technical expertise for a joint venture.",
        "I represent a company that wants to explore a long-term collaboration.",
        "Our organization wants to establish a technology partnership with your team.",
        "We are looking for a strategic partner to expand into new markets.",
        "Would you be interested in jointly developing a software product?",
        "We would like to explore a business collaboration with your company.",
        "Our startup is seeking an industry partner for a shared initiative.",
        "Can we work together to deliver technology solutions to customers?",
        "We have an opportunity for a long-term business alliance.",
        "Our company is interested in becoming your regional service partner.",
        "We would like to discuss a possible co-branding arrangement.",
        "We are exploring a joint initiative involving AI and automation.",
        "Would your organization consider a strategic distribution partnership?",
        "We want to combine our resources for a joint technology venture.",
        "Our team is interested in collaborating on an open-source project.",
        "We are looking for a business partner to enter the education market.",
        "Can we establish a partnership for developing digital products?",
        "Our company would like to propose a mutual referral arrangement.",
        "We are interested in becoming an authorized partner of your organization.",
        "Would you consider a joint research and development initiative?",
        "We want to explore opportunities for working together as business partners.",
        "Our startup has a proposal for a strategic technology alliance.",
        "We are searching for a company to jointly launch a new product.",
        "Can our organizations form a partnership for digital transformation projects?",
        "We would like to collaborate on delivering AI solutions to businesses.",
        "Our business is interested in a reseller agreement with your company.",
        "We have a joint venture proposal involving software development.",
        "Would your team be open to a long-term strategic collaboration?",
        "We are interested in building a partner ecosystem with your organization.",
        "Our company wants to cooperate with your team on technology innovation.",
        "Can we explore a co-development partnership for our platform?",
        "We would like to discuss a strategic alliance between our businesses."
    ],


    # --------------------------------------------------
    # 6. GENERAL ENQUIRY
    # Company information, background and capabilities
    # --------------------------------------------------

    "General Enquiry": [

        "I would like to know more about your organization.",
        "What is the history of your company?",
        "Where can I find information about your office locations?",
        "Which industries does your organization serve?",
        "Could you tell me about your company's experience?",
        "Do you have a portfolio of completed projects?",
        "I found your website and wanted to learn more about your business.",
        "Who are the people behind your organization?",
        "What are your company's main areas of expertise?",
        "Do you work with clients from other countries?",
        "Where can I read about your company policies?",
        "How can I contact your customer relations team?",
        "Can you share information about your organization?",
        "Does your company have experience working with startups?",
        "I would like to understand how your organization operates.",
        "Are there any case studies available about your previous work?",
        "What makes your company different from other technology firms?",
        "Can you provide an overview of your business?",
        "I am interested in learning about your company's background.",
        "Do you have a brochure describing your organization?",
        "When was your company established?",
        "Who founded your organization?",
        "Can you tell me about the team working at your company?",
        "What types of clients does your company usually work with?",
        "Where is your head office located?",
        "Does your organization operate internationally?",
        "I would like to read about your company's mission and vision.",
        "Can you share details about your leadership team?",
        "What are the core values of your organization?",
        "How many years has your company been operating?",
        "I would like an introduction to your business.",
        "Can you explain the different departments in your organization?",
        "What areas of technology does your team specialize in?",
        "Do you have any information about your company culture?",
        "Where can I find your official company profile?",
        "Does your organization serve clients in the healthcare industry?",
        "Can you tell me about your company's previous achievements?",
        "I want to understand the background of your organization.",
        "What is the main purpose of your company?",
        "Do you publish updates about your company's activities?",
        "Can you provide general information about your services?",
        "Where can I learn about your organization's history?",
        "Does your company have offices in multiple cities?",
        "What kind of businesses does your organization support?",
        "I am exploring technology companies and would like to know about yours.",
        "Can you introduce me to your organization's areas of expertise?",
        "Is there a company brochure available for reference?",
        "I would like to know more about your professional team.",
        "What is your organization's approach to working with clients?",
        "Can you share a general overview of your company?"
    ]

}


# --------------------------------------------------
# 7. CONVERT DATA INTO ROWS
# --------------------------------------------------

rows = []

for intent, enquiries in data.items():

    for enquiry in enquiries:

        rows.append({
            "text": enquiry.strip(),
            "intent": intent
        })


# --------------------------------------------------
# 8. CREATE DATAFRAME
# --------------------------------------------------

df = pd.DataFrame(rows)

# Remove duplicate enquiries
df = df.drop_duplicates(subset=["text"])

# Remove empty enquiries
df = df.dropna(subset=["text", "intent"])

df = df[
    (df["text"].str.strip() != "") &
    (df["intent"].str.strip() != "")
]


# --------------------------------------------------
# 9. SHUFFLE DATASET
# --------------------------------------------------

df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)


# --------------------------------------------------
# 10. VALIDATE DATASET
# --------------------------------------------------

expected_intents = set(data.keys())

actual_intents = set(df["intent"].unique())

if actual_intents != expected_intents:
    raise ValueError(
        "Dataset validation failed: missing or unexpected intent categories."
    )

category_counts = df["intent"].value_counts()

if not all(category_counts == 50):
    raise ValueError(
        "Dataset validation failed: every category must contain 50 examples."
    )

if len(df) != 300:
    raise ValueError(
        "Dataset validation failed: expected exactly 300 unique enquiries."
    )


# --------------------------------------------------
# 11. SAVE DATASET
# --------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

output_dir = os.path.join(PROJECT_ROOT, "dataset")

os.makedirs(output_dir, exist_ok=True)

output_path = os.path.join(
    output_dir,
    "enquiries.csv"
)

df.to_csv(
    output_path,
    index=False
)


# --------------------------------------------------
# 12. DISPLAY DATASET INFORMATION
# --------------------------------------------------

print("\nENQUIRYAI 2.0 - IMPROVED DATASET V3")
print("=" * 55)

print("Total enquiries:", len(df))

print("Number of intent categories:", df["intent"].nunique())

print("\nCategory distribution:")
print(category_counts.sort_index())

print("\nDuplicate enquiries:", df["text"].duplicated().sum())

print("\nMissing values:")
print(df.isnull().sum())

print("\nFirst five samples:")
print(df.head().to_string(index=False))

print("\nDataset saved to:", output_path)

print("\nDataset validation successful!")
print("All six categories contain exactly 50 examples.")
print("Total unique enquiries:", len(df))
