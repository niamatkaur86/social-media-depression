# database helpers
# shared code for connecting to PostgreSQL, loading a survey, and saving results
# other scripts import from this file, it is not run on its own

import getpass
import pandas as pd
import psycopg2


# connects to the project database
# uses your computer's username, so no name or password is saved in the code
def get_connection():
    conn = psycopg2.connect(dbname="social_media_depression", user=getpass.getuser(),
                            host="localhost", port=5432)
    return conn


# loads one survey from the database into a table
# name is yrbs, hints, path_youth, or path_adult
def load_dataset(name):
    conn = get_connection()
    cur = conn.cursor()

    # join respondents to datasets to pick one survey and get its age group
    query = """
        SELECT d.age_group, r.age, r.sex, r.frequent_social, r.social_code,
               r.depressed, r.enough_sleep, r.active, r.cyberbullied, r.weight
        FROM respondents r
        JOIN datasets d ON r.dataset_id = d.dataset_id
        WHERE d.name = %s
        ORDER BY r.respondent_id
    """
    cur.execute(query, (name,))
    rows = cur.fetchall()

    # get the column names from the query
    columns = []
    for col in cur.description:
        columns.append(col[0])

    cur.close()
    conn.close()

    df = pd.DataFrame(rows, columns=columns)

    # make the number columns numeric (empty values become NaN)
    number_cols = ["age", "frequent_social", "social_code", "depressed",
                   "enough_sleep", "active", "cyberbullied", "weight"]
    for col in number_cols:
        df[col] = pd.to_numeric(df[col])

    return df


# saves the regression results into the results table
def save_results(results):
    conn = get_connection()
    cur = conn.cursor()

    # look up the id for each survey name
    cur.execute("SELECT full_name, dataset_id FROM datasets")
    ids = {}
    for row in cur.fetchall():
        ids[row[0]] = row[1]

    # clear old results so reruns do not add duplicates
    cur.execute("DELETE FROM results")

    query = ("INSERT INTO results (dataset_id, model, variable, odds_ratio, ci_low, "
             "ci_high, p_value, n) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)")

    # insert one row at a time
    for i in range(len(results)):
        row = results.iloc[i]
        values = (ids[row["dataset"]], row["model"], row["variable"],
                  float(row["odds_ratio"]), float(row["ci_low"]), float(row["ci_high"]),
                  float(row["p_value"]), int(row["n"]))
        cur.execute(query, values)

    # save the changes and close the connection
    conn.commit()
    cur.close()
    conn.close()
    print("results saved to database:", len(results), "rows")