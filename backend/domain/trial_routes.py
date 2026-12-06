from fastapi import APIRouter, Depends

from domain.layout_forms import TrialSheet
from domain.trial_register import queue_trial, read_trial
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/field-trials", tags=["字段留出筛选"])


@router.post("", status_code=202)
def trial(sheet: TrialSheet, actor=Depends(require("operator"))):
    with transaction() as conn:
        return queue_trial(conn, sheet, actor["id"])


@router.get("/{trial_id}")
def trial_detail(trial_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return read_trial(conn, trial_id)
