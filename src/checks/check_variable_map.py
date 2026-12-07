import pandas as pd 

# loads docs/variable_map.csv and prints its size
# lists each clean variable, its dataset, and whether its codes are confirmed
# used to see which rows of the variable map still need checking 

vm = pd.read_csv("docs/variable_map.csv")
print(vm.shape)
print(vm[["clean_variable", "dataset", "status"]])