# Resume Agent App

A recruiter-friendly AI-powered resume assessment app that compares a candidate's resume against a job description and scores it across multiple categories using a large language model (LLM).

### Design and Architecture

Agentic AI architecture structures the workflow into specialized agents, each with a clear responsibility.
- Each agent handles a distinct step (e.g., text extraction, overall resume summary, category scoring and reasoning, and weighted average aggregation). This modular design makes the system easier to debug, extend, and maintain.
- Instead of a black-box score, the agents provide reasoning at each step (why a candidate scored higher or lower in a category), which is critical for recruiter trust.
- New categories or evaluation dimensions can be added just by modifying inputs in the front-end.

### The app provides:

- Overall suitability score
- Category-wise scores: Experience, Skills, Education, Soft skills, etc.
- Detailed reasoning
- Support for PDF and Word resumes
- Built with FastAPI, LangChain, OpenAI GPT models, and Streamlit for the frontend.

## Local run Requirements

- Python 3.12+
- Poetry for dependency management

## Initial Setup

1. Clone the repository:
- git clone https://github.com/yourusername/resume-agent-app.git
- cd resume-agent-app


2. Install dependencies via Poetry:
poetry install

3. Add your valid OpenAI API key to a .env file in the root:

OPENAI_API_KEY=your_openai_api_key_here

## Running the App
1. Streamlit Frontend
poetry run streamlit run app/app_streamlit.py

Open http://localhost:8501 in your browser

2. FastAPI Backend (access only backend)
poetry run uvicorn app.main:app --reload