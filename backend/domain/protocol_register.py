from fastapi import HTTPException

from domain.field_registry import LABELS
from domain.publication_rules import approved_fields
from domain.time_costs import cost_map, form_cost
from domain.trial_register import read_trial
from domain.zone_register import read_zone


def publish(conn, trial_id, review, reviewer_id):
    trial = read_trial(conn, trial_id)
    zone = read_zone(conn, trial["zone_code"], lock=True)
    if conn.execute("SELECT 1 FROM collection_protocols WHERE trial_id=%s", (trial_id,)).fetchone():
        raise HTTPException(409, "该字段试验已形成一版简表")
    fields = approved_fields(trial, review.fields)
    cost = form_cost(cost_map(conn), fields)
    budget = zone["point_budget_seconds"]
    if cost > budget:
        raise HTTPException(409, f"所选简表单点耗时 {cost} 秒，超出区位时限 {budget} 秒，不予签发")
    version = conn.execute(
        "SELECT coalesce(max(version),0)+1 AS number FROM collection_protocols WHERE zone_code=%s",
        (zone["code"],),
    ).fetchone()["number"]
    conn.execute(
        "UPDATE collection_protocols SET state='superseded' WHERE zone_code=%s AND state='published'",
        (zone["code"],),
    )
    return conn.execute(
        """INSERT INTO collection_protocols(zone_code,trial_id,version,fields,cost_seconds,state,review_note,reviewer_id)
           VALUES (%s,%s,%s,%s,%s,'published',%s,%s) RETURNING *""",
        (zone["code"], trial_id, version, fields, cost, review.note, reviewer_id),
    ).fetchone()


def current_protocol(conn, zone_code):
    protocol = conn.execute(
        """SELECT p.zone_code,p.version,p.fields,p.cost_seconds,p.published_at,z.point_budget_seconds
           FROM collection_protocols p JOIN viewing_zones z ON z.code=p.zone_code
           WHERE p.zone_code=%s AND p.state='published'""",
        (zone_code,),
    ).fetchone()
    if not protocol:
        raise HTTPException(404, "区位没有现行观测简表")
    cost = form_cost(cost_map(conn), protocol["fields"])
    if cost > protocol["point_budget_seconds"]:
        raise HTTPException(404, "区位没有现行观测简表")
    return {
        **protocol,
        "cost_seconds": cost,
        "labels": {key: LABELS[key] for key in protocol["fields"]},
    }
