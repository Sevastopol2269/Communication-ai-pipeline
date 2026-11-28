import json
import re

# Ingest & preprocess
from src.ingest.file_loader import load_text
from src.preprocess.cleaner import clean_text

# Rule-based extraction
from src.extract.rule_extractor4 import (
    extract_company,
    extract_last_contact_date,
    extract_next_contact_date,
    extract_contact_person,
    normalize_date
)

# Metadata
from src.extract.metadata import (
    get_extraction_date,
    get_source_document_type
)

# Local LLM
from src.extract.local_llm import run_llm
from src.extract.llm_prompt import build_prompt

# Output
from src.output.excel_writer import append_to_excel
from src.output.excel_reader import get_previous_last_contact
from src.output.output2_generator import generate_output2


RAW_FILE_PATH = r"C:\NEW_MA_Project\ma_pipeline_ai_\data\raw\mail_content.txt"


def main():
    print("🚀 Starting M&A AI Pipeline...\n")

    # 1️⃣ Load
    raw_text = load_text(RAW_FILE_PATH)

    # 2️⃣ Clean
    cleaned_text = clean_text(raw_text)
    cleaned_text = re.sub(r"\n+", "\n", cleaned_text)

    # ✅ DEBUG (remove later if needed)
    print("\n===== CLEANED TEXT =====\n")
    print(cleaned_text)

    # 3️⃣ Run LLM
    llm_output = run_llm(build_prompt(cleaned_text))

    print("===== LLM RAW OUTPUT =====")
    print(llm_output)

    # 4️⃣ JSON parsing
    try:
        matches = re.findall(r"\{[\s\S]*?\}", llm_output)

        if not matches:
            raise ValueError("No JSON object found")

        json_text = matches[-1]
        json_text = json_text.replace("\n", " ")
        json_text = re.sub(r",\s*}", "}", json_text)

        print("\nDEBUG JSON BLOCK:\n", json_text)

        llm_data = json.loads(json_text)

    except Exception:
        print("❌ ERROR: LLM returned invalid JSON")

        llm_data = {
            "company_name": "",
            "summary": "",
            "next_steps": "",
            "next_contact_date": "",
            "contact_person": ""
        }

    # 5️⃣ EXTRACTION

    # ✅ Company
    company = extract_company(cleaned_text)
    if not company:
        company = llm_data.get("company_name", "")
    # 🔥 ADD THIS LINE RIGHT HERE
    print("DEBUG COMPANY RAW:", repr(company))

    # ✅ CURRENT EMAIL DATE (VERY IMPORTANT)
    current_email_date = extract_last_contact_date(cleaned_text)

    # ✅ DEBUG (add this)
    print("DEBUG CURRENT EMAIL DATE:", current_email_date)

    # 🔥 FALLBACK if extraction fails
    if not current_email_date:
        match = re.search(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", cleaned_text)
        if match:
            current_email_date = normalize_date(
                match.group(1),
                match.group(2),
                match.group(3)
            )

    print("FINAL CONTACTED DATE:", current_email_date)

    # ✅ Last Contact Date (FROM EXCEL → ONLY PAST)
    last_contact = get_previous_last_contact(
        company,
        current_date=current_email_date
    )

    # ✅ Fallback for new company
    if not last_contact:
        last_contact = current_email_date

        # Extra fallback (if email date not parsed)
        if not last_contact:
            match = re.search(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", cleaned_text)
            if match:
                last_contact = normalize_date(
                    match.group(1),
                    match.group(2),
                    match.group(3)
                )

    # ✅ Next Contact Date
    next_contact_rule = extract_next_contact_date(cleaned_text)
    next_contact_final = next_contact_rule or llm_data.get("next_contact_date", "")

    # ✅ Contact Person
    contact_person = extract_contact_person(cleaned_text)

    if not contact_person:
        contact_person = extract_contact_person(raw_text)

    if not contact_person:
        match = re.search(r"Participants[:\-]\s*(.*)", raw_text)
        if match:
            contact_person = match.group(1).strip()

    if not contact_person:
        contact_person = llm_data.get("contact_person", "")

    # 6️⃣ OUTPUT ROW
    row = {
        "Company name": company,
        "Contacted date": current_email_date,
        "Extraction date": get_extraction_date(),
        "Summary of source content": llm_data.get("summary", ""),
        "Next steps": llm_data.get("next_steps", ""),
        "Last contact date": last_contact,
        "Next contact date": next_contact_final,
        "Contact person": contact_person,
        "Source document type": get_source_document_type(RAW_FILE_PATH),
        "Source directory / path": RAW_FILE_PATH
    }

    # 7️⃣ PRINT OUTPUT
    print("\n===== OUTPUT 1 =====")
    for k, v in row.items():
        print(f"{k}: {v}")

    # 8️⃣ SAVE TO EXCEL
    try:
        append_to_excel(row)
        print("\n✅ Output 1 saved")
    except PermissionError:
        print("\n❌ Close Excel file before running")
        return

    # 9️⃣ GENERATE OUTPUT 2
    try:
        generate_output2()
        print("✅ Output 2 generated")
    except Exception as e:
        print("❌ Output 2 error:", e)


if __name__ == "__main__":
    main()