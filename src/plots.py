import os
import pandas as pd
import matplotlib.pyplot as plt

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.makedirs("results/figures", exist_ok=True)

blue = "#257de0"
orange = "#f47230"
green = "#00b894"

files = {
    "YRBS (teens)": "data/clean/yrbs_cleaned.csv",
    "PATH Youth": "data/clean/path_youth_cleaned.csv",
    "PATH Adult": "data/clean/path_adult_cleaned.csv",
    "HINTS (adults)": "data/clean/hints6_cleaned.csv"
}

datasets = ["YRBS 2023 (teens)", "PATH youth", "PATH adult", "HINTS 6 (adults)"]
labels = list(files.keys())


# Chart 1: Odds ratios

results = pd.read_csv("results/odds_ratios.csv")
results = results[results["variable"] == "frequent_social"]

models = ["1 social media only", "2 plus sex and age", "3 plus sleep"]
colors = [blue, orange, green]

# names shown in the legend
names = ["Model 1: social media only", "Model 2: plus sex and age", "Model 3: plus sleep"]

plt.figure(figsize=(8, 5))

for i in range(3):
    data = results[results["model"] == models[i]]

    for j in range(4):
        row = data[data["dataset"] == datasets[j]].iloc[0]
        y = j + (i - 1) * 0.22
        plt.plot([row["ci_low"], row["ci_high"]], [y, y], color=colors[i])

        # label only the first dot of each model so the legend has one entry per model
        if j == 0:
            plt.plot(row["odds_ratio"], y, "o", color=colors[i], label=names[i])
        else:
            plt.plot(row["odds_ratio"], y, "o", color=colors[i])

# dashed line at 1 means no difference between the two groups
plt.axvline(1, color="gray", linestyle="--")
plt.text(1.01, -0.45, "no difference", color="gray")

plt.yticks(range(4), labels)
plt.ylim(3.7, -0.6)
plt.xlabel("Odds ratio (95% confidence interval)")
plt.title("Frequent social media use and odds of reporting depression")
plt.grid(axis="x")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig("results/figures/odds_ratios.png")
plt.close()


# Chart 2: Depression by social media use

less = []
more = []

for file in files.values():
    df = pd.read_csv(file)
    less.append(df[df["frequent_social"] == 0]["depressed"].mean() * 100)
    more.append(df[df["frequent_social"] == 1]["depressed"].mean() * 100)

plt.figure(figsize=(8, 5))

plt.bar([i - 0.2 for i in range(4)], less, 0.36, color=blue, label="Less frequent users")
plt.bar([i + 0.2 for i in range(4)], more, 0.36, color=orange, label="Frequent or high users")

for i in range(4):
    plt.text(i - 0.2, less[i] + 1, str(round(less[i], 1)) + "%", ha="center")
    plt.text(i + 0.2, more[i] + 1, str(round(more[i], 1)) + "%", ha="center")

plt.xticks(range(4), labels)

# extra room at the top so the legend does not cover a label
plt.ylim(0, 62)

plt.ylabel("Percent reporting depression (unweighted)")
plt.title("Depression by social media use in each dataset")
plt.legend(loc="upper right")
plt.tight_layout()
plt.savefig("results/figures/depression_by_social_media.png")
plt.close()


# Chart 3: Depression by hours of use

youth = pd.read_csv(files["PATH Youth"])
adult = pd.read_csv(files["PATH Adult"])

# people who do not use social media (-1) are counted as none (1)
youth["social_code"] = youth["social_code"].replace(-1, 1)
adult["social_code"] = adult["social_code"].replace(-1, 1)

youth_rates = youth.groupby("social_code")["depressed"].mean() * 100
adult_rates = adult.groupby("social_code")["depressed"].mean() * 100

hours = ["None", "Half hour\nor less", "1 hour", "2 hours", "3 hours",
         "4 hours", "5 hours", "6 hours", "7 hours\nor more"]

plt.figure(figsize=(9, 5))

plt.plot(youth_rates.index, youth_rates.values, "-o", color=blue, label="PATH Youth (12 to 17)")
plt.plot(adult_rates.index, adult_rates.values, "-o", color=orange, label="PATH Adult (18 and older)")

plt.xticks(range(1, 10), hours)
plt.xlabel("Time on social media on an average weekday")
plt.ylabel("Percent reporting depression (unweighted)")
plt.title("Depression by hours of social media use, teens and adults")
plt.legend()
plt.tight_layout()
plt.savefig("results/figures/path_hours.png")
plt.close()


# Chart 4: Prediction scores

scores = pd.read_csv("results/prediction_scores.csv")

models = ["logistic regression", "gradient boosting"]
colors = [blue, orange]

# names shown in the legend
names = ["Logistic regression", "Gradient boosting"]

plt.figure(figsize=(8, 5))

for i in range(2):
    data = scores[scores["model"] == models[i]]

    for j in range(4):
        row = data[data["dataset"] == datasets[j]].iloc[0]
        y = j + (i - 0.5) * 0.24

        # label only the first dot of each model so the legend has one entry per model
        if j == 0:
            plt.plot(row["auc"], y, "o", color=colors[i], label=names[i])
        else:
            plt.plot(row["auc"], y, "o", color=colors[i])

        plt.text(row["auc"] + 0.008, y, round(row["auc"], 2))

# dashed line at 0.5 means random guessing
plt.axvline(0.5, color="gray", linestyle="--")
plt.text(0.505, -0.45, "random guessing", color="gray")

plt.yticks(range(4), labels)
plt.ylim(3.7, -0.6)
plt.xlim(0.45, 1.0)
plt.xlabel("AUC from 5-fold cross-validation")
plt.title("How well the models predict depression")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig("results/figures/prediction_scores.png")
plt.close()

print("Charts saved! Check the results folder for graphs.")