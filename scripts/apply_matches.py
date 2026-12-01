# apply_matches.py
# GOAL: Use your YES decisions in schools/review.csv to give every
#       school ONE standard name across all exams and years.

# ---------- 1. Load the tools ----------
from pathlib import Path
import pandas as pd

# ---------- 2. Load the results and your decisions ----------
df = pd.read_csv("clean/all_results.csv")
review = pd.read_csv("schools/review.csv")


# ---------- 3. Keep only the pairs you marked YES ----------
# fillna("") turns empty cells into empty text, so .str works on them.
# .str.strip().str.upper() means "remove spaces, make CAPITAL", so
# "yes", " Yes " and "YES" all count.
answers = review["same_school"].fillna("").str.strip().str.upper()
yes_pairs = review[answers == "YES"]
print(len(yes_pairs), "pairs marked YES.")


# ---------- 4. Find when each name was LAST used ----------
# year 2018, month 11 -> 201811. Bigger number = more recent.
df["when"] = df["year"] * 100 + df["month"]
last_used = df.groupby("school")["when"].max()   # name -> latest "when"


# ---------- 5. Build the lookup: old name -> newer name ----------
# We keep the NEWEST name as the standard name, because that is the
# name people know the school by today.
lookup = {}
for _, row in yes_pairs.iterrows():         # go through each YES row
    a = row["name_a"]
    b = row["name_b"]
    if last_used[a] > last_used[b]:         # is name_a the newer one?
        lookup[b] = a                       # then old b -> new a
    else:
        lookup[a] = b                       # otherwise old a -> new b


# ---------- 6. A helper that follows the chain to the final name ----------
# Example: A -> B and B -> C means A's final name is C.
def standard_name(name):
    steps = 0
    while name in lookup and steps < 10:    # keep following the arrows
        name = lookup[name]
        steps += 1                          # (stop after 10, just in case)
    return name


# ---------- 7. Add the standard name as a new column ----------
df["school_std"] = df["school"].apply(standard_name)
df = df.drop(columns=["when"])              # we don't need "when" anymore


# ---------- 8. Save the final results ----------
Path("final").mkdir(exist_ok=True)
df.to_csv("final/results.csv", index=False, encoding="utf-8-sig")


# ---------- 9. Save a list of schools (one row per school) ----------
# A helper that joins all the names a school used: "A | B"
def join_names(names):
    return " | ".join(sorted(set(names)))
df["when"] = df["year"].astype(str) + "-" + df["month"].astype(str).str.zfill(2)
schools = df.groupby("school_std").agg(
first_seen=("when", "min"),             
# earliest exam
last_seen=("when", "max"),              
exams=("when", "nunique"),              
names_used=("school", join_names),      
# latest exam
# how many exams
# every name it used
).reset_index()
schools.to_csv("schools/school_list.csv", index=False, encoding="utf-8-sig")
# ---------- 10. Show what happened ----------
print("Names before:", df["school"].nunique())
print("Schools after:", df["school_std"].nunique())
print("Saved final/results.csv and schools/school_list.csv")
print()
print("Merged names:")
for old in sorted(lookup):
    print("  ", old, "->", standard_name(old))