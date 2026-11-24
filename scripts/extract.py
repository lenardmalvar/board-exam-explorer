# extract.py
# Reads every "Performance of Schools" PDF in the raw folder
# and saves the table as a CSV file in the clean folder.
import re
from pathlib import Path
import pandas as pd
import pdfplumber
RAW_FOLDER = Path("raw")
CLEAN_FOLDER = Path("clean")
CLEAN_FOLDER.mkdir(exist_ok=True)
# The 17 columns of the PRC table, in order, with short names
COLUMNS = [
    "seq_no", "school",
    "ft_passed", "ft_failed", "ft_cond", "ft_total", "ft_pct",   # first timers
    "rp_passed", "rp_failed", "rp_cond", "rp_total", "rp_pct",   # repeaters
    "ov_passed", "ov_failed", "ov_cond", "ov_total", "ov_pct",   # overall
]
NUMBER_COLUMNS = [c for c in COLUMNS if c not in ("seq_no", "school")]
def to_number(text):
    """Turn '1,404' into 1404 and '73.78%' into 73.78."""
    text = str(text).replace(",", "").replace("%", "").strip()
    return float(text)
def clean_name(text):
    """Join names split over 2-3 lines and tidy the spacing."""
    text = re.sub(r"\s+", " ", text)      # many spaces/line breaks -> one space
    text = re.sub(r"\s*-\s*", "-", text)  # "COLLEGE - PASIG" -> "COLLEGE-PASIG"
    return text.strip()
def read_pdf(pdf_path):
    """Return (school rows, the OVERALL TOTAL row) from one PDF."""
    school_rows = []
    total_row = None
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    first_cell = (row[0] or "").strip()
                    if first_cell.isdigit():            # a school row
                        school_rows.append(row)
                    elif first_cell == "OVERALL TOTAL": # the last row
                        total_row = row
    return school_rows, total_row
def process(pdf_path):
    # The file name tells us the exam and date, e.g. NURS1118-POS.pdf
    code = pdf_path.stem.split("-")[0]          # "NURS1118"
    exam = code[:-4]                            # "NURS"
    month = int(code[-4:-2])                    # 11
    year = 2000 + int(code[-2:])                # 2018
    rows, total_row = read_pdf(pdf_path)
    df = pd.DataFrame(rows, columns=COLUMNS)
    df["seq_no"] = df["seq_no"].astype(int)
    df["school"] = df["school"].apply(clean_name)
    for col in NUMBER_COLUMNS:
        df[col] = df[col].apply(to_number)
        if not col.endswith("_pct"):
            df[col] = df[col].astype(int)  # counts are whole numbers
    df.insert(0, "exam", exam)
    df.insert(1, "year", year)
    df.insert(2, "month", month)
    # ---------- Checks: does the data add up? ----------
    problems = []
    if df["seq_no"].tolist() != list(range(1, len(df) + 1)):
        problems.append("Some rows are missing (numbering has gaps).")
    for g in ("ft", "rp", "ov"):
        parts = df[f"{g}_passed"] + df[f"{g}_failed"] + df[f"{g}_cond"]
        bad = df[parts != df[f"{g}_total"]]
        if len(bad) > 0:
            problems.append(f"{len(bad)} rows where {g} passed+failed+cond != total")
    bad = df[df["ft_total"] + df["rp_total"] != df["ov_total"]]
    if len(bad) > 0:
        problems.append(f"{len(bad)} rows where first timers + repeaters != overall")
    if total_row is None:
        problems.append("Could not find the OVERALL TOTAL row.")
    else:
        expected = [to_number(x) for x in total_row[2:]]
        for col, value in zip(NUMBER_COLUMNS, expected):
            if col.endswith("_pct"):
                continue  # percentages are not added up
            if df[col].sum() != value:
                problems.append(f"Sum of {col} is {df[col].sum()}, PDF says {value}")
    out_file = CLEAN_FOLDER / f"{code}.csv"
    df.to_csv(out_file, index=False, encoding="utf-8-sig")
    print(f"{pdf_path.name}: {len(df)} schools -> {out_file}")
    if problems:
        for p in problems:
            print("   PROBLEM:", p)
    else:
        print("   All checks passed.")
    return df
# ---------- Run it on every PDF, then combine ----------
all_tables = []
for pdf_file in sorted(RAW_FOLDER.glob("*.pdf")):
    all_tables.append(process(pdf_file))
combined = pd.concat(all_tables, ignore_index=True)
combined.to_csv(CLEAN_FOLDER / "all_results.csv", index=False, encoding="utf-8-sig")
print(f"Combined file: {len(combined)} rows -> clean/all_results.csv")