from src.transcript.transcript_processor import process_all_transcripts
from src.transcript.transcript_excel_writer import append_transcript_excel

FOLDER_PATH = "data/transcripts"

def main():
    print("📂 Processing transcripts...\n")

    rows = process_all_transcripts(FOLDER_PATH)

    for row in rows:
        append_transcript_excel(row)

    print("✅ Transcript Excel updated")

if __name__ == "__main__":
    main()