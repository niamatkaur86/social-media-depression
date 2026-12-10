# load database
# creates the PostgreSQL tables and loads the cleaned datasets and the variable map
# run this after the cleaning scripts

import pandas as pd
from db import get_connection

# connect to the database (settings are in db.py, uses your computer's username)
conn = get_connection()
cur = conn.cursor()

# create the tables
sql = open("sql/create_tables.sql").read()
cur.execute(sql)


# loads one table of data into one database table
def load_table(df, table):
    # turn missing values into None so they are stored as NULL
    df = df.astype(object).where(df.notnull(), None)

    # build an insert statement with one placeholder per column
    columns = list(df.columns)
    placeholders = ", ".join(["%s"] * len(columns))
    query = ("INSERT INTO " + table + " (" + ", ".join(columns) + ") VALUES ("
             + placeholders + ")")

    rows = df.values.tolist()
    cur.executemany(query, rows)
    print(table, "loaded", len(rows), "rows")


# info for each survey
# id, name, full name, source, year, age group, raw rows, cleaned file
surveys = [
    [1, "yrbs", "YRBS 2023 (teens)", "CDC", 2023, "teen", 20103,
     "data/clean/yrbs_cleaned.csv"],
    [2, "hints", "HINTS 6 (adults)", "National Cancer Institute", 2022, "adult", 6252,
     "data/clean/hints6_cleaned.csv"],
    [3, "path_youth", "PATH youth", "ICPSR", 2021, "teen", 5652,
     "data/clean/path_youth_cleaned.csv"],
    [4, "path_adult", "PATH adult", "ICPSR", 2021, "adult", 30516,
     "data/clean/path_adult_cleaned.csv"]
]

for s in surveys:
    df = pd.read_csv(s[7])

    # add the survey to the datasets table
    cur.execute("INSERT INTO datasets (dataset_id, name, full_name, source, survey_year, "
                "age_group, raw_rows, clean_rows) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (s[0], s[1], s[2], s[3], s[4], s[5], s[6], len(df)))

    # age group is already in the datasets table, so drop it here
    df = df.drop(columns=["age_group"])

    # tag each person with their survey id
    df["dataset_id"] = s[0]
    load_table(df, "respondents")


# finds the survey id for a dataset name in the variable map
def find_dataset_id(text):
    text = str(text).lower()
    if "yrbs" in text:
        return 1
    if "hints" in text:
        return 2
    if "youth" in text:
        return 3
    if "adult" in text:
        return 4
    return None


# load the variable map
vmap = pd.read_csv("docs/variable_map.csv")

# swap the dataset name for the survey id
vmap["dataset_id"] = None
for i in range(len(vmap)):
    vmap.loc[i, "dataset_id"] = find_dataset_id(vmap.loc[i, "dataset"])

# should print 0, otherwise a dataset name was not recognized
print("variable map rows with no survey match:", vmap["dataset_id"].isnull().sum())

vmap = vmap.drop(columns=["dataset"])
load_table(vmap, "variable_map")

# save the changes and close the connection
conn.commit()
cur.close()
conn.close()
print("database loaded")