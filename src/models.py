import pandas as pd
import numpy as np
import statsmodels.api as sm


# runs a weighted logistic regression of depressed on the given predictors
# and returns a table of odds ratios
def run_logit(df, predictors):
    # keep only rows with no missing values in the columns used
    cols = ["depressed", "weight"] + predictors
    data = df[cols].dropna()

    y = data["depressed"]
    X = data[predictors].astype(float)
    X = sm.add_constant(X)

    # rescale weights so they average 1 (keeps the sample size the same)
    w = data["weight"] / data["weight"].mean()

    model = sm.GLM(y, X, family=sm.families.Binomial(), freq_weights=w)
    result = model.fit(cov_type="HC1")

    # odds ratios and 95% confidence intervals
    ci = result.conf_int()
    table = pd.DataFrame({
        "variable": X.columns,
        "odds_ratio": np.exp(result.params).values,
        "ci_low": np.exp(ci[0]).values,
        "ci_high": np.exp(ci[1]).values,
        "p_value": result.pvalues.values
    })
    table["n"] = len(data)
    return table
