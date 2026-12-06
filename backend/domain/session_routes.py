from fastapi import APIRouter, Depends

from domain.layout_forms import Code, ReadingSheet, SessionSheet
from domain.session_register import read_session, seal_session, start_session
from domain.sighting_register import observe, sightings
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/observation-sessions", tags=["巡游分场观测"])


@router.post("", status_code=201)
def start(sheet: SessionSheet, actor=Depends(require("operator"))):
    with transaction() as conn:
        return start_session(conn, sheet)


@router.get("/{session_code}")
def detail(session_code: Code, actor=Depends(require())):
    with transaction() as conn:
        return read_session(conn, session_code)


@router.post("/{session_code}/readings", status_code=201)
def take_reading(session_code: Code, sheet: ReadingSheet, actor=Depends(require("operator"))):
    with transaction() as conn:
        return observe(conn, session_code, sheet)


@router.get("/{session_code}/readings")
def list_readings(session_code: Code, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return sightings(conn, session_code)


@router.post("/{session_code}/seal")
def seal(session_code: Code, actor=Depends(require("operator"))):
    with transaction() as conn:
        return seal_session(conn, session_code)
