"""Pilot gate: the parser and scorer run over every pilot call without exception; statuses are counted.
Writes results/pilot/gate.json. Pilot calls are not analyzed."""
import json
import sys
from pathlib import Path

import pandas as pd

import score
from freeze import run_id

ROOT = Path(__file__).resolve().parents[1]


def main():
    rid = run_id("pilot")
    files = sorted((ROOT / "results" / "raw").glob(f"pilot-{rid}.jsonl"))
    if not files:
        raise SystemExit("no pilot file for the current items and config")
    items = {i["item_id"]: i for i in json.load(open(ROOT / "data" / "items_pilot.json"))}
    cat = score.load_catalogue()
    cfg = json.load(open(ROOT / "src" / "config.json"))
    expected = len(items) * cfg["pilot_reps"] * len(cfg["models"])
    rows = [json.loads(l) for l in files[0].open()]
    status = []
    for rec in rows:
        it = items[rec["item_id"]]
        p = score.parse(rec, it["arm"])
        score.score(p, it, cat)
        status.append(dict(model=rec["model"], status=p["status"], hor=(p["fields"] or {}).get("horizon"),
                           den=(p["fields"] or {}).get("denominator")))
    df = pd.DataFrame(status)
    out = ROOT / "results" / "pilot"
    out.mkdir(parents=True, exist_ok=True)
    summary = df.groupby(["model", "status"]).size().unstack(fill_value=0)
    (out / "status_counts.txt").write_text(summary.to_string() + "\n\n" + str(df[df.status == "valid"].groupby(["hor", "den"]).size()))
    ok = len(rows) == expected
    (out / "gate.json").write_text(json.dumps({"run_id": rid, "pass": bool(ok)}))
    print(f"calls {len(rows)} of {expected}; gate pass = {ok}")
    print(summary.to_string())


if __name__ == "__main__":
    main()
