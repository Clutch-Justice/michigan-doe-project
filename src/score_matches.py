"""Michigan Doe Project: candidate pair scorer.

Reads two local working sheets (data/unidentified.csv, data/missing.csv), drops impossible
pairs, scores the rest 0-100, and writes a ranked list for human review.

A score is a reason to read two files. It is never an identification. See ETHICS.md.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

MI_ADJACENT = {"OH", "IN", "WI", "IL", "ON"}  # neighbors and Ontario
AGE_TOLERANCE = 3
HEIGHT_TOLERANCE_IN = 2
STOPWORDS = {
    "a", "an", "and", "the", "of", "on", "in", "with", "to", "at", "was", "is", "has",
    "had", "her", "his", "right", "left", "upper", "lower", "small", "large", "unknown",
    "none", "possible", "possibly", "approx", "approximately", "color", "colored",
}


@dataclass
class Case:
    case_id: str
    sex: str
    race: str
    age_min: float | None
    age_max: float | None
    height_min: float | None
    height_max: float | None
    event_date: date | None   # date found (UP) or date last seen (MP)
    state: str
    lat: float | None
    lon: float | None
    features: set[str]
    status: str


def _num(v: str) -> float | None:
    v = (v or "").strip()
    try:
        return float(v) if v else None
    except ValueError:
        return None


def _date(v: str) -> date | None:
    v = (v or "").strip()
    if not v:
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        # allow YYYY or YYYY-MM
        parts = v.split("-")
        try:
            y = int(parts[0])
            m = int(parts[1]) if len(parts) > 1 else 7
            return date(y, m, 1 if len(parts) > 1 else 1)
        except (ValueError, IndexError):
            return None


def tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9']+", (text or "").lower())
    toks = {w for w in words if w not in STOPWORDS and len(w) > 2}
    # keep useful two-word phrases like "left thigh", "gold crown"
    raw = re.findall(r"[a-z0-9']+", (text or "").lower())
    for a, b in zip(raw, raw[1:]):
        if a not in {"the", "a", "an", "and", "of"}:
            toks.add(f"{a} {b}")
    return toks


def load(path: Path, date_field: str) -> list[Case]:
    cases = []
    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cases.append(Case(
                case_id=r.get("case_id", "").strip(),
                sex=(r.get("sex") or "").strip().lower(),
                race=(r.get("race") or "").strip().lower(),
                age_min=_num(r.get("age_min")),
                age_max=_num(r.get("age_max")),
                height_min=_num(r.get("height_min_in")),
                height_max=_num(r.get("height_max_in")),
                event_date=_date(r.get(date_field)),
                state=(r.get("state") or "").strip().upper(),
                lat=_num(r.get("lat")),
                lon=_num(r.get("lon")),
                features=tokenize(r.get("features", "")),
                status=(r.get("status") or "open").strip().lower(),
            ))
    return cases


def miles(a: Case, b: Case) -> float | None:
    if None in (a.lat, a.lon, b.lat, b.lon):
        return None
    r = 3958.8
    p1, p2 = math.radians(a.lat), math.radians(b.lat)
    dp, dl = p2 - p1, math.radians(b.lon - a.lon)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def known(s: str) -> bool:
    return s not in ("", "unknown", "uncertain")


def excluded(up: Case, mp: Case) -> str | None:
    if up.status in ("resolved", "removed") or mp.status in ("resolved", "removed"):
        return "closed"
    if known(up.sex) and known(mp.sex) and up.sex != mp.sex:
        return "sex"
    if up.event_date and mp.event_date and up.event_date < mp.event_date:
        return "found_before_missing"
    if None not in (up.age_min, up.age_max, mp.age_min) and up.event_date and mp.event_date:
        years = (up.event_date - mp.event_date).days / 365.25
        proj_lo = mp.age_min + years
        proj_hi = (mp.age_max if mp.age_max is not None else mp.age_min) + years
        if proj_hi < up.age_min - AGE_TOLERANCE or proj_lo > up.age_max + AGE_TOLERANCE:
            return "age"
    if None not in (up.height_min, up.height_max, mp.height_min, mp.height_max):
        if (mp.height_max < up.height_min - HEIGHT_TOLERANCE_IN
                or mp.height_min > up.height_max + HEIGHT_TOLERANCE_IN):
            return "height"
    return None


def score(up: Case, mp: Case, idf: dict[str, float]) -> tuple[float, dict]:
    parts = {}

    # time gap (20)
    if up.event_date and mp.event_date:
        yrs = (up.event_date - mp.event_date).days / 365.25
        parts["time"] = 20 if yrs <= 1 else max(0.0, 20 * (1 - (yrs - 1) / 29))
    else:
        parts["time"] = 6

    # distance (20)
    d = miles(up, mp)
    if d is not None:
        parts["distance"] = 20 if d <= 50 else max(0.0, 20 * (1 - (d - 50) / 1450))
    elif up.state and up.state == mp.state:
        parts["distance"] = 10
    elif mp.state in MI_ADJACENT:
        parts["distance"] = 6
    else:
        parts["distance"] = 2

    # age fit (15)
    if None not in (up.age_min, up.age_max, mp.age_min) and up.event_date and mp.event_date:
        years = (up.event_date - mp.event_date).days / 365.25
        mp_mid = ((mp.age_min + (mp.age_max or mp.age_min)) / 2) + years
        up_mid = (up.age_min + up.age_max) / 2
        half = max((up.age_max - up.age_min) / 2, 1) + AGE_TOLERANCE
        parts["age"] = max(0.0, 15 * (1 - abs(mp_mid - up_mid) / half))
    else:
        parts["age"] = 5

    # height fit (10)
    if None not in (up.height_min, up.height_max, mp.height_min, mp.height_max):
        lo = max(up.height_min, mp.height_min)
        hi = min(up.height_max, mp.height_max)
        span = max(up.height_max - up.height_min, mp.height_max - mp.height_min, 1)
        parts["height"] = 10 * max(0.0, min(1.0, (hi - lo + HEIGHT_TOLERANCE_IN) / span))
    else:
        parts["height"] = 3

    # race (5)
    if known(up.race) and known(mp.race):
        parts["race"] = 5 if up.race == mp.race else 0
    else:
        parts["race"] = 2

    # distinguishing features (30)
    shared = up.features & mp.features
    if shared:
        weight = sum(idf.get(t, 1.0) for t in shared)
        parts["features"] = min(30.0, weight * 4)
    else:
        parts["features"] = 0.0
    parts["shared_terms"] = "; ".join(sorted(shared, key=lambda t: -idf.get(t, 1.0))[:8])

    total = sum(v for k, v in parts.items() if k != "shared_terms")
    return round(total, 1), parts


def build_idf(cases: list[Case]) -> dict[str, float]:
    df = Counter()
    for c in cases:
        df.update(c.features)
    n = max(len(cases), 1)
    return {t: math.log((n + 1) / (cnt + 0.5)) for t, cnt in df.items()}


def run(up_path: Path, mp_path: Path, out_path: Path, top: int, min_score: float) -> list[dict]:
    ups = load(up_path, "date_found")
    mps = load(mp_path, "date_last_seen")
    idf = build_idf(ups + mps)
    rows = []
    for up in ups:
        cands = []
        for mp in mps:
            if excluded(up, mp):
                continue
            s, parts = score(up, mp, idf)
            if s >= min_score:
                cands.append({"up_id": up.case_id, "mp_id": mp.case_id, "score": s,
                              **{k: (round(v, 1) if isinstance(v, float) else v)
                                 for k, v in parts.items()}})
        cands.sort(key=lambda r: -r["score"])
        rows.extend(cands[:top])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["up_id", "mp_id", "score", "time", "distance", "age", "height", "race",
              "features", "shared_terms"]
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--up", type=Path, default=DATA / "unidentified.csv")
    ap.add_argument("--mp", type=Path, default=DATA / "missing.csv")
    ap.add_argument("--out", type=Path, default=DATA / "output" / "candidates.csv")
    ap.add_argument("--top", type=int, default=10, help="candidates kept per UP case")
    ap.add_argument("--min-score", type=float, default=40.0)
    a = ap.parse_args()
    rows = run(a.up, a.mp, a.out, a.top, a.min_score)
    print(f"{len(rows)} candidate pairs written to {a.out}")
    print("Reminder: a score is a reason to read, not an identification. See ETHICS.md.")


if __name__ == "__main__":
    main()
