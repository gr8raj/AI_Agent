import re
from fastapi import HTTPException

SENSITIVE_PATTERNS = [re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), re.compile(r"\b\d{10}\b")]

def validate_question(question: str) -> str:
    q = question.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    if any(p.search(q) for p in SENSITIVE_PATTERNS):
        raise HTTPException(status_code=422, detail="Please remove personal contact details before submitting this demo request.")
    return q

def validate_output(answer: str) -> str:
    if len(answer) > 8000:
        return answer[:8000] + "\n\n[Output shortened by safety limit.]"
    return answer
