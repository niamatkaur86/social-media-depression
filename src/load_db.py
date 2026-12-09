# load database
# creates the PostgreSQL tables and loads the cleaned datasets and the variable map
# run this after the cleaning scripts

import pandas as pd
import psycopg2

# connection settings (change these to match your PostgreSQL setup, change username)
conn = psycopg2.connect(dbname="social_media_depression", user="shubikshamurali",
                        password="", host="localhost", port=5432)
cur = conn.cursor()

# create the tables
sql = open("sql/create_tables.sql").read()
cur.execute(sql)


# loads one csv file into one table
def load_table(file, table):
    df = pd.read_csv(file)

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


load_table("data/clean/yrbs_cleaned.csv", "yrbs")
load_table("data/clean/hints6_cleaned.csv", "hints")
load_table("data/clean/path_youth_cleaned.csv", "path_youth")
load_table("data/clean/path_adult_cleaned.csv", "path_adult")
load_table("docs/variable_map.csv", "variable_map")

# save the changes and close the connection
conn.commit()
cur.close()
conn.close()
print("database loaded")

