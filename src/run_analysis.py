import pandas as pd
from models import run_logit 
from db import load_dataset, save_results
import os

# create the results folder if it does not exist yet
os.makedirs("results", exist_ok=True)

# survey name in the results, and its name in the database
files = {"YRBS 2023 (teens)": "yrbs",
         "HINTS 6 (adults)": "hints",
         "PATH youth": "path_youth",
         "PATH adult": "path_adult"}

# three models, each adding more control variables
models = {"1 social media only": ["frequent_social"],
          "2 plus sex and age": ["frequent_social", "female", "age"],
          "3 plus sleep": ["frequent_social", "female", "age", "enough_sleep"]}

all_results = []

for name in files:
    # load the survey from the database
    df = load_dataset(files[name])

    # turn sex into a number: 1 = female, 0 = male
    df["female"] = None
    df.loc[df["sex"] == "female", "female"] = 1
    df.loc[df["sex"] == "male", "female"] = 0

    for model_name in models:
        table = run_logit(df, models[model_name])
        table["dataset"] = name
        table["model"] = model_name
        all_results.append(table)

results = pd.concat(all_results)
results = results[["dataset", "model", "variable", "odds_ratio",
                   "ci_low", "ci_high", "p_value", "n"]]

# save every number
results.to_csv("results/odds_ratios.csv", index=False)

# save the same numbers to the database
save_results(results)

# print just the social media rows
main = results[results["variable"] == "frequent_social"]
print("odds ratio for frequent social media use")
for i in range(len(main)):
    row = main.iloc[i]
    print(row["dataset"], "|", row["model"], "| odds ratio",
          round(row["odds_ratio"], 2), "(", round(row["ci_low"], 2), "to",
          round(row["ci_high"], 2), ") | n =", row["n"])


