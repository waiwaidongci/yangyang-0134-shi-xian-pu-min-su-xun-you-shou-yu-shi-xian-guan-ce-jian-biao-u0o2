from fastapi import APIRouter, Depends

from domain.layout_forms import BudgetSheet, Code, ZoneSheet
from domain.zone_register import open_zone, set_budget, zone_summaries
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/viewing-zones", tags=["巡游区位"])


@router.post("", status_code=201)
def create(sheet: ZoneSheet, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return open_zone(conn, sheet)


@router.get("")
def list_zones(actor=Depends(require())):
    with transaction() as conn:
        return zone_summaries(conn)


@router.patch("/{zone_code}/budget")
def adjust_budget(zone_code: Code, sheet: BudgetSheet, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return set_budget(conn, zone_code, sheet.point_budget_seconds)
