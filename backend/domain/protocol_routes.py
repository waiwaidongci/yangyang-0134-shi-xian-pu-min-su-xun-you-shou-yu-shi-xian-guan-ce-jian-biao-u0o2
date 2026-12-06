from fastapi import APIRouter, Depends

from domain.layout_forms import Code, ProtocolReview
from domain.protocol_register import current_protocol, publish
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(tags=["观测简表签发"])


@router.post("/field-trials/{trial_id}/protocol", status_code=201)
def approval(trial_id: int, review: ProtocolReview, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return publish(conn, trial_id, review, actor["id"])


@router.get("/viewing-zones/{zone_code}/current-protocol")
def public_protocol(zone_code: Code, actor=Depends(require())):
    with transaction() as conn:
        return current_protocol(conn, zone_code)
