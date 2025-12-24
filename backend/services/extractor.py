import re
import unicodedata
from fastapi import UploadFile

from backend.models.cv_result import CVResult
from backend.services.pdf_parser import extract_text_from_pdf
from backend.services.docx_parser import extract_text_from_docx


def _collapse_spaces(text: str) -> str:
    text = re.sub(r"[\t\r\f\v]+", " ", text)
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _remove_accents(text: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn")


def _match_text(text: str) -> str:
    text = _remove_accents(text)
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_email(text: str) -> str:
    m = re.search(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", text, re.IGNORECASE)
    return m.group(0).strip() if m else ""


def _normalize_phone(raw: str) -> str:
    s = raw.strip()
    s = s.replace("(0)", "")
    s = re.sub(r"[\s.\-()]", "", s)
    if s.startswith("00"):
        s = "+" + s[2:]
    if s.startswith("+") and len(s) > 3 and s[1:3] == "33" and len(s) > 3 and s[3] == "0":
        s = "+33" + s[4:]
    if s.startswith("0") and len(re.sub(r"\D", "", s)) == 10:
        s = "+33" + s[1:]
    return s


def extract_phone(text: str) -> str:
    candidates = re.findall(r"(?:\+|00)?\d[\d\s.\-()]{8,}\d", text)
    for c in candidates:
        digits = re.sub(r"\D", "", c)
        if len(digits) < 10:
            continue
        phone = _normalize_phone(c)
        phone_digits = re.sub(r"\D", "", phone)
        if 10 <= len(phone_digits) <= 15:
            if phone.startswith("+"):
                return phone
            if phone_digits.startswith("33") and len(phone_digits) in (11, 12):
                return "+" + phone_digits
            return phone
    return ""


def extract_names(text: str) -> tuple[str, str]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in lines[:10]:
        if "@" in line:
            continue
        if re.search(r"\d", line):
            continue
        low = _match_text(line)
        if "curriculum vitae" in low or low == "cv":
            continue
        words = [w for w in re.split(r"\s+", line) if w]
        if not (2 <= len(words) <= 4):
            continue

        if any(len(w) <= 1 for w in words):
            continue

        if any(w.isupper() for w in words):
            if words[0].isupper() and not words[-1].isupper():
                last_name = words[0].title()
                first_name = " ".join(w.title() for w in words[1:])
                return first_name, last_name
            if words[-1].isupper() and not words[0].isupper():
                first_name = " ".join(w.title() for w in words[:-1])
                last_name = words[-1].title()
                return first_name, last_name
            if words[0].isupper() and words[-1].isupper() and len(words) >= 2:
                first_name = words[-1].title()
                last_name = words[0].title()
                return first_name, last_name

        if all(w[:1].isalpha() and w[:1].isupper() for w in words):
            first_name = " ".join(w.title() for w in words[:-1])
            last_name = words[-1].title()
            return first_name, last_name

    return "", ""


def extract_degree(text: str) -> str:
    original_lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not original_lines:
        return ""

    ranked = [
        ("doctorat", 6),
        ("phd", 6),
        ("diplome d ingenieur", 5),
        ("ingenieur", 5),
        ("ingénieur", 5),
        ("master", 4),
        ("mastère", 4),
        ("mastre", 4),
        ("mba", 4),
        ("bac+5", 4),
        ("licence", 3),
        ("bachelor", 3),
        ("bac+4", 3),
        ("bac+3", 3),
        ("dut", 2),
        ("bts", 2),
        ("bac", 1),
    ]

    best_rank = -1
    best_line = ""

    for line in original_lines:
        clean = _match_text(line)
        for kw, rank in ranked:
            if kw in clean:
                if kw == "bac" and "bachelor" in clean:
                    continue
                if "diplome d ingenieur" in clean and kw in ("ingenieur", "ingénieur"):
                    continue
                if rank > best_rank:
                    best_rank = rank
                    best_line = line

    if not best_line:
        return ""

    candidate = best_line.strip()
    candidate = re.sub(r"^\s*\d{4}(?:\s*[-–]\s*\d{4})?\s*[-–:]\s*", "", candidate)
    candidate = re.sub(r"^\s*\d{2}/\d{4}(?:\s*[-–]\s*\d{2}/\d{4})?\s*[-–:]\s*", "", candidate)
    candidate = re.sub(r"\s+", " ", candidate).strip()

    for sep in [" - ", " – ", " — ", " | ", ",", ";", "("]:
        if sep in candidate:
            candidate = candidate.split(sep, 1)[0].strip()
            break

    candidate = re.sub(r"\s+\d{4}\s*$", "", candidate).strip()
    return candidate


def extract_cv_data(file: UploadFile) -> CVResult:
    filename = (file.filename or "").lower().strip()
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(file)
    elif filename.endswith(".docx"):
        text = extract_text_from_docx(file)
    else:
        raise ValueError("Unsupported file type. Please upload a PDF or DOCX file.")

    text = _collapse_spaces(text or "")

    email = extract_email(text)
    phone = extract_phone(text)
    degree = extract_degree(text)
    first_name, last_name = extract_names(text)

    return CVResult(
        first_name=first_name or "",
        last_name=last_name or "",
        email=email or "",
        phone=phone or "",
        degree=degree or "",
    )
