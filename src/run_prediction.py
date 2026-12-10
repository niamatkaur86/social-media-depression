# run prediction
# runs the prediction models on each cleaned dataset
# saves the cross-validation scores and feature importance to the results folder
# also trains on PATH youth and tests on PATH adult, and the reverse

import os
import pandas as pd
from predict import score_models, feature_importance, train_and_test
from db import load_dataset

# create the results folder if it does not exist yet
os.makedirs("results", exist_ok=True)

# survey name in the results, and its name in the database
files = {"YRBS 2023 (teens)": "yrbs",
         "HINTS 6 (adults)": "hints",
         "PATH youth": "path_youth",
         "PATH adult": "path_adult"}

# features available in each dataset
features = {"YRBS 2023 (teens)": ["frequent_social", "female", "age",
                                  "enough_sleep", "active", "cyberbullied"],
            "HINTS 6 (adults)": ["frequent_social", "female", "age",
                                 "enough_sleep", "active"],
            "PATH youth": ["frequent_social", "female", "age", "enough_sleep"],
            "PATH adult": ["frequent_social", "female", "age", "enough_sleep"]}

all_scores = []
all_importance = []

# cross-validation within each dataset
for name in files:
    # load the survey from the database
    df = load_dataset(files[name])

    scores = score_models(df, features[name])
    scores["dataset"] = name
    all_scores.append(scores)

    importance = feature_importance(df, features[name])
    importance["dataset"] = name
    all_importance.append(importance)

# save the scores
scores = pd.concat(all_scores)
scores = scores[["dataset", "model", "auc", "pr_auc", "pr_auc_baseline", "n"]]
scores.to_csv("results/prediction_scores.csv", index=False)

# save the feature importance
importance = pd.concat(all_importance)
importance = importance[["dataset", "feature", "logistic_odds_ratio", "boosting_importance"]]
importance.to_csv("results/feature_importance.csv", index=False)

print("cross-validation scores")
for i in range(len(scores)):
    row = scores.iloc[i]
    print(row["dataset"], "|", row["model"], "| AUC", round(row["auc"], 3),
          "| PR-AUC", round(row["pr_auc"], 3),
          "| PR-AUC baseline", round(row["pr_auc_baseline"], 3), "| n =", row["n"])

print("")
print("feature importance")
for i in range(len(importance)):
    row = importance.iloc[i]
    print(row["dataset"], "|", row["feature"], "| odds ratio",
          round(row["logistic_odds_ratio"], 2), "| boosting importance",
          round(row["boosting_importance"], 3))

# train on one PATH age group, test on the other
# age is left out here because the youth and adult files use different age ranges
path_features = ["frequent_social", "female", "enough_sleep"]
youth = load_dataset(files["PATH youth"])
adult = load_dataset(files["PATH adult"])

youth_to_adult = train_and_test(youth, adult, path_features)
youth_to_adult["direction"] = "train on youth, test on adult"

adult_to_youth = train_and_test(adult, youth, path_features)
adult_to_youth["direction"] = "train on adult, test on youth"

# save the cross-age scores
cross = pd.concat([youth_to_adult, adult_to_youth])
cross = cross[["direction", "model", "auc", "pr_auc", "pr_auc_baseline", "n"]]
cross.to_csv("results/path_cross_age_scores.csv", index=False)

print("")
print("PATH cross-age test")
for i in range(len(cross)):
    row = cross.iloc[i]
    print(row["direction"], "|", row["model"], "| AUC", round(row["auc"], 3),
          "| PR-AUC", round(row["pr_auc"], 3),
          "| PR-AUC baseline", round(row["pr_auc_baseline"], 3), "| n =", row["n"])


