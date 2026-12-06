import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from domain.field_registry import OPTIONAL, PREDICTORS, REQUIRED


def model(penalty, strength):
    return make_pipeline(
        StandardScaler(),
        LogisticRegression(
            penalty=penalty, C=strength, solver="liblinear", class_weight="balanced", random_state=17
        ),
    )


def choose_fields(features, labels):
    sparse = model("l1", 0.5).fit(features, labels)
    weights = np.abs(sparse[-1].coef_[0])
    return [
        name for name in OPTIONAL
        if weights[PREDICTORS.index(name)] > 0.001
    ]


def score_profile(train, target, holdout, expected, field_names):
    columns = [PREDICTORS.index(name) for name in field_names]
    fitted = model("l2", 3.0).fit(train[:, columns], target)
    return float(balanced_accuracy_score(expected, fitted.predict(holdout[:, columns])))
