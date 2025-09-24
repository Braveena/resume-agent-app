from fastapi import APIRouter, UploadFile, Form
from app.parsers import parse_resume
from app.agent import assess_resume_agent

router = APIRouter()

@router.post("/assess")
async def assess_resume(job_description: str = Form(...), resume_file: UploadFile = None):
    resume_text = await parse_resume(resume_file)
    results = await assess_resume_agent(job_description, resume_text)
    return results
