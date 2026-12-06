from fastapi import APIRouter, Depends

from domain.layout_forms import ZoneSheet
from domain.zone_register import open_zone, zone_summaries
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
