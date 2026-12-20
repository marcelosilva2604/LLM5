"""Hash the key, cards, items, code, and config. Run once, after the pilot gate."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["../docs/PROTOCOL_v6_clean.md", "data/catalogue.csv", "data/items_main.json", "data/items_pilot.json",
         "src/config.json", "src/build_catalogue.py", "src/build_items.py", "src/score.py", "src/mapping.py",
         "src/run.py", "src/analyze.py", "src/freeze.py", "src/make_figures.py", "src/paid_pilot.py", "src/make_main_tables.py", "src/posthoc.py", "src/make_tables.py", "src/pilot_gate.py",
         "tests/test_score.py", "data/extracted_rows.csv", "src/amendment_log.md"]


def run_id(name):
    """Identifier of a run: changes whenever prompts or settings change."""
    blob = (ROOT / "data" / f"items_{name}.json").read_bytes() + (ROOT / "src" / "config.json").read_bytes()
    return hashlib.sha256(blob).hexdigest()[:8]


def hashes():
    return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FILES}


if __name__ == "__main__":
    out = ROOT / "data" / "FREEZE.json"
    if out.exists() and "--force" not in sys.argv:
        raise SystemExit("FREEZE.json already exists")
    gate = ROOT / "results" / "pilot" / "gate.json"
    if not gate.exists() or json.loads(gate.read_text()) != {"run_id": run_id("pilot"), "pass": True}:
        raise SystemExit("freeze requires a passed pilot on the current prompts and settings")
    subprocess.run([sys.executable, str(ROOT / "tests" / "test_score.py")], check=True)
    out.write_text(json.dumps({"frozen_at": datetime.now().isoformat(timespec="seconds"),
                               "sha256": hashes()}, indent=1))
    print("frozen")
