CREATE TABLE sightline_readings (
    session_code text NOT NULL REFERENCES parade_sessions(session_code),
    viewpoint_code text NOT NULL,
    aisle_m double precision NOT NULL CHECK (aisle_m BETWEEN 0 AND 20),
    platform_m double precision NOT NULL CHECK (platform_m BETWEEN 0 AND 10),
    rail_gap_m double precision NOT NULL CHECK (rail_gap_m BETWEEN 0 AND 15),
    crowd_depth double precision NOT NULL CHECK (crowd_depth BETWEEN 0 AND 50),
    sign_rise_m double precision NOT NULL CHECK (sign_rise_m BETWEEN 0 AND 15),
    ambient_lux double precision NOT NULL CHECK (ambient_lux BETWEEN 0 AND 100000),
    obstruction boolean NOT NULL,
    PRIMARY KEY (session_code, viewpoint_code)
);
