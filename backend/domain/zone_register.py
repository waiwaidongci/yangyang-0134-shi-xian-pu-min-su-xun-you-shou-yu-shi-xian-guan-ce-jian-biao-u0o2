from fastapi import HTTPException

from domain.time_costs import supersede_overtime


def open_zone(conn, sheet):
    return conn.execute(
        """INSERT INTO viewing_zones(code, venue_name, viewpoint, channel)
           VALUES (%(code)s,%(venue_name)s,%(viewpoint)s,%(channel)s) RETURNING *""",
        sheet.model_dump(),
    ).fetchone()


def read_zone(conn, code, lock=False):
    statement = "SELECT * FROM viewing_zones WHERE code=%s"
    if lock:
        statement += " FOR UPDATE"
    zone = conn.execute(statement, (code,)).fetchone()
    if zone is None:
        raise HTTPException(404, "查看区位不存在")
    return zone


def set_budget(conn, code, seconds):
    zone = conn.execute(
        """UPDATE viewing_zones SET point_budget_seconds=%s
           WHERE code=%s RETURNING *""",
        (seconds, code),
    ).fetchone()
    if zone is None:
        raise HTTPException(404, "查看区位不存在")
    superseded = supersede_overtime(conn)
    return {**zone, "superseded_protocols": superseded}


def zone_summaries(conn):
    return conn.execute(
        """SELECT z.*, count(s.session_code) AS sessions,
                  count(s.session_code) FILTER (WHERE s.state='sealed') AS sealed_sessions
           FROM viewing_zones z LEFT JOIN parade_sessions s ON s.zone_code=z.code
           GROUP BY z.code ORDER BY z.code"""
    ).fetchall()
