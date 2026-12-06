from domain.demo_sightlines import SESSIONS, ZONES, samples


def seed(conn):
    for zone in ZONES:
        conn.execute(
            """INSERT INTO viewing_zones(code,venue_name,viewpoint,channel,point_budget_seconds)
               VALUES (%s,%s,%s,%s,%s) ON CONFLICT (code) DO NOTHING""",
            zone,
        )
    for record in SESSIONS:
        created = conn.execute(
            """INSERT INTO parade_sessions(session_code,zone_code,starts_at,rig_revision)
               VALUES (%s,%s,%s,%s) ON CONFLICT (session_code) DO NOTHING RETURNING session_code""",
            record,
        ).fetchone()
        if not created:
            continue
        for observation in samples(record[0]):
            conn.execute(
                """INSERT INTO sightline_readings
                   (session_code,viewpoint_code,aisle_m,platform_m,rail_gap_m,crowd_depth,sign_rise_m,
                    ambient_lux,obstruction) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                observation,
            )
