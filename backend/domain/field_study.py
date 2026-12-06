from itertools import combinations
from statistics import fmean

from domain.field_registry import OPTIONAL, PREDICTORS, REQUIRED
from domain.group_matrix import grouped_matrix, held_out_sessions
from domain.sparse_classifier import choose_fields, score_profile


def candidate_subsets(consensus):
    for size in range(len(consensus) + 1):
        yield from combinations(consensus, size)


def evaluate(rows):
    features, labels, groups = grouped_matrix(rows)
    splits = list(held_out_sessions(features, labels, groups))
    folds = []
    for train, test, session in splits:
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
    full_mean = fmean(fold["full_balanced_accuracy"] for fold in folds)
    candidates = []
    for subset in candidate_subsets(consensus):
        fields = [*REQUIRED, *subset]
        accuracy = fmean(
            score_profile(features[train], labels[train], features[test], labels[test], fields)
            for train, test, _ in splits
        )
        candidates.append({
            "fields": fields,
            "balanced_accuracy": accuracy,
            "loss_vs_full": full_mean - accuracy,
        })
    return {
        "observation_count": len(rows),
        "folds": folds,
        "mandatory_fields": list(REQUIRED),
        "proposed_fields": [*REQUIRED, *consensus],
        "candidates": candidates,
        "full_balanced_accuracy": full_mean,
        "reduced_balanced_accuracy": fmean(fold["reduced_balanced_accuracy"] for fold in folds),
        "consistent_selection": all(fold["retained_optional"] == consensus for fold in folds),
    }
