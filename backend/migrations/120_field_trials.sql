CREATE TABLE field_trials (
    trial_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    zone_code text NOT NULL REFERENCES viewing_zones(code),
    job_id uuid UNIQUE NOT NULL REFERENCES worker_jobs(id),
    state text NOT NULL DEFAULT 'queued' CHECK (state IN ('queued','evaluated')),
    actor_id bigint NOT NULL REFERENCES app_users(id),
    report jsonb
);

CREATE TABLE trial_sessions (
    trial_id bigint NOT NULL REFERENCES field_trials(trial_id),
    session_code text NOT NULL REFERENCES parade_sessions(session_code),
    PRIMARY KEY (trial_id, session_code)
);
