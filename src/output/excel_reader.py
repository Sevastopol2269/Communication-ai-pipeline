import pandas as pd


def get_previous_last_contact(company_name: str,
                              file_path="data/output/output.xlsx",
                              current_date=None) -> str:
    try:
        # Read Excel
        df = pd.read_excel(file_path)

        # Check column exists
        if "Company name" not in df.columns or "Contacted date" not in df.columns:
            return ""

        # Filter by company
        company_rows = df[df["Company name"] == company_name]

        if company_rows.empty:
            return ""

        # Convert Last contact date to datetime (robust)
        company_rows["Contacted date"] = pd.to_datetime(
            company_rows["Contacted date"],
            errors="coerce",
            dayfirst=True
        )

        # Drop invalid dates
        company_rows = company_rows.dropna(subset=["Contacted date"])

        if company_rows.empty:
            return ""

        # 🔥 Convert current email date
        if current_date:
            current_date = pd.to_datetime(current_date, dayfirst=True)

            # 🔥 Keep ONLY past dates
            company_rows = company_rows[
                company_rows["Contacted date"] < current_date
            ]

        if company_rows.empty:
            return ""

        # Get latest past date
        latest_date = company_rows["Contacted date"].max()

        return latest_date.strftime("%d.%m.%Y")

    except Exception as e:
        print("Excel reader error:", e)
        return ""