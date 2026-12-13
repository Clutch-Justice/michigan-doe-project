"""Tests use synthetic, invented cases only. Never put real case data here."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import score_matches as sm  # noqa: E402

UP_FIELDS = ["case_id", "sex", "race", "age_min", "age_max", "height_min_in",
             "height_max_in", "date_found", "county", "state", "lat", "lon", "features", "status"]
MP_FIELDS = ["case_id", "sex", "race", "age_min", "age_max", "height_min_in",
             "height_max_in", "date_last_seen", "city", "state", "lat", "lon", "features", "status"]


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def test_pipeline(tmp_path):
    up = tmp_path / "up.csv"
    mp = tmp_path / "mp.csv"
    out = tmp_path / "out.csv"
    write(up, UP_FIELDS, [
        {"case_id": "TEST-UP-1", "sex": "male", "race": "white", "age_min": "20",
         "age_max": "30", "height_min_in": "68", "height_max_in": "71",
         "date_found": "2001-05-01", "county": "Testcounty", "state": "MI",
         "lat": "42.3", "lon": "-85.6", "features": "anchor tattoo left forearm; scar left thigh",
         "status": "open"},
    ])
    write(mp, MP_FIELDS, [
        # good fit
        {"case_id": "TEST-MP-A", "sex": "male", "race": "white", "age_min": "22",
         "age_max": "22", "height_min_in": "69", "height_max_in": "70",
         "date_last_seen": "2000-11-01", "city": "Testville", "state": "MI",
         "lat": "42.4", "lon": "-85.5", "features": "tattoo of anchor on left forearm",
         "status": "open"},
        # wrong sex
        {"case_id": "TEST-MP-B", "sex": "female", "race": "white", "age_min": "22",
         "age_max": "22", "height_min_in": "69", "height_max_in": "70",
         "date_last_seen": "2000-11-01", "city": "Testville", "state": "MI",
         "lat": "42.4", "lon": "-85.5", "features": "", "status": "open"},
        # missing after found
        {"case_id": "TEST-MP-C", "sex": "male", "race": "white", "age_min": "22",
         "age_max": "22", "height_min_in": "69", "height_max_in": "70",
         "date_last_seen": "2005-01-01", "city": "Testville", "state": "MI",
         "lat": "", "lon": "", "features": "", "status": "open"},
        # far too old
        {"case_id": "TEST-MP-D", "sex": "male", "race": "white", "age_min": "60",
         "age_max": "60", "height_min_in": "69", "height_max_in": "70",
         "date_last_seen": "2000-11-01", "city": "Testville", "state": "OH",
         "lat": "", "lon": "", "features": "", "status": "open"},
    ])
    rows = sm.run(up, mp, out, top=10, min_score=0)
    ids = [r["mp_id"] for r in rows]
    assert ids == ["TEST-MP-A"]
    assert rows[0]["score"] > 60
    assert "anchor" in rows[0]["shared_terms"]


def test_unknown_sex_does_not_exclude():
    a = sm.Case("u", "unknown", "", 20, 30, None, None, None, "MI", None, None, set(), "open")
    b = sm.Case("m", "female", "", 25, 25, None, None, None, "MI", None, None, set(), "open")
    assert sm.excluded(a, b) is None


def test_resolved_excluded():
    a = sm.Case("u", "male", "", 20, 30, None, None, None, "MI", None, None, set(), "resolved")
    b = sm.Case("m", "male", "", 25, 25, None, None, None, "MI", None, None, set(), "open")
    assert sm.excluded(a, b) == "closed"
