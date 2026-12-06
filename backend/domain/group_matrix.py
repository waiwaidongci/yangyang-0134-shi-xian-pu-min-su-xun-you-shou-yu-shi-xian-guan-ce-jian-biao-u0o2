import numpy as np
from sklearn.model_selection import LeaveOneGroupOut

from domain.field_registry import PREDICTORS


def grouped_matrix(rows):
    features = np.array([[row[name] for name in PREDICTORS] for row in rows], dtype=float)
    labels = np.array([row["obstruction"] for row in rows], dtype=int)
    groups = np.array([row["session_code"] for row in rows])
    return features, labels, groups


def held_out_sessions(x, y, sessions):
    splitter = LeaveOneGroupOut()
    for train, test in splitter.split(x, y, sessions):
        yield train, test, str(sessions[test[0]])
