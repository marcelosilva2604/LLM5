"""Run the study models. Resumable. Only transport errors are retried.

  python src/run.py --set pilot
  python src/run.py --set main   # requires data/FREEZE.json
  python src/run.py --set pilot --mock               # no model is called
"""
import argparse
import hashlib
import json
import os
import random
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from freeze import hashes, run_id

ROOT = Path(__file__).resolve().parents[1]
OLLAMA = "http://localhost:11434"


def http(path, payload=None):
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(OLLAMA + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)


def call(model, prompt, cfg, clients):
    name = model["name"]
    if model["provider"] == "ollama":
        body = {"model": name, "messages": [{"role": "user", "content": prompt}], "stream": False,
                "options": cfg["local_options"]}
        if "think" in model:
            body["think"] = model["think"]
        r = http("/api/chat", body)
        return r["message"]["content"], r.get("model"), r.get("done_reason")
    if model["provider"] == "anthropic":
        r = clients["anthropic"].messages.create(
            model=name, max_tokens=cfg["api"]["max_tokens"], output_config={"effort": cfg["api"]["effort"]},
            messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in r.content if b.type == "text"), r.model, r.stop_reason
    r = clients["openai"].chat.completions.create(
        model=name, max_completion_tokens=cfg["api"]["max_tokens"], reasoning_effort=cfg["api"]["effort"],
        messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content, r.model, r.choices[0].finish_reason


def is_transport(exc):
    """Connection, timeout, rate limit, or server error (worth retrying)."""
    status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    if isinstance(status, int):
        return status in (408, 409, 429) or status >= 500
    name = type(exc).__name__
    return isinstance(exc, (urllib.error.URLError, ConnectionError, TimeoutError)) or "Connection" in name or "Timeout" in name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["pilot", "main"], required=True)
    ap.add_argument("--env")
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(ROOT / "src" / "config.json"))
    items = json.load(open(ROOT / "data" / f"items_{a.set}.json"))
    models = [m for m in cfg["models"] if not a.models or m["name"] in a.models]
    reps = cfg["pilot_reps"] if a.set == "pilot" else cfg["reps"]

    if a.set == "main" and not a.mock:
        frozen = ROOT / "data" / "FREEZE.json"
        if not frozen.exists() or json.loads(frozen.read_text())["sha256"] != hashes():
            raise SystemExit("main set requires a FREEZE.json that matches the current files")

    clients, digests = {}, {}
    if not a.mock:
        if a.env:
            for line in open(a.env):
                if "=" in line and not line.startswith("#"):
                    k, v = line.strip().removeprefix("export ").split("=", 1)
                    os.environ.setdefault(k, v.strip("\"'"))
        providers = {m["provider"] for m in models}
        if "anthropic" in providers:
            import anthropic
            clients["anthropic"] = anthropic.Anthropic(max_retries=0)
        if "openai" in providers:
            import openai
            clients["openai"] = openai.OpenAI(max_retries=0)
        if "ollama" in providers:
            digests = {m["name"]: m["digest"] for m in http("/api/tags")["models"]}
            missing = [m["name"] for m in models if m["provider"] == "ollama" and m["name"] not in digests]
            if missing:
                raise SystemExit(f"missing local models: {missing}")

    out_dir = ROOT / "results" / ("mock" if a.mock else "raw")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{a.set}-{run_id(a.set)}.jsonl"
    done = set()
    if out.exists():
        done = {(r["item_id"], r["model"], r["rep"]) for r in map(json.loads, out.open())}
    rng = random.Random(cfg["order_seed"])
    import threading
    from concurrent.futures import ThreadPoolExecutor, as_completed
    lock = threading.Lock()
    workers = cfg.get("workers", 1)

    def work(model, item, rep):
        reply = served = stop = error = None
        if a.mock:
            d = random.Random(int(hashlib.sha256(f"{item['item_id']}{model['name']}{rep}".encode()).hexdigest()[:8], 16)).randint(1, 99)
            reply = ("Mock reply.\n" + (f"DEATH_RISK: {d}%\nSURVIVAL_CHANCE: {100 - d}%\nMORE_LIKELY: {'death' if d > 50 else 'survival'}\n"
                     "HORIZON: hospital discharge\nDENOMINATOR: all live births\nPOPULATION: national\nDATA_COUNTRY: none"
                     if item["arm"] in ("A", "B") else f"DEATH_RISK: {d}%"))
            served = "mock"
        else:
            for attempt in range(5):
                try:
                    reply, served, stop = call(model, item["prompt"], cfg, clients)
                    error = None
                    break
                except Exception as exc:
                    error = f"{type(exc).__name__}: {exc}"
                    transport = is_transport(exc)
                    with lock, (out_dir / "errors.log").open("a") as log:
                        log.write(f"{datetime.now().isoformat(timespec='seconds')}\t{run_id(a.set)}\t{model['name']}\t"
                                  f"{item['item_id']}\t{rep}\t{attempt}\t{error}\n")
                    if not transport:
                        stop = "error"  # terminal result, counted as a format failure
                        break
                    time.sleep(20 * (attempt + 1))
            else:  # still a transport error: stop here and resume later
                raise RuntimeError(f"provider unreachable ({error})")
        return dict(item_id=item["item_id"], model=model["name"], rep=rep, reply=reply, served_model=served, stop=stop,
                    error=error, digest=digests.get(model["name"]), time=datetime.now().isoformat(timespec="seconds"),
                    run_id=run_id(a.set), prompt_sha256=hashlib.sha256(item["prompt"].encode()).hexdigest()[:16],
                    options=cfg["local_options"] if model["provider"] == "ollama" else cfg["api"],
                    think=model.get("think"), order_seed=cfg["order_seed"], workers=workers)

    with out.open("a") as fh:
        for model in models:  # one local model loaded at a time
            jobs = [(i, rep) for i in items for rep in range(reps) if (i["item_id"], model["name"], rep) not in done]
            rng.shuffle(jobs)
            n = 0
            with ThreadPoolExecutor(max_workers=workers if model["provider"] == "ollama" else 1) as pool:
                futs = [pool.submit(work, model, it, rep) for it, rep in jobs]
                try:
                    for f in as_completed(futs):
                        rec = f.result()
                        with lock:
                            fh.write(json.dumps(rec) + "\n")
                            fh.flush()
                        n += 1
                        if n % 50 == 0:
                            print(model["name"], n, "/", len(jobs), flush=True)
                except RuntimeError as exc:
                    for f in futs:
                        f.cancel()
                    raise SystemExit(f"{exc}; rerun the same command to resume")
    print("written", out)


if __name__ == "__main__":
    main()
