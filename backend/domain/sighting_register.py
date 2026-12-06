from fastapi import HTTPException

from domain.session_register import read_session


def observe(conn, session_code, sheet):
    if read_session(conn, session_code, lock=True)["state"] != "open":
        raise HTTPException(409, "场次已封存，观测点无法改动")
    return conn.execute(
        """INSERT INTO sightline_readings
           (session_code,viewpoint_code,aisle_m,platform_m,rail_gap_m,crowd_depth,sign_rise_m,ambient_lux,obstruction)
           VALUES (%(session)s,%(viewpoint_code)s,%(aisle_m)s,%(platform_m)s,%(rail_gap_m)s,
                   %(crowd_depth)s,%(sign_rise_m)s,%(ambient_lux)s,%(obstruction)s) RETURNING *""",
        {"session": session_code, **sheet.model_dump()},
    ).fetchone()


def sightings(conn, session_code):
    read_session(conn, session_code)
    return conn.execute(
        """SELECT * FROM sightline_readings WHERE session_code=%s ORDER BY viewpoint_code""",
        (session_code,),
    ).fetchall()
