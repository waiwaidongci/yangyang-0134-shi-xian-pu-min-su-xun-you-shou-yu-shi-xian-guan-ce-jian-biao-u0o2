from fastapi import HTTPException

from domain.zone_register import read_zone


def start_session(conn, sheet):
    read_zone(conn, sheet.zone_code)
    return conn.execute(
        """INSERT INTO parade_sessions(session_code,zone_code,starts_at,rig_revision)
           VALUES (%(session_code)s,%(zone_code)s,%(starts_at)s,%(rig_revision)s) RETURNING *""",
        sheet.model_dump(),
    ).fetchone()


def read_session(conn, session_code, lock=False):
    statement = "SELECT * FROM parade_sessions WHERE session_code=%s"
    if lock:
        statement += " FOR UPDATE"
    result = conn.execute(statement, (session_code,)).fetchone()
    if not result:
        raise HTTPException(404, "未找到巡游观测场次")
    return result


def seal_session(conn, session_code):
    session = read_session(conn, session_code, lock=True)
    if session["state"] != "open":
        raise HTTPException(409, "该场次已封存")
    counts = conn.execute(
        """SELECT count(*) AS total, count(*) FILTER (WHERE obstruction) AS positive
           FROM sightline_readings WHERE session_code=%s""",
        (session_code,),
    ).fetchone()
    if min(counts["positive"], counts["total"] - counts["positive"]) < 3:
        raise HTTPException(409, "封存前需至少三个无遮挡点与三个遮挡点")
    return conn.execute(
        "UPDATE parade_sessions SET state='sealed',sealed_at=now() WHERE session_code=%s RETURNING *",
        (session_code,),
    ).fetchone()
