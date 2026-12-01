# suggest_matches.py
# GOAL: Find pairs of school names that MIGHT be the same school,
#       and save them in a file so a human (you) can decide.

# ---------- 1. Load the tools ----------
import itertools                # gives us "every possible pair" of a list
import re                       # "regular expressions": find patterns in text
from difflib import SequenceMatcher   # measures how similar two texts are
from pathlib import Path        # works with folders and file paths
import pandas as pd             # tables (DataFrames)

# ---------- 2. Settings you can change ----------
SIMILAR_ENOUGH = 0.75           # 0 = nothing alike, 1 = exactly the same
REVIEW_FILE = Path("schools/review.csv")
# ---------- 3. Safety: never overwrite your decisions ----------
# If review.csv already exists, you may have typed YES/NO in it.
# So we stop here instead of erasing your work.
if REVIEW_FILE.exists():
    print("schools/review.csv already exists. Rename or delete it first.")
    raise SystemExit        # this means "stop the script now"
# ---------- 4. Load the data from Part 1 ----------
df = pd.read_csv("clean/all_results.csv")
# Make one label per exam, like "NURS-2018-11"
df["exam_id"] = (
    df["exam"] + "-" + df["year"].astype(str) + "-" + df["month"].astype(str)
)
# ---------- 5. For each school name, list the exams it appears in ----------
# This creates a DICTIONARY: name -> set of exams
# Example: {"ABRA VALLEY COLLEGE": {"NURS-2014-11", "NURS-2018-6", ...}}
exams_of = {}
for name, exam_id in zip(df["school"], df["exam_id"]):
    if name not in exams_of:          # first time we see this name?
        exams_of[name] = set()        # make an empty set for it
    exams_of[name].add(exam_id)       # add this exam to its set
names = sorted(exams_of)              # all unique names, A to Z
print(len(names), "different school names found.")
# ---------- 6. A small helper: the first two words of a name ----------
def first_two_words(name):
    words = re.findall(r"[A-Z0-9']+", name.upper())  # split into words
    return " ".join(words[:2])                       # keep the first two
# ---------- 7. Compare every pair of names ----------
suggestions = []                      # empty list; we'll add rows to it
for name_a, name_b in itertools.combinations(names, 2):
    # RULE 1: If both names appear in the SAME exam, they are two
    # different schools (one school can't be listed twice). Skip.
    if exams_of[name_a] & exams_of[name_b]:     # "&" = what they share
        continue                                # skip to the next pair
    # How similar are the two names? (a number from 0 to 1)
    similarity = SequenceMatcher(None, name_a, name_b).ratio()
    # RULE 2: Suggest the pair if the names are very similar,
    # OR if they start with the same two words.
    same_start = first_two_words(name_a) == first_two_words(name_b)
    if similarity >= SIMILAR_ENOUGH or same_start:
        suggestions.append({
            "name_a": name_a,
            "name_b": name_b,
            "similarity": round(similarity, 2),
            "same_school": "",                  
            # YOU fill this in later
        })

# ---------- 8. Save the suggestions for you to review ----------
review = pd.DataFrame(suggestions)
review = review.sort_values("similarity", ascending=False)
REVIEW_FILE.parent.mkdir(exist_ok=True)         
# make the "schools" folder
review.to_csv(REVIEW_FILE, index=False, encoding="utf-8-sig")
print(len(review), "possible matches saved to", REVIEW_FILE)
print("Next: open it and type YES or NO in the same_school column.")