import pandas as pd 

# reads the answer labels stored inside the PATH and HINTS data files
# prints what each code means for the age and sex columns
# used to confirm the recoding rules in the cleaning scripts and variable map

# files and the columns we want answer labels for
checks = [["data/raw/36498-6001-Data.dta", ["R06R_A_AGECAT6", "R06R_A_SEX"]],
          ["data/raw/36498-6002-Data.dta", ["R06R_Y_AGECAT2", "R06R_Y_SEX"]],
          ["data/raw/hints6_public.dta", ["BirthGender"]]]

for check in checks:
    f = check[0]
    names = check[1]

    # reading the answer labels stored in the file
    reader = pd.read_stata(f, iterator=True)
    value_labels = reader.value_labels()

    print("")
    print(f)
    for name in names:
        if name in value_labels:
            print(name, value_labels[name])
        else:
            print(name, "- no labels stored under this name")