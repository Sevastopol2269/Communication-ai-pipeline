import pandas as pd
import os
from pathlib import Path

EXCEL_PATH = Path("data/output/output.xlsx")


def append_to_excel(row):
    df_new = pd.DataFrame([row])

    if os.path.exists(EXCEL_PATH):
        df_existing = pd.read_excel(EXCEL_PATH)

        # 🔥 Ensure same column order
        df_new = df_new.reindex(columns=df_existing.columns)

        df_final = pd.concat([df_existing, df_new], ignore_index=True)
    else:
        df_final = df_new

    df_final.to_excel(EXCEL_PATH, index=False)