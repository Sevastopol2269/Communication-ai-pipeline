import re


def extract_company(text: str) -> str:
    """
    Dynamic company extraction (no hardcoding)
    """

    # Pattern 1: "with Siemens"
    match = re.search(r"(?:with|from|to)\s+([A-Z][A-Za-z0-9&\-\s]{2,50})", text)
    if match:
        return match.group(1).strip()

    # Pattern 2: "Company: XYZ"
    match = re.search(r"Company[:\-]\s*([A-Z][A-Za-z0-9&\-\s]+)", text)
    if match:
        return match.group(1).strip()

    # Pattern 3: Subject line
    match = re.search(r"Subject:.*?(?:with|for)\s+([A-Z][A-Za-z0-9&\-\s]+)", text)
    if match:
        return match.group(1).strip()

    return ""


# -----------------------------
# Contact person extraction
# -----------------------------
def extract_contact_person(text: str) -> str:
    # Prefer email sender
    match = re.search(r"From:\s*(.*)", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Fallback to signature
    signature = re.search(r"\nRegards,\s*\n(.*)", text, re.IGNORECASE)
    if signature:
        return signature.group(1).strip()

    return ""


# -----------------------------
# Date helpers
# -----------------------------
MONTH_MAP = {
    "january": "01", "jan": "01",
    "february": "02", "feb": "02",
    "march": "03", "mar": "03",
    "april": "04", "apr": "04",
    "may": "05",
    "june": "06", "jun": "06",
    "july": "07", "jul": "07",
    "august": "08", "aug": "08",
    "september": "09", "sep": "09",
    "october": "10", "oct": "10",
    "november": "11", "nov": "11",
    "december": "12", "dec": "12"
}


def normalize_date(day: str, month: str, year: str) -> str:
    month_num = MONTH_MAP.get(month.lower())
    if not month_num:
        return ""
    return f"{day.zfill(2)}.{month_num}.{year}"


# -----------------------------
# Last contact date (EMAIL DATE)
# -----------------------------
def extract_last_contact_date(text: str) -> str:
    """
    Extracts date from email header:
    Date: 12 December 2025
    """

    match = re.search(
        r"Date:\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})",
        text,
        re.IGNORECASE
    )

    if match:
        return normalize_date(
            match.group(1),
            match.group(2),
            match.group(3)
        )

    return ""


# -----------------------------
# ✅ Next contact date (FUTURE INTENT ONLY)
# -----------------------------
def extract_next_contact_date(text: str) -> str:
    """
    Extracts NEXT contact date only from future‑intent sentences:
    by, next, before, follow‑up, deadline
    """

    future_lines = []

    for line in text.splitlines():
        if re.search(r"\b(by|next|before|follow|deadline)\b", line, re.IGNORECASE):
            future_lines.append(line)

    future_text = " ".join(future_lines)

    # 1️⃣ Textual dates (20 December 2025)
    text_date = re.search(
        r"\b(\d{1,2})\s+"
        r"(January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
        r"\s+(\d{4})\b",
        future_text,
        re.IGNORECASE
    )

    if text_date:
        return normalize_date(
            text_date.group(1),
            text_date.group(2),
            text_date.group(3)
        )

    # 2️⃣ Numeric dates (20/12/2025, 20-12-2025, 20.12.2025)
    numeric_date = re.search(
        r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b",
        future_text
    )

    if numeric_date:
        d, m, y = numeric_date.groups()
        return f"{d.zfill(2)}.{m.zfill(2)}.{y}"

    return ""
