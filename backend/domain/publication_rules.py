from fastapi import HTTPException

from domain.field_registry import PREDICTORS, REQUIRED

MIN_BALANCED_ACCURACY = 0.70
MAX_REDUCTION_LOSS = 0.08


def candidate_meets_threshold(candidate):
    return (
        candidate["balanced_accuracy"] >= MIN_BALANCED_ACCURACY
        and candidate["loss_vs_full"] <= MAX_REDUCTION_LOSS
        and len(candidate["fields"]) < len(PREDICTORS)
    )


def approved_fields(trial, chosen):
    report = trial["report"]
    if trial["state"] != "evaluated" or report is None:
        raise HTTPException(409, "字段试验尚未完成")
    if not report["consistent_selection"]:
        raise HTTPException(409, "各留出轮次选中字段不稳定，无法发布简表")
    if len(set(chosen)) != len(chosen):
        raise HTTPException(409, "测项重复，无法发布简表")
    if not set(REQUIRED) <= set(chosen):
        raise HTTPException(409, "简表需保留全部必测字段")
    if not set(chosen) <= set(PREDICTORS):
        raise HTTPException(409, "所选测项不在观测字段范围内")
    candidate = next(
        (entry for entry in report.get("candidates", []) if set(entry["fields"]) == set(chosen)),
        None,
    )
    if candidate is None:
        raise HTTPException(409, "所选测项组合未通过本场试验的整场留出核验")
    if not candidate_meets_threshold(candidate):
        raise HTTPException(409, "简表留出识别率未达到发布阈值")
    return candidate["fields"]
