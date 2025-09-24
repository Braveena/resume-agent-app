# --- Resume summarization agent ---
SUMMARY_PROMPT_TEMPLATE = """
You are an expert recruiter AI agent. Summarize this resume in a few concise sentences 
highlighting the candidate's key strengths, experience, skills, and unique qualifications. 
Respond in plain text.

Resume:
{resume_text}
"""

CATEGORY_PROMPT_TEMPLATE = """
You are an expert recruiter. Compare this job description and resume critically as we get very competetive and experienced candidates.

Job Description:
{jd_text}

Resume:
{resume_text}

Focus on: {category}.
Give a score out of 10 and concise reasoning for category "{category}" in **JSON** format, don't give in any other format:
{{
  "score": <int>,
  "reasoning": "<text> within 120 words"
}}
"""