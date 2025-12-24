import io
import pdfplumber
from fastapi import UploadFile


def extract_text_from_pdf(file: UploadFile) -> str:
    file.file.seek(0)
    content = file.file.read()
    if not content:
        return ""
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        parts = []
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text.strip():
                parts.append(text)
    return "\n".join(parts).strip()
