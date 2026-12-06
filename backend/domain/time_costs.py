from fastapi import HTTPException

from domain.field_registry import PREDICTORS


def cost_map(conn):
    rows = conn.execute("SELECT field, seconds FROM field_time_costs").fetchall()
    costs = {row["field"]: row["seconds"] for row in rows}
    missing = [name for name in PREDICTORS if name not in costs]
    if missing:
        raise HTTPException(503, f"测项耗时未配置: {','.join(missing)}")
    return costs


def form_cost(costs, fields):
    return sum(costs[name] for name in fields)


def update_cost(conn, field, seconds, actor_id):
    if field not in PREDICTORS:
        raise HTTPException(404, "没有该测项")
    updated = conn.execute(
        """UPDATE field_time_costs SET seconds=%s, updated_at=now(), updated_by=%s
           WHERE field=%s RETURNING field, seconds, updated_at""",
        (seconds, actor_id, field),
    ).fetchone()
    superseded = supersede_overtime(conn)
    return {**updated, "superseded_protocols": superseded}


def supersede_overtime(conn):
    """更正生效后立即停发超时的现行简表，返回被停发的简表。"""
    rows = conn.execute(
        """SELECT p.protocol_id, p.zone_code, p.version, p.fields,
                  z.point_budget_seconds AS budget,
                  coalesce(c.total, 0) AS cost
           FROM collection_protocols p
           JOIN viewing_zones z ON z.code = p.zone_code
           LEFT JOIN LATERAL (
               SELECT sum(seconds) AS total FROM field_time_costs WHERE field = ANY(p.fields)
           ) c ON true
           WHERE p.state='published' FOR UPDATE OF p"""
    ).fetchall()
    overtime = [row for row in rows if row["cost"] > row["budget"]]
    for row in overtime:
        conn.execute(
            "UPDATE collection_protocols SET state='superseded' WHERE protocol_id=%s",
            (row["protocol_id"],),
        )
    return [
        {"protocol_id": row["protocol_id"], "zone_code": row["zone_code"],
         "version": row["version"], "cost_seconds": row["cost"],
         "point_budget_seconds": row["budget"]}
        for row in overtime
    ]
