import pandas as pd 

# check raw data
# loads each raw dataset (PATH adult, PATH youth, HINTS, YRBS) and prints its size
# confirms the social media and mood columns exist in each one
# prints each column's description and how many people answered it
# need to run this first to make sure the downloads and file names are correct

# YRBS names its columns by question number (q1, q2, ...).
# Look these up in the 2023 YRBS user's guide and fill them in, for example "q26".
yrbs_social_col = "q80"
yrbs_sad_col = "q26"


# returns "yes" if the column is in the table, "NO" if it is missing
def has_col(df, col):
    if col in df.columns:
        return "yes"
    else:
        return "NO"


# ---------- PATH Wave 6, adults ----------
path_adult = pd.read_stata("data/raw/36498-6001-Data.dta", convert_categoricals=False)
adult_weights = pd.read_stata("data/raw/36498-6221-Data.dta", convert_categoricals=False)

print("PATH adult")
print(path_adult.shape)
print(adult_weights.shape)

# ---------- PATH Wave 6, youth ----------
path_youth = pd.read_stata("data/raw/36498-6002-Data.dta", convert_categoricals=False)
youth_weights = pd.read_stata("data/raw/36498-6222-Data.dta", convert_categoricals=False)

print("PATH youth")
print(path_youth.shape)
print(youth_weights.shape)

# ---------- print the PATH mood questions ----------
reader = pd.read_stata("data/raw/36498-6001-Data.dta", iterator=True)
labels = reader.variable_labels()

print("PATH adult mood questions")
for name in labels:
    text = labels[name].lower()
    if "significant problems" in text:
        print(name, "-", labels[name])

reader = pd.read_stata("data/raw/36498-6002-Data.dta", iterator=True)
labels = reader.variable_labels()

print("PATH youth mood questions")
for name in labels:
    text = labels[name].lower()
    if "significant problems" in text:
        print(name, "-", labels[name])

# ---------- HINTS 6, 2022 (adults) ----------
hints = pd.read_stata("data/raw/hints6_public.dta", convert_categoricals=False)

print("HINTS")
print(hints.shape)

# ---------- YRBS 2023 (teens) ----------
yrbs = pd.read_csv("data/raw/yrbs2023.csv", low_memory=False)

print("YRBS")
print(yrbs.shape)

# ---------- show the answer codes for the main columns ----------
print("PATH adult social media hours, answer codes and counts")
print(path_adult["R06_AX0370"].value_counts(dropna=False))

print("PATH adult mood question, answer codes and counts")
print(path_adult["R06_AX0161"].value_counts(dropna=False))

print("PATH youth social media hours, answer codes and counts")
print(path_youth["R06_YX0370"].value_counts(dropna=False))

print("PATH youth mood question, answer codes and counts")
print(path_youth["R06_YX0161"].value_counts(dropna=False))

print("HINTS social media frequency, answer codes and counts")
print(hints["SocMed_Visited"].value_counts(dropna=False))

print("HINTS feeling down or hopeless, answer codes and counts")
print(hints["Hopeless"].value_counts(dropna=False))

# ---------- final summary table ----------
# show full text in the table instead of cutting it off
pd.set_option("display.max_colwidth", None)
pd.set_option("display.width", 250)


# gets the description that is stored inside a Stata file for one column
def get_label(path, col):
    reader = pd.read_stata(path, iterator=True)
    labels = reader.variable_labels()
    return labels[col]


# counts how many people gave a real answer (codes above 0)
def count_answers(df, col):
    return (df[col] > 0).sum()


adult_file = "data/raw/36498-6001-Data.dta"
youth_file = "data/raw/36498-6002-Data.dta"
hints_file = "data/raw/hints6_public.dta"

datasets = ["PATH adult", "PATH adult", "PATH youth", "PATH youth",
            "HINTS 6", "HINTS 6", "YRBS 2023", "YRBS 2023"]

topics = ["social media", "mood", "social media", "mood",
          "social media", "mood", "social media", "mood"]

columns = ["R06_AX0370", "R06_AX0161", "R06_YX0370", "R06_YX0161",
           "SocMed_Visited", "Hopeless", "q80", "q26"]

# descriptions come from inside the file for PATH and HINTS,
# and from the user's guide for YRBS
descriptions = [get_label(adult_file, "R06_AX0370"),
                get_label(adult_file, "R06_AX0161"),
                get_label(youth_file, "R06_YX0370"),
                get_label(youth_file, "R06_YX0161"),
                get_label(hints_file, "SocMed_Visited"),
                get_label(hints_file, "Hopeless"),
                "How often do you use social media? (from user's guide)",
                "Felt sad or hopeless 2+ weeks, past 12 months (from user's guide)"]

answered = [count_answers(path_adult, "R06_AX0370"),
            count_answers(path_adult, "R06_AX0161"),
            count_answers(path_youth, "R06_YX0370"),
            count_answers(path_youth, "R06_YX0161"),
            count_answers(hints, "SocMed_Visited"),
            count_answers(hints, "Hopeless"),
            count_answers(yrbs, "q80"),
            count_answers(yrbs, "q26")]

summary = pd.DataFrame({ 
    "dataset": datasets,
    "topic": topics,
    "column": columns,
    "description": descriptions,
    "answered": answered
})

print("")
print("SUMMARY")
for i in range(len(datasets)):
    print(datasets[i], "|", topics[i], "|", columns[i], "|", answered[i], "answers")
    print("    ", descriptions[i])