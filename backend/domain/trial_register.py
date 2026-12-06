from uuid import uuid4

from fastapi import HTTPException
from psycopg.types.json import Jsonb

from domain.cohort_selection import lock_cohort, training_rows
from domain.field_study import evaluate
from domain.publication_rules import candidate_meets_threshold
from domain.time_costs import cost_map, form_cost
from domain.zone_register import read_zone
from foundation.jobs import enqueue

KIND = "screen_sightline_fields"


def queue_trial(conn, request, actor):
    read_zone(conn, request.zone_code)
    lock_cohort(conn, request.zone_code, request.sessions)
    job = enqueue(conn, KIND, {"trial_key": str(uuid4())})
    trial = conn.execute(
        """INSERT INTO field_trials(zone_code,job_id,actor_id) VALUES (%s,%s,%s) RETURNING trial_id""",
        (request.zone_code, job, actor),
    ).fetchone()
    for session in request.sessions:
        conn.execute("INSERT INTO trial_sessions(trial_id,session_code) VALUES (%s,%s)", (trial["trial_id"], session))
    return {"job_id": job, **trial}


def read_trial(conn, trial_id):
    trial = conn.execute("SELECT * FROM field_trials WHERE trial_id=%s", (trial_id,)).fetchone()
    if not trial:
        raise HTTPException(404, "没有该字段选择试验")
    return trial


def trial_view(conn, trial_id):
    trial = read_trial(conn, trial_id)
    report = trial.get("report")
    if report and report.get("candidates"):
        costs = cost_map(conn)
        budget = conn.execute(
            "SELECT point_budget_seconds FROM viewing_zones WHERE code=%s",
            (trial["zone_code"],),
        ).fetchone()["point_budget_seconds"]
        for candidate in report["candidates"]:
            candidate["cost_seconds"] = form_cost(costs, candidate["fields"])
            candidate["within_budget"] = candidate["cost_seconds"] <= budget
            candidate["meets_threshold"] = candidate_meets_threshold(candidate)
        trial["point_budget_seconds"] = budget
    return trial


def run_trial(conn, job_input):
    trial = conn.execute(
        """SELECT t.trial_id FROM field_trials t
           JOIN worker_jobs w ON w.id=t.job_id
           WHERE t.state='queued' AND w.payload=%s FOR UPDATE OF t""",
        (Jsonb(job_input),)
    ).fetchone()
    if not trial:
        raise HTTPException(409, "无可执行的视线试验")
    result = evaluate(training_rows(conn, trial["trial_id"]))
    conn.execute(
        "UPDATE field_trials SET state='evaluated',report=%s WHERE trial_id=%s",
        (Jsonb(result), trial["trial_id"]),
    )
    return {**trial, **result}
