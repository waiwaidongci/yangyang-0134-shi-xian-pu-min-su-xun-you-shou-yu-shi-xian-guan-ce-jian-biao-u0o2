from fastapi import HTTPException


def lock_cohort(conn, zone_code, session_codes):
    if len(set(session_codes)) != len(session_codes):
        raise HTTPException(409, "同一场次不能重复用于留出校验")
    rows = conn.execute(
        """SELECT session_code, zone_code, rig_revision, state
           FROM parade_sessions WHERE session_code=ANY(%s) ORDER BY session_code FOR SHARE""",
        (session_codes,),
    ).fetchall()
    if {row["session_code"] for row in rows} != set(session_codes):
        raise HTTPException(409, "候选场次缺失")
    if any(row["zone_code"] != zone_code or row["state"] != "sealed" for row in rows):
        raise HTTPException(409, "只允许使用同区位的已封存场次")
    if len({row["rig_revision"] for row in rows}) != 1:
        raise HTTPException(409, "布置版本不同，无法合并留出校验")
    return rows


def training_rows(conn, trial_id):
    return conn.execute(
        """SELECT r.* FROM trial_sessions t JOIN sightline_readings r USING (session_code)
           WHERE t.trial_id=%s ORDER BY r.session_code,r.viewpoint_code""",
        (trial_id,),
    ).fetchall()
