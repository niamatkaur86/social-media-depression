# cutoff check
# goal: see if our PATH results change when "high social media use" is defined differently
# main analysis uses about 3+ hrs/day, here we also try 2+ and 4+ hrs
# if the odds ratios stay above 1 for every cutoff, the result does not depend on our choice

import os
import pandas as pd
from models import run_logit
from db import load_dataset

# make the results folder if it is missing
os.makedirs("results", exist_ok=True)

# survey name in the results, and its name in the database
files = {"PATH youth": "path_youth",
         "PATH adult": "path_adult"}

# hrs codes to try as the cutoff, w/ a label for each
# code 4 = about 2 hrs, 5 = about 3 hrs (our main cutoff), 6 = about 4 hrs
cutoffs = {4: "2+ hours", 5: "3+ hours (main)", 6: "4+ hours"}

# same controls as model 3 in the main analysis
predictors = ["frequent_social", "female", "age", "enough_sleep"]

all_results = []

for name in files:
    # load the survey from the database
    df = load_dataset(files[name])

    # turn sex into a number (1 = female, 0 = male)
    df["female"] = None
    df.loc[df["sex"] == "female", "female"] = 1
    df.loc[df["sex"] == "male", "female"] = 0

    for code in cutoffs:
        # redo the high use column w/ this cutoff
        # non-users have code -1, so they stay at 0
        df["frequent_social"] = 0
        df.loc[df["social_code"] >= code, "frequent_social"] = 1

        # % of people counted as high use under this cutoff
        share = df["frequent_social"].mean() * 100

        # rerun the weighted regression and keep the social media row
        table = run_logit(df, predictors)
        table = table[table["variable"] == "frequent_social"].copy()
        table["dataset"] = name
        table["cutoff"] = cutoffs[code]
        table["percent_high_use"] = share
        all_results.append(table)

results = pd.concat(all_results)
results = results[["dataset", "cutoff", "percent_high_use", "odds_ratio",
                   "ci_low", "ci_high", "p_value", "n"]]

# save every number so the report can cite the file
results.to_csv("results/cutoff_check.csv", index=False)

# print one line per dataset and cutoff
print("odds ratio for high social media use, by cutoff")
for i in range(len(results)):
    row = results.iloc[i]
    print(row["dataset"], "|", row["cutoff"], "|", round(row["percent_high_use"], 1),
          "% high use | odds ratio", round(row["odds_ratio"], 2),
          "(", round(row["ci_low"], 2), "to", round(row["ci_high"], 2), ") | n =", row["n"])

