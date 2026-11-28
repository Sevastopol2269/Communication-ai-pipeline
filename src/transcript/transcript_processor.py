import os
import re

from src.transcript.docx_converter import convert_docx_to_txt
from src.transcript.transcript_llm import run_transcript_llm
from datetime import datetime


def extract_meeting_date(text):
    # -----------------------------------
    # ✅ STEP 1: Check header date (BEST SOURCE)
    # Example: March 18, 2026, 12:32PM
    # -----------------------------------
    header_match = re.search(
        r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}",
        text
    )

    if header_match:
        try:
            parsed = datetime.strptime(header_match.group(), "%B %d, %Y")
            return parsed.strftime("%d %B %Y")
        except:
            pass

    # -----------------------------------
    # ✅ STEP 2: Fallback → normal dates
    # -----------------------------------
    matches = re.findall(r"\b\d{1,2}\s+\w+\s+\d{4}\b", text)

    dates = []
    for d in matches:
        try:
            parsed = datetime.strptime(d, "%d %B %Y")
            dates.append(parsed)
        except:
            continue

    if not dates:
        return ""

    # Prefer past dates
    today = datetime.now()
    past_dates = [d for d in dates if d <= today]

    if past_dates:
        return max(past_dates).strftime("%d %B %Y")

    return min(dates).strftime("%d %B %Y")


# ✅ Extract Host (first speaker)
def extract_host(text):
    lines = text.split("\n")

    for line in lines:
        match = re.match(r"([A-Z][a-z]+):", line)
        if match:
            return match.group(1)

    return ""

def get_extraction_date():
    return datetime.now().strftime("%d %B %Y")

# ✅ Main Processing Function
def process_all_transcripts(folder_path):
    rows = []

    for file in os.listdir(folder_path):

        full_path = os.path.join(folder_path, file)

        # -----------------------------------
        # ✅ STEP 1: Handle DOCX conversion
        # -----------------------------------
        if file.endswith(".docx"):
            txt_version = file.replace(".docx", ".txt")
            txt_path = os.path.join(folder_path, txt_version)

            # Convert only if TXT doesn't already exist
            if not os.path.exists(txt_path):
                print(f"📄 Converting DOCX: {file}")
                full_path = convert_docx_to_txt(full_path)
                file = txt_version
            else:
                full_path = txt_path
                file = txt_version

        # -----------------------------------
        # ✅ STEP 2: Skip non-TXT files
        # -----------------------------------
        if not file.endswith(".txt"):
            continue

        # -----------------------------------
        # ✅ STEP 3: Read transcript
        # -----------------------------------
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                text = f.read().strip()
        except Exception as e:
            print(f"❌ Error reading file {file}: {e}")
            continue

        if not text:
            print(f"⚠️ Empty transcript: {file}")
            continue

        # -----------------------------------
        # ✅ STEP 4: Run LLM
        # -----------------------------------
        llm_data = run_transcript_llm(text)

        # -----------------------------------
        # ✅ STEP 5: Build row
        # -----------------------------------
        company = llm_data.get("target_company", "")

        row = {
             "File name": file,
             "Company name": company,
             "Meeting date": extract_meeting_date(text),
             "Extraction date": get_extraction_date(),
             "Summary": llm_data.get("summary", ""),
             "Decisions": llm_data.get("decisions", ""),
             "Action items": llm_data.get("actions", ""),
             "Source document type": "transcript",
             "Source directory / path": full_path
        }

        rows.append(row)

    return rows