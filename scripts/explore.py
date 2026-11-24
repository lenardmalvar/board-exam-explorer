# explore.py
# A first look at the clean data.
import pandas as pd
df = pd.read_csv("clean/all_results.csv")
# 1. How many schools are in each exam?
print("Schools per exam:")
print(df.groupby(["exam", "year", "month"]).size())
print()
# 2. National first-timer passing rate for each exam
summary = df.groupby(["year", "month"])[["ft_passed", "ft_total"]].sum()
summary["ft_rate"] = (summary["ft_passed"] / summary["ft_total"] * 100).round(2)
print("First-timer passing rate, all schools combined:")
print(summary)
print()
# 3. Top 10 schools in Nov 2018 (only schools with 50+ first timers)
nov18 = df[(df["year"] == 2018) & (df["month"] == 11) & (df["ft_total"] >= 50)]
top = nov18.sort_values("ft_pct", ascending=False).head(10)
print("Top 10 in Nov 2018 (first timers, 50+ examinees):")
print(top[["school", "ft_total", "ft_pct"]].to_string(index=False))
print()
# 4. Which Nov 2014 names cannot be found in Nov 2018?
names_2014 = set(df[df["year"] == 2014]["school"])
names_2018 = set(df[(df["year"] == 2018) & (df["month"] == 11)]["school"])
missing = sorted(names_2014 - names_2018)
print(len(missing), "names from Nov 2014 are not in Nov 2018. First 10:")
for name in missing[:10]:
    print("  ", name)