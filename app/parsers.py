import fitz  # PyMuPDF
import docx
import tempfile
from fastapi import UploadFile

async def parse_resume(file: UploadFile) -> str:
    suffix = file.filename.split(".")[-1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{suffix}") as tmp:
        tmp.write(await file.read())
        filepath = tmp.name

    if suffix == "pdf":
        return parse_pdf(filepath)
    elif suffix in ["docx", "doc"]:
        return parse_docx(filepath)
    else:
        raise ValueError("Unsupported file type. Use PDF or DOCX.")

def parse_pdf(file_path: str) -> str:
    text = ""
    with fitz.open(file_path) as doc:
        for page in doc:
            text += page.get_text()
    return text

def parse_docx(file_path: str) -> str:
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs])
