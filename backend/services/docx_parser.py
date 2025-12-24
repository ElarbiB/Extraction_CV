import io
from docx import Document
from fastapi import UploadFile


def extract_text_from_docx(file: UploadFile) -> str:
    file.file.seek(0)
    content = file.file.read()
    if not content:
        return ""
    document = Document(io.BytesIO(content))
    parts = []
    for para in document.paragraphs:
        t = (para.text or "").strip()
        if t:
            parts.append(t)
    return "\n".join(parts).strip()
