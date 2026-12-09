# interactive estimate
# goal: ask the user a few questions and show what % of similar survey
# respondents reported depression
# uses PATH youth and adult data since both ask the same questions
# shows survey patterns only, not a medical assessment

import pandas as pd
from sklearn.linear_model import LogisticRegression
from predict import prepare_data

features = ["frequent_social", "female", "age", "enough_sleep"]


# keep asking until we get a whole number in the allowed range
def ask_number(question, lowest, highest):
    while True:
        answer = input(question)
        if answer.isdigit():
            number = int(answer)
            if number >= lowest and number <= highest:
                return number
        print("Please enter a number from", lowest, "to", highest)


# keep asking until we get one of the allowed choices
def ask_choice(question, choices):
    while True:
        answer = input(question).strip().lower()
        if answer in choices:
            return answer
        print("Please type one of these:", ", ".join(choices))


# convert age in yrs to the PATH age range code
# youth: 1 = 12-14, 2 = 15-17
# adult: 1 = 18-24, 2 = 25-34, 3 = 35-44, 4 = 45-54, 5 = 55-64, 6 = 65+
def age_to_code(age):
    if age <= 14:
        return 1
    elif age <= 17:
        return 2
    elif age <= 24:
        return 1
    elif age <= 34:
        return 2
    elif age <= 44:
        return 3
    elif age <= 54:
        return 4
    elif age <= 64:
        return 5
    else:
        return 6


# tell the user what this tool is and is not
print("Social media use and depression: survey-based estimate")
print("This tool shows patterns from a national survey (PATH Study, Wave 6).")
print("It is not a medical assessment and cannot tell you whether you have depression.")
print("")

# ask the same 4 things our model uses
age = ask_number("How old are you? (12 to 99): ", 12, 99)
sex = ask_choice("What is your sex? (male or female): ", ["male", "female"])
hours = ask_number("About how many hours do you spend on social media "
                   "on an average weekday? (0 to 24): ", 0, 24)
sleep = ask_choice("In the past 12 months, have you had significant "
                   "trouble sleeping? (yes or no): ", ["yes", "no"])

# use teen data for ages 12-17 and adult data for 18+
if age <= 17:
    group = "teens ages 12 to 17"
    df = pd.read_csv("data/clean/path_youth_cleaned.csv")
else:
    group = "adults"
    df = pd.read_csv("data/clean/path_adult_cleaned.csv")

# fit a logistic regression on that age group's data
X, y = prepare_data(df, features)
model = LogisticRegression(max_iter=1000)
model.fit(X, y)

# code the answers the same way as the cleaned data
# high use = about 3+ hrs, same cutoff as the cleaning script
frequent_social = 0
if hours >= 3:
    frequent_social = 1

# female = 1, male = 0
female = 0
if sex == "female":
    female = 1

# enough sleep = 1 unless they reported sleep trouble
enough_sleep = 1
if sleep == "yes":
    enough_sleep = 0

# put the answers in a 1-row table so the model can read them
person = pd.DataFrame({"frequent_social": [frequent_social],
                       "female": [female],
                       "age": [age_to_code(age)],
                       "enough_sleep": [enough_sleep]})
person = person.astype(float)

# get the est. % for this person and the avg % for their age group
estimate = model.predict_proba(person)[0][1] * 100
average = y.mean() * 100

# show the result next to the group avg so the number has context
print("")
print("Among", group, "in the survey with answers like yours, the model estimates that about",
      round(estimate), "percent reported significant problems with feeling sad or depressed "
      "in the past 12 months.")
print("For comparison, the share among all", group, "in the survey was about",
      round(average), "percent.")

# remind the user of the limits so the result is not taken as a diagnosis
print("")
print("What this means:")
print("- This is a pattern across thousands of survey respondents, not a prediction about you.")
print("- It only uses your age, sex, social media hours, and sleep. "
      "Many things that affect mental health are not included.")
print("- The survey shows a link between these factors and depression. It does not show cause.")
print("")
print("If you are struggling with your mood, talking with someone you trust "
      "or a health professional can help.")