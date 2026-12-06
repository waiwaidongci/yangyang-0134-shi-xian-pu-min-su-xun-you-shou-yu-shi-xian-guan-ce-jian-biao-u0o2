from fastapi import HTTPException

from domain.field_registry import LABELS
from domain.publication_rules import approved_fields
from domain.trial_register import read_trial
from domain.zone_register import read_zone


def publish(conn, trial_id, review, reviewer_id):
    trial = read_trial(conn, trial_id)
    zone_code = trial["zone_code"]
    read_zone(conn, zone_code, lock=True)
    if conn.execute("SELECT 1 FROM collection_protocols WHERE trial_id=%s", (trial_id,)).fetchone():
        raise HTTPException(409, "该字段试验已形成一版简表")
    fields = approved_fields(trial)
    version = conn.execute(
        "SELECT coalesce(max(version),0)+1 AS number FROM collection_protocols WHERE zone_code=%s",
        (zone_code,),
    ).fetchone()["number"]
    conn.execute(
        "UPDATE collection_protocols SET state='superseded' WHERE zone_code=%s AND state='published'",
        (zone_code,),
    )
    return conn.execute(
        """INSERT INTO collection_protocols(zone_code,trial_id,version,fields,state,review_note,reviewer_id)
           VALUES (%s,%s,%s,%s,'published',%s,%s) RETURNING *""",
        (zone_code, trial_id, version, fields, review.note, reviewer_id),
    ).fetchone()


def current_protocol(conn, zone_code):
    protocol = conn.execute(
        """SELECT zone_code,version,fields,published_at FROM collection_protocols
           WHERE zone_code=%s AND state='published'""",
        (zone_code,),
    ).fetchone()
    if not protocol:
        raise HTTPException(404, "区位没有现行观测简表")
    return {**protocol, "labels": {key: LABELS[key] for key in protocol["fields"]}}
