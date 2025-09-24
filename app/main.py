from fastapi import FastAPI
from app.api import router as api_router

app = FastAPI(
    title="Agentic CV Assessor",
    description="Assess resumes against job descriptions using an agentic LLM framework",
    version="0.1.0"
)

app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "CV Agent API is running"}
