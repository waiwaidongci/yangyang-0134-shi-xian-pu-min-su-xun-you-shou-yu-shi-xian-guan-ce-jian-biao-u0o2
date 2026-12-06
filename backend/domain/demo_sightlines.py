from datetime import UTC, datetime

ZONES = [
    ("SQUARE-A", "桥市端门广场", "回廊南口临演席", "square", 15),
    ("RIVER-LANE", "桥市河堤段", "护栏内侧观众带", "street_edge", 12),
]
SESSIONS = [
    (f"SIGHT-{n}", "SQUARE-A", datetime(2026, 11, 20+n, 1, tzinfo=UTC), "RIG-V2")
    for n in range(1, 5)
]


def samples(session_code):
    session_offset = int(session_code.split("-")[-1])
    for i in range(24):
        depth, pass_number = i % 4, i // 4
        yield (
            session_code, f"VIEW-{i+1:02}", 1.2 + (pass_number % 3) * 0.1,
            0.65 + (pass_number % 2) * 0.10, 0.75 + pass_number * 0.20 + session_offset * 0.03,
            1 + depth * 3 + session_offset % 2, 1.70 + (pass_number % 2) * 0.20, 350 + pass_number * 22 + session_offset * 8,
            depth >= 2,
        )
