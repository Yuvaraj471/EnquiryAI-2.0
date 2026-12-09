# EnquiryAI – Intelligent Business Enquiry Assistant

An AI-powered business enquiry assistant built using **Python and Google Gemini**. EnquiryAI understands customer enquiries, identifies their intent, and generates contextual responses to help businesses handle customer interactions more efficiently.

## Overview

Businesses receive customer enquiries every day, but manually understanding and responding to each enquiry can consume valuable time.

**EnquiryAI** explores how Large Language Models (LLMs) can simplify this process by automatically understanding customer messages, identifying what customers are looking for, and generating relevant responses.

## Features

- **AI-Powered Responses:** Generates professional and context-aware responses to customer enquiries.
- **Intent Detection:** Identifies the purpose of customer messages.
- **Business Understanding:** Understands customer requirements, services, and budget information.
- **Prompt Engineering:** Uses structured instructions to guide AI responses.
- **Gemini API Integration:** Connects Python applications with Google's Gemini models.

## Intent Categories

EnquiryAI currently identifies the following customer intents:

| Intent | Description |
|---|---|
| Service Request | Customer looking for a service |
| Pricing Enquiry | Customer asking about pricing |
| Meeting Request | Customer requesting a meeting |
| General Enquiry | General questions about a business |
| Partnership | Partnership or collaboration enquiries |
| Support Request | Customer requesting assistance |

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Google Gemini API | AI response generation |
| Google Gen AI SDK | Gemini API integration |
| python-dotenv | Environment variable management |

## Project Architecture

```text
       Customer Enquiry
              |
              v
       Python Application
              |
        +-----+------+
        |            |
        v            v
   Intent         Gemini AI
  Detection       Processing
        |            |
        +-----+------+
              |
              v
      Contextual AI Response
              |
              v
       Display to Customer
```

## Project Structure

```text
EnquiryAI/
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Yuvaraj471/enquiry-ai.git
```

### 2. Navigate to the Project

```bash
cd enquiry-ai
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Key

Create a `.env` file in the project directory:

```env
GENAI_API_KEY=your_gemini_api_key
```

Get your API key from Google AI Studio.

Never upload your API key or `.env` file to GitHub.

### 7. Run the Application

```bash
python main.py
```

## Example

**Customer Enquiry:**

```text
Hi, I run a digital marketing agency.
I need an AI chatbot for my website.
My budget is around 50000 rupees.
```

**Expected Intent:**

```text
Service Request
```

**AI Response:**

EnquiryAI generates a professional response acknowledging the customer's requirements and asking relevant follow-up questions.

*The generated response may vary depending on the AI model.*

## Learning Objectives

This project is part of my journey into AI Engineering.

Through EnquiryAI, I am exploring:

- Large Language Model integration
- Prompt Engineering
- Intent Classification
- AI-powered Business Applications
- Python API Integration
- Building practical AI solutions

## Future Improvements

- Structured JSON-based customer information extraction
- Automated lead qualification
- AI-powered lead priority scoring
- Conversation history management
- SQLite database integration
- Streamlit dashboard
- Business CRM integration

## Developer

**Yuvaraj D**

B.Tech – Artificial Intelligence and Data Science

Interested in AI Engineering, LLMs, AI Agents and Business Automation.

[GitHub](https://github.com/Yuvaraj471) | [LinkedIn](https://www.linkedin.com/in/yuvaraj-d-96a105398/)

---

*Building practical AI solutions, one project at a time.*
