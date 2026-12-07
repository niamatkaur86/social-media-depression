import pandas as pd 

# summary stats 
# reads the four cleaned datasets and prints unweighted summary statistics
# for each one: row count, percent frequent social media use, percent depressed, percent with enough sleep,
# percent depressed by social media use, and missing values per column

files = ["data/clean/yrbs_cleaned.csv",
         "data/clean/hints6_cleaned.csv",
         "data/clean/path_adult_cleaned.csv",
         "data/clean/path_youth_cleaned.csv"]

for f in files:
    df = pd.read_csv(f)

    print("")
    print(f)
    print("rows:", len(df))

    # percent of people in each group
    print("percent frequent social:", round(df["frequent_social"].mean() * 100, 1))
    print("percent depressed:", round(df["depressed"].mean() * 100, 1))
    print("percent enough sleep:", round(df["enough_sleep"].mean() * 100, 1))

    # percent depressed among frequent users and among everyone else
    print("percent depressed by frequent_social (0 = no, 1 = yes):")
    print(round(df.groupby("frequent_social")["depressed"].mean() * 100, 1))

    # missing values per column
    print("missing values:")
    print(df.isnull().sum())