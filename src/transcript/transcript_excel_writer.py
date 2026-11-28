import pandas as pd
import os

FILE = "data/output/transcript_output.xlsx"


def append_transcript_excel(row):
    df_new = pd.DataFrame([row])

    # If file exists → check duplicates
    if os.path.exists(FILE):
        df_existing = pd.read_excel(FILE)

        # ✅ IMPORTANT: Skip if already processed
        if row["File name"] in df_existing["File name"].values:
            print(f"⏭️ Skipping already processed file: {row['File name']}")
            return

        df_final = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_final = df_new

    df_final.to_excel(FILE, index=False)