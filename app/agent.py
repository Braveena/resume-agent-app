import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import json
from app.prompts import CATEGORY_PROMPT_TEMPLATE, SUMMARY_PROMPT_TEMPLATE

# Load environment variables
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not set. Check your .env file.")

# Initialize LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


# --- Category scoring agent ---
async def analyze_section(category: str, jd: str, resume: str):
    prompt = CATEGORY_PROMPT_TEMPLATE.format(
        jd_text=jd, resume_text=resume, category=category
    )
    resp = await llm.ainvoke(prompt)
    raw_output = resp.content if isinstance(resp.content, str) else resp.content[0].text
    try:
        return json.loads(raw_output)
    except json.JSONDecodeError:
        return {"score": 0, "reasoning": "Could not parse LLM output."}

async def summarize_resume(resume_text: str) -> str:
    resp = await llm.ainvoke(SUMMARY_PROMPT_TEMPLATE.format(resume_text=resume_text))
    raw_output = resp.content if isinstance(resp.content, str) else resp.content[0].text
    return raw_output.strip() if raw_output else "No summary could be generated."

# --- Master agent orchestrator ---
async def assess_resume_agentic(job_description: str, resume_text: str, categories: dict):
    """
    Orchestrates multiple agents:
    1. Category scoring agent for each resume section
    2. Summary agent for a concise candidate overview
    3. Computes weighted overall score.
    """

    results = {}

    # Run category agents dynamically
    for cat in categories:
        results[cat] = await analyze_section(cat, job_description, resume_text)

    # Compute weighted overall score using the weights passed from frontend
    weighted_scores = [
        results[cat]["score"] * categories.get(cat, 0)  # use categories dict
        for cat in results
        if "score" in results[cat]
    ]

    overall_score = round(sum(weighted_scores), 1)

    results["Overall"] = {
        "score": overall_score,
        "reasoning": "Weighted average across all categories."
    }

    # Run summary agent
    summary = await summarize_resume(resume_text)
    results["Summary"] = summary

    return results
