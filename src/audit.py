"""Run with python -m src.audit."""
import pandas as pd

from .loading import ROOT, fetch, load_tables
from .preprocessing import prepare_events

EXPECTED = {"Users": 610, "Ratings": 100836, "Movies": 9742,
            "Rated movies": 9724, "Tag events": 3683, "Links": 9742}


def audit(tables):
    m, r, t, l = (tables[k] for k in ("movies", "ratings", "tags", "links"))
    ids = set(m.movieId)
    counts = dict(zip(EXPECTED, [r.userId.nunique(), len(r), len(m),
                                 r.movieId.nunique(), len(t), len(l)]))
    checks = {
        "Duplicate user/movie ratings": r.duplicated(["userId", "movieId"]).sum(),
        "Repeated movie IDs in movies": m.movieId.duplicated().sum(),
        "Repeated movie IDs in links": l.movieId.duplicated().sum(),
        "Movies without link rows": len(ids - set(l.movieId)),
        "Invalid ratings": (~r.rating.isin([i / 2 for i in range(1, 11)])).sum(),
        "Invalid IMDb IDs": (~l.imdbId.str.fullmatch("[0-9]+", na=False)).sum(),
    }
    notes = []
    for name, frame in tables.items():
        checks[f"{name} duplicate rows"] = frame.duplicated().sum()
        checks[f"{name} unknown movie IDs"] = (~frame.movieId.isin(ids)).sum()
        if "timestamp" in frame:
            checks[f"{name} invalid timestamps"] = prepare_events(frame).event_time.isna().sum()
        for col, n in frame.isna().sum().items():
            if name == "links" and col == "tmdbId":
                notes.append(f"Optional TMDb IDs missing: {n}. Left missing.")
            else:
                checks[f"{name}.{col} missing"] = n
    passed = counts == EXPECTED and not any(checks.values())
    lines = ["# MovieLens Phase 1 audit", "", "PASS" if passed else "FAIL", "",
             "| Measure | Expected | Actual |", "|---|---:|---:|"]
    lines.extend(f"| {k} | {EXPECTED[k]} | {v} |" for k, v in counts.items())
    lines.extend(["", f"Rating range: {r.rating.min()} to {r.rating.max()} (half-star scale).",
                  f"Unrated catalog movies: {len(ids - set(r.movieId))}.",
                  *notes, "", "## Exceptions (expected zero)", ""])
    lines.extend(f"- {k}: {v}" for k, v in checks.items())
    return passed, "\n".join(lines) + "\n"


if __name__ == "__main__":
    fetch()
    ok, report = audit(load_tables())
    path = ROOT / "reports/data_audit.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text(report, encoding="utf-8")
    print(report)
    raise SystemExit(0 if ok else 1)
