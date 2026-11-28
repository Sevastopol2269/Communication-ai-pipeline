import pandas as pd

INPUT_FILE = "data/output/output.xlsx"
OUTPUT_SHEET = "Output2"


def generate_output2():
    df = pd.read_excel(INPUT_FILE)

    # Convert dates safely
    df["Extraction date"] = pd.to_datetime(df["Extraction date"], errors="coerce")

    df = df.sort_values(by="Extraction date")

    output_rows = []

    for company, group in df.groupby("Company name"):
        group = group.sort_values(by="Extraction date")

        # 🧾 Summary aggregation
        summaries = []
        for _, row in group.iterrows():
            if pd.notna(row["Summary of source content"]):
                date_str = (
                    row["Extraction date"].strftime('%d/%m/%Y')
                    if pd.notna(row["Extraction date"])
                    else ""
                )
                summaries.append(f"{date_str}: {row['Summary of source content']}")

        summary_text = "\n".join(summaries)

        # 📌 Next steps aggregation
        steps = []
        for _, row in group.iterrows():
            if pd.notna(row["Next steps"]):
                date_str = (
                    row["Extraction date"].strftime('%d/%m/%Y')
                    if pd.notna(row["Extraction date"])
                    else ""
                )
                steps.append(f"{date_str}: {row['Next steps']}")

        steps_text = "\n".join(steps)

        # 📅 Latest dates (safe)
        last_contact_series = pd.to_datetime(
            group["Last contact date"], errors="coerce", dayfirst=True
        ).dropna()

        next_contact_series = pd.to_datetime(
            group["Next contact date"], errors="coerce", dayfirst=True
        ).dropna()

        last_contact = (
            last_contact_series.iloc[-1].strftime('%d.%m.%Y')
            if not last_contact_series.empty
            else ""
        )

        next_contact = (
            next_contact_series.iloc[-1].strftime('%d.%m.%Y')
            if not next_contact_series.empty
            else ""
        )

        output_rows.append({
            "Company name": company,
            "Summary from interactions with other companies": summary_text,
            "Next steps": steps_text,
            "Last contact date": last_contact,
            "Next contact date": next_contact
        })

    output_df = pd.DataFrame(output_rows)

    with pd.ExcelWriter(INPUT_FILE, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        output_df.to_excel(writer, sheet_name=OUTPUT_SHEET, index=False)

    print("✅ Output 2 sheet generated successfully!")