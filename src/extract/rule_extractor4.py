import dateparser
from datetime import datetime, timedelta
import re
import spacy

nlp = spacy.load("en_core_web_sm")


def extract_company(text: str) -> str:
    text = text.replace("\r", "")
    lines = text.split("\n")

    # 1️⃣ Structured
    for line in lines:
        line = line.strip()

        if re.search(r"^company\s*(name)?\s*:", line, re.IGNORECASE):
             parts = line.split(":", 1)
             if len(parts) > 1:
                 company = parts[1].strip()

                 # 🔥 FIX STARTS HERE

                 # Remove newline contamination
                 company = company.split("\n")[0]

                 # Remove unwanted trailing words (Date, Subject, etc.)
                 company = re.sub(
                     r"\b(Date|Subject|From|To).*",
                     "",
                     company,
                     flags=re.IGNORECASE
                 )

                 return company.strip()

    # 2️⃣ Context-based regex (VERY STRONG)
    match = re.search(
         r"(?:with|from|regarding)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)",
         text
    )
    if match:
        company = match.group(1)

     # 🔥 STOP newline contamination
        company = company.split("\n")[0]

     # 🔥 REMOVE header words
        company = re.sub(r"\b(Date|Subject|From|To).*", "", company, flags=re.IGNORECASE)

        return company.strip()
    if match:
        return match.group(1).strip()

    # 3️⃣ NLP fallback (FIXED)
    company = extract_company_nlp(text)
    if company:
        return company

    return ""
def extract_company_nlp(text: str) -> str:
    doc = nlp(text)

    blacklist = {"SAI","AI", "Team", "Meeting"}

    candidates = []

    for ent in doc.ents:
        if ent.label_ == "ORG":
            name = ent.text.strip()

            # Skip bad matches
            if name in blacklist:
                continue

            # Skip very short names
            if len(name) < 4:
                continue

            candidates.append(name)

    # 🔥 PRIORITY: choose best candidate (longest name)
    if candidates:
        return max(candidates, key=len)

    return ""
def clean_company_name(name: str) -> str:
    name = name.strip()

    # Remove unwanted trailing words
    name = re.sub(
        r"\b(Project|Details|Next|Date|Steps).*",
        "",
        name,
        flags=re.IGNORECASE
    )

    return name.strip()
def extract_company_fallback(text: str) -> str:
    lines = text.splitlines()

    for line in lines:
        # Look for lines with keywords
        if re.search(r"\b(company|client|project)\b", line, re.IGNORECASE):
            
            # Extract capitalized words (company-like)
            match = re.findall(r"([A-Z][A-Za-z& ]+(?:Ltd|Inc|Corp|Limited|Technologies)?)", line)

            if match:
                return match[0].strip()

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
    text = text.replace("\r", "")
    lower_text = text.lower()

    # 🔥 1. Handle relative dates FIRST

    # next week
    if "next week" in lower_text:
        return (datetime.today() + timedelta(days=7)).strftime("%d.%m.%Y")

    # tomorrow
    if "tomorrow" in lower_text:
        return (datetime.today() + timedelta(days=1)).strftime("%d.%m.%Y")

    # next month
    if "next month" in lower_text:
        return (datetime.today() + timedelta(days=30)).strftime("%d.%m.%Y")

    # next weekday (Monday, Tuesday, etc.)
    weekdays = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6
    }

    for day_name, day_num in weekdays.items():
        if f"next {day_name}" in lower_text:
            today = datetime.today()
            days_ahead = (day_num - today.weekday() + 7) % 7

            if days_ahead == 0:
                days_ahead = 7

            target_date = today + timedelta(days=days_ahead)
            return target_date.strftime("%d.%m.%Y")

    # ✅ 2. Structured format
    lines = text.split("\n")

    for line in lines:
        line = line.strip()

        if re.search(r"Next Contact Date\s*:", line, re.IGNORECASE):
            match = re.search(
                r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})",
                line
            )
            if match:
                return normalize_date(
                    match.group(1),
                    match.group(2),
                    match.group(3)
                )

    # ✅ 3. Natural language (day first)
    match = re.search(
        r"\b(?:by|on|before)\s+(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})",
        text,
        re.IGNORECASE
    )
    if match:
        return normalize_date(
            match.group(1),
            match.group(2),
            match.group(3)
        )

    # ✅ 4. Natural language (month first)
    match = re.search(
        r"\b(?:by|on|before)\s+([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})",
        text,
        re.IGNORECASE
    )
    if match:
        return normalize_date(
            match.group(2),
            match.group(1),
            match.group(3)
        )

    # ✅ 5. Fallback (dateparser)
    match = re.search(
        r"\b(?:by|on|before)\s+(.+?)(?:\.|\n|$)",
        text,
        re.IGNORECASE
    )

    if match:
        date_text = match.group(1).strip()

        parsed = dateparser.parse(date_text)
        if parsed:
            return parsed.strftime("%d.%m.%Y")

    return ""