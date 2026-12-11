import pandas as pd
from access_parser import AccessParser

# open the Access database
db = AccessParser("data/raw/XXH2023_YRBS_Data.mdb")

# show the table names inside it
print(list(db.catalog))

# read the table and save it as a csv
table = db.parse_table("XXHq")
yrbs = pd.DataFrame(table)

print(yrbs.shape)
yrbs.to_csv("data/raw/yrbs2023.csv", index=False)