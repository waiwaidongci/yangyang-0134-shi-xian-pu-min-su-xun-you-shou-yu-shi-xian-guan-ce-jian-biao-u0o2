from fastapi import HTTPException

from domain.field_registry import PREDICTORS, REQUIRED

MIN_BALANCED_ACCURACY = 0.70
MAX_REDUCTION_LOSS = 0.08


def approved_fields(trial):
    report = trial["report"]
    if trial["state"] != "evaluated" or report is None:
        raise HTTPException(409, "字段试验尚未完成")
    if not report["consistent_selection"]:
        raise HTTPException(409, "各留出轮次选中字段不稳定，无法发布简表")
    reduced = report["reduced_balanced_accuracy"]
    if reduced < MIN_BALANCED_ACCURACY or report["full_balanced_accuracy"] - reduced > MAX_REDUCTION_LOSS:
        raise HTTPException(409, "简表留出识别率未达到发布阈值")
    fields = report["proposed_fields"]
    if not set(REQUIRED) <= set(fields) or not set(fields) <= set(PREDICTORS) or len(fields) == len(PREDICTORS):
        raise HTTPException(409, "简表需保留全部必测字段并达到降维目的")
    return fields
