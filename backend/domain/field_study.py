from statistics import fmean

from domain.field_registry import OPTIONAL, PREDICTORS, REQUIRED
from domain.group_matrix import grouped_matrix, held_out_sessions
from domain.sparse_classifier import choose_fields, score_profile


def evaluate(rows):
    features, labels, groups = grouped_matrix(rows)
    folds = []
    for train, test, session in held_out_sessions(features, labels, groups):
        chosen = choose_fields(features[train], labels[train])
        fold_input = (features[train], labels[train], features[test], labels[test])
        folds.append({
            "holdout": session,
            "full_balanced_accuracy": score_profile(*fold_input, PREDICTORS),
            "reduced_balanced_accuracy": score_profile(*fold_input, (*REQUIRED, *chosen)),
            "retained_optional": chosen,
        })
    consensus = [
        name for name in OPTIONAL
        if 2 * sum(name in fold["retained_optional"] for fold in folds) > len(folds)
    ]
    return {
        "observation_count": len(rows),
        "folds": folds,
        "mandatory_fields": list(REQUIRED),
        "proposed_fields": [*REQUIRED, *consensus],
        "full_balanced_accuracy": fmean(fold["full_balanced_accuracy"] for fold in folds),
        "reduced_balanced_accuracy": fmean(fold["reduced_balanced_accuracy"] for fold in folds),
        "consistent_selection": all(fold["retained_optional"] == consensus for fold in folds),
    }
