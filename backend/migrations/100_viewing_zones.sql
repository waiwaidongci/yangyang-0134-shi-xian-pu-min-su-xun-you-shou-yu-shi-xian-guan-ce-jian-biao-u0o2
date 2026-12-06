CREATE TABLE viewing_zones (
    code text PRIMARY KEY,
    venue_name text NOT NULL,
    viewpoint text NOT NULL,
    channel text NOT NULL CHECK (channel IN ('street_edge','square')),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE parade_sessions (
    session_code text PRIMARY KEY,
    zone_code text NOT NULL REFERENCES viewing_zones(code),
    starts_at timestamptz NOT NULL,
    rig_revision text NOT NULL,
    state text NOT NULL DEFAULT 'open' CHECK (state IN ('open','sealed')),
    sealed_at timestamptz,
    UNIQUE (zone_code, starts_at)
);
