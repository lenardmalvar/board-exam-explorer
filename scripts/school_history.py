# school_history.py
# GOAL: Show one school's results across all exams.

import pandas as pd
SEARCH = "BUKIDNON"        # SEARCH HERE HEHEHE

# <- change this to any word in a school's name
df = pd.read_csv("final/results.csv")

# Keep rows whose standard name CONTAINS the search word
found = df[df["school_std"].str.contains(SEARCH, case=False)]

# The columns we want to see
columns = ["year", "month", "ft_total", "ft_pct", "ov_total", "ov_pct"]

# The search word may match several schools, so show each one separately.
# groupby gives us (name, that school's rows), one school at a time.
for name, rows in found.groupby("school_std"):
    print(name)                                   
# the school's name

rows = rows.sort_values(["year", "month"])    

# oldest exam first
print(rows[columns].to_string(index=False))   # the table, no row numbers
print()                                       

# an empty line between schools