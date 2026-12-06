ALTER TABLE viewing_zones
    ADD COLUMN point_budget_seconds integer NOT NULL DEFAULT 15
        CHECK (point_budget_seconds BETWEEN 1 AND 600);

CREATE TABLE field_time_costs (
    field text PRIMARY KEY,
    seconds integer NOT NULL CHECK (seconds BETWEEN 1 AND 600),
    updated_at timestamptz NOT NULL DEFAULT now(),
    updated_by bigint REFERENCES app_users(id)
);

INSERT INTO field_time_costs (field, seconds) VALUES
    ('aisle_m', 6),
    ('platform_m', 5),
    ('rail_gap_m', 4),
    ('crowd_depth', 3),
    ('sign_rise_m', 6),
    ('ambient_lux', 4);

ALTER TABLE collection_protocols
    ADD COLUMN cost_seconds integer CHECK (cost_seconds IS NULL OR cost_seconds > 0);
