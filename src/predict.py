# prediction functions
# builds models that predict depression from the cleaned survey variables
# scores each model with 5-fold cross-validation using AUC and PR-AUC
# also reports which variables matter most in each model

import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.ensemble import GradientBoostingClassifier


# returns the two models we compare
def make_models():
    models = {}
    models["logistic regression"] = LogisticRegression(max_iter=1000)
    models["gradient boosting"] = GradientBoostingClassifier(n_estimators=100, max_depth=3,
                                                             learning_rate=0.1, random_state=42)
    return models


# keeps the feature columns and the outcome, with no missing values
def prepare_data(df, features):
    df = df.copy()

    # turn sex into a number (1 = female, 0 = male)
    df["female"] = None
    df.loc[df["sex"] == "female", "female"] = 1
    df.loc[df["sex"] == "male", "female"] = 0

    # drop rows missing any feature or the outcome
    data = df[features + ["depressed"]].dropna()

    X = data[features].astype(float)
    y = data["depressed"].astype(int)
    return X, y


# scores each model with 5-fold cross-validation
def score_models(df, features):
    X, y = prepare_data(df, features)

    # split the data into 5 parts, keeping the share of depressed people equal in each
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    models = make_models()
    names = []
    aucs = []
    pr_aucs = []

    for name in models:
        # predicted probability for each person
        probs = cross_val_predict(models[name], X, y, cv=folds, method="predict_proba")
        probs = probs[:, 1]

        names.append(name)
        aucs.append(roc_auc_score(y, probs))
        pr_aucs.append(average_precision_score(y, probs))

    table = pd.DataFrame({"model": names, "auc": aucs, "pr_auc": pr_aucs})

    # baseline for PR-AUC is the share of people who are depressed
    table["pr_auc_baseline"] = y.mean()
    table["n"] = len(y)
    return table


# reports how much each feature matters in each model
def feature_importance(df, features):
    X, y = prepare_data(df, features)
    models = make_models()

    # logistic regression
    logit = models["logistic regression"]
    logit.fit(X, y)
    odds_ratios = np.exp(logit.coef_[0])

    # gradient boosting
    boost = models["gradient boosting"]
    boost.fit(X, y)

    table = pd.DataFrame({"feature": features,
                          "logistic_odds_ratio": odds_ratios,
                          "boosting_importance": boost.feature_importances_})
    return table


# trains on one dataset and tests on another
def train_and_test(train_df, test_df, features):
    X_train, y_train = prepare_data(train_df, features)
    X_test, y_test = prepare_data(test_df, features)

    models = make_models()
    names = []
    aucs = []
    pr_aucs = []

    for name in models:
        models[name].fit(X_train, y_train)
        probs = models[name].predict_proba(X_test)[:, 1]

        names.append(name)
        aucs.append(roc_auc_score(y_test, probs))
        pr_aucs.append(average_precision_score(y_test, probs))

    table = pd.DataFrame({"model": names, "auc": aucs, "pr_auc": pr_aucs})
    table["pr_auc_baseline"] = y_test.mean()
    table["n"] = len(y_test)
    return table
