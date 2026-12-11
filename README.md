
# 📱 Social Media Use and Depression: Teens vs. Adults

## 👋 Hi!

Welcome to our CS 210 final project. We're Niamat Kaur, Yasser Maarouf, and Shubiksha Murali

Everyone talks about what social media does to teenagers. We wanted to
know if the same pattern shows up in **adults** too.

**Our question:** is social media use linked to depression, and is that
link different for teens than for adults?

The tricky part is that no single recent survey asks both age groups the
same questions. So we took **four national survey files**, cleaned each
one separately, stored them in **one PostgreSQL database**, ran the same
analysis on each, and compared the results side by side.

> [!NOTE]
> This project shows **associations** in survey data. It does not show
> that social media causes depression, and nothing here is medical advice.

## 📊 The datasets

| Dataset | Who | Rows after cleaning |
|---|---|---|
| **YRBS 2023** | High school students | 15,075 |
| **HINTS 6** (2022) | Adults | 5,873 |
| **PATH Wave 6 Youth** | Ages 12 to 17 | 5,566 |
| **PATH Wave 6 Adult** | Adults | 29,418 |

> [!IMPORTANT]
> **The data is not in this repository.** You can download each file from
> its source using the table below. To save time, the YRBS and HINTS files
> are also in our
> [Google Drive folder](https://drive.google.com/drive/folders/1UIBH5ANO4JqSfxn5ncjIHiw2rPsUaWaf?usp=sharing),(Rutgers email access only)
> The PATH files cannot be shared under the ICPSR
> terms of use, so those come from ICPSR. It's free.

### Where to get the files (alternative to Google Drive link)

Put the files in `data/raw/` with these exact names.

| File name | Download from |
|---|---|
| `XXH2023_YRBS_Data.mdb` | [CDC YRBS data](https://www.cdc.gov/yrbs/data/index.html), national high school data, **Access** format |
| `hints6_public.dta` | [HINTS data](https://hints.cancer.gov/data/download-data.aspx), HINTS 6, **Stata** format |
| `36498-6001-Data.dta` | [ICPSR 36498](https://www.icpsr.umich.edu/web/NAHDAP/studies/36498), DS6001 (adult), **Stata** |
| `36498-6002-Data.dta` | same page, DS6002 (youth) |
| `36498-6221-Data.dta` | same page, DS6221 (adult weights) |
| `36498-6222-Data.dta` | same page, DS6222 (youth weights) |

> [!TIP]
> **About the YRBS file.** The CDC provides it as an Access file (`.mdb`),
> which has to be converted to CSV before cleaning.
> Put `XXH2023_YRBS_Data.mdb` in `data/raw/` and
> run `python3 src/convert_yrbs.py`. This creates `data/raw/yrbs2023.csv`.

## 🗂️ What's in this repo

```
data/raw/        raw survey files (you add these)
data/clean/      cleaned files made by the cleaning scripts
docs/            variable_map.csv, how each survey question became a shared variable
sql/             create_tables.sql and queries.sql
src/             all Python scripts
src/checks/      scripts that check the raw and cleaned data
results/         output tables and figures
```

## 🛠️ Setup

Run every command from the project folder.

**1️⃣ Get the code**

```
git clone https://github.com/niamatkaur86/social-media-depression.git
cd social-media-depression
```

**2️⃣ Install the Python packages** (Python 3.9 or newer)

```
python3 -m pip install -r requirements.txt
```

**3️⃣ Install and start PostgreSQL**

On a Mac, install [Postgres.app](https://postgresapp.com) and open it so
it shows **Running**. On other systems, install PostgreSQL and start the
server.

**4️⃣ Create an empty database**

```
createdb social_media_depression
```

> [!TIP]
> On a Mac, if `createdb` is not found, use the full path:
> `/Applications/Postgres.app/Contents/Versions/latest/bin/createdb social_media_depression`
>
> If it says the database already exists, that is fine. Move on to the next step.

**5️⃣ Add the data**

```
mkdir -p data/raw data/clean
```

Then put the raw files in `data/raw/`.

## ▶️ How to run

Run these **in order**. Each step needs the one before it.

### 🧹 Step 1. Clean the data

```
python3 src/convert_yrbs.py
python3 src/clean_yrbs.py
python3 src/clean_hints.py
python3 src/clean_path.py
```

Each script prints `rows before` and `rows after`. The cleaned files should
have 15,075 (YRBS), 5,873 (HINTS), 29,418 (PATH adult), and 5,566 (PATH
youth) rows. `clean_hints.py` prints a `UnicodeWarning` about text
encoding, which is harmless.

### 🗄️ Step 2. Load the database

```
python3 src/load_db.py
```

This loads about 56,000 rows and takes up to a minute. You should see:

```
respondents loaded 15075 rows
respondents loaded 5873 rows
respondents loaded 5566 rows
respondents loaded 29418 rows
variable map rows with no survey match: 0
variable_map loaded 35 rows
database loaded
```

### 📈 Step 3. Run the analysis

```
python3 src/run_analysis.py
python3 src/run_prediction.py
python3 src/cutoff_check.py
python3 src/plots.py
```

`run_prediction.py` takes a minute or two. `run_analysis.py` should start
with `results saved to database: 44 rows`.

> [!TIP]
> **Where are the charts?** `plots.py` does not open any windows. It saves
> the charts as images in `results/figures/` and prints `Charts saved!`
> when it is done. On a Mac, run `open results/figures` to see them.

### 🔍 Step 4. Run the SQL queries

Run this after Step 3, since the last query reads the regression results.

```
psql social_media_depression -f sql/queries.sql
```

> [!TIP]
> On a Mac, if `psql` is not found, use the full path:
> `/Applications/Postgres.app/Contents/Versions/latest/bin/psql social_media_depression -f sql/queries.sql`
>
> If the output stops at a `:` or `(END)`, press the space bar to see more
> or `q` to move on.

### 💬 Bonus. Try the interactive estimate

```
python3 src/interactive.py
```

Answer four questions and see what share of similar survey respondents
reported depression.

> [!WARNING]
> The interactive tool shows **survey patterns only**. It is not a medical
> assessment and cannot tell you whether you have depression.

## 🧩 What each script does

| Script | What it does |
|---|---|
| `convert_yrbs.py` | Converts the YRBS Access file to CSV |
| `clean_yrbs.py`, `clean_hints.py`, `clean_path.py` | Clean each survey and recode it to the shared variables |
| `db.py` | Shared database code: connect, load a survey, save results |
| `load_db.py` | Creates the tables and loads the cleaned data and variable map |
| `models.py` | Survey-weighted logistic regression |
| `run_analysis.py` | Runs three regression models on each survey |
| `predict.py` | Prediction models and cross-validation |
| `run_prediction.py` | Runs the prediction models and the PATH cross-age test |
| `cutoff_check.py` | Reruns the PATH regression with 2, 3, and 4 hour cutoffs |
| `plots.py` | Makes the charts |
| `interactive.py` | Interactive estimate |
| `checks/` | Checks on the raw files, answer labels, variable map, and summary statistics |

## 🗄️ The database

| Table | One row per | What's in it |
|---|---|---|
| **`datasets`** | survey | name, source, year, age group, row counts |
| **`respondents`** | person | age, sex, social media use, depression, sleep, survey weight |
| **`variable_map`** | variable per survey | raw column, question, recoding rule |
| **`results`** | regression estimate | model, variable, odds ratio, confidence interval |

`respondents`, `variable_map`, and `results` each link to `datasets`
through `dataset_id`. The view **`depression_by_use`** gives the percent
depressed by social media use in each survey.

The analysis scripts **read their data from the database**, and
`run_analysis.py` **writes the odds ratios back** into `results`.
`sql/queries.sql` has eleven queries, each with a comment saying what it
shows.

## 📁 What you get out

| File | Contents |
|---|---|
| `results/odds_ratios.csv` | Odds ratios and confidence intervals for every model |
| `results/prediction_scores.csv` | AUC and PR-AUC for each model and survey |
| `results/feature_importance.csv` | Feature importance for each survey |
| `results/path_cross_age_scores.csv` | Train on one PATH age group, test on the other |
| `results/cutoff_check.csv` | PATH odds ratios at each cutoff |
| `results/figures/odds_ratios.png` | Odds ratios with confidence intervals for each survey and model |
| `results/figures/depression_by_social_media.png` | Percent depressed, frequent vs. less frequent users |
| `results/figures/path_hours.png` | Depression by hours of use, PATH teens vs. adults |
| `results/figures/prediction_scores.png` | AUC for each model on each survey |

## 🚑 Something not working?

| Error | Fix |
|---|---|
| `No module named ...` | Run the install command in Setup step 2 |
| `command not found: createdb` or `psql` | On a Mac, use the full path shown in the tips above |
| `Connection refused` | PostgreSQL is not running. Start it. |
| `database "social_media_depression" does not exist` | Run Setup step 4 |
| `relation "respondents" does not exist` | Run `python3 src/load_db.py` |
| `No such file or directory: data/raw/...` | A raw file is missing or named differently. Check the file names above. |
| `KeyError: 'sex'` or another missing column | The cleaned files are out of date. Rerun Step 1, then Step 2. |

## 🙏 Thanks for stopping by!

Questions about the project? Reach out to any of us.