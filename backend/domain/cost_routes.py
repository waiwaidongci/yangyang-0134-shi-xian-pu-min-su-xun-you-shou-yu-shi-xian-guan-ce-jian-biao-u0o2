from fastapi import APIRouter, Depends

from domain.field_registry import PREDICTORS
from domain.layout_forms import FieldCostSheet, FieldName
from domain.time_costs import cost_map, update_cost
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/field-costs", tags=["测项耗时"])


@router.get("")
def list_costs(actor=Depends(require())):
    with transaction() as conn:
        costs = cost_map(conn)
    return {"costs": [{"field": field, "seconds": costs[field]} for field in PREDICTORS]}


@router.put("/{field}")
def adjust_cost(field: FieldName, sheet: FieldCostSheet, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return update_cost(conn, field, sheet.seconds, actor["id"])
