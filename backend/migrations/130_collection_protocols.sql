CREATE TABLE collection_protocols (
    protocol_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    zone_code text NOT NULL REFERENCES viewing_zones(code),
    trial_id bigint UNIQUE NOT NULL REFERENCES field_trials(trial_id),
    version integer NOT NULL CHECK (version > 0),
    fields text[] NOT NULL CHECK (array_length(fields, 1) >= 2),
    state text NOT NULL CHECK (state IN ('published','superseded')),
    review_note text NOT NULL,
    reviewer_id bigint NOT NULL REFERENCES app_users(id),
    published_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (zone_code, version)
);
CREATE UNIQUE INDEX one_live_protocol_per_zone
    ON collection_protocols (zone_code) WHERE state='published';
