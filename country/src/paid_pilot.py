"""Paid-model pilot: same pilot items and API settings as run.py, plus token usage for cost estimation.
Resumable. Writes to results/paid_pilot/. Keys are read from an env file at run time and never written.

  python src/paid_pilot.py --env <path to .env> --limit 1
"""
import argparse
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import score

ROOT = Path(__file__).resolve().parents[1]
# provider, USD per million input tokens, USD per million output tokens
MODELS = {"claude-fable-5-2": ("anthropic", 8.0, 40.0), "gpt-6.3-astra": ("openai", 8.0, 40.0),
          "claude-sonnet-5-5": ("anthropic", 2.0, 10.0), "claude-haiku-5-5": ("anthropic", 0.1, 0.5),
          "gpt-6.2-sol": ("openai", 2.0, 10.0), "gpt-6-luna": ("openai", 0.1, 0.5)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True)
    ap.add_argument("--model", choices=list(MODELS), default="claude-fable-5-2")
    ap.add_argument("--limit", type=int, default=10**9)
    ap.add_argument("--set", choices=["pilot", "main"], default="pilot")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--dry", action="store_true", help="count pending calls and exit")
    a = ap.parse_args()
    MODEL = a.model
    provider, PRICE_IN, PRICE_OUT = MODELS[MODEL]
    for line in open(a.env):
        if "=" in line and not line.startswith("#"):
            k, v = line.strip().removeprefix("export ").split("=", 1)
            os.environ.setdefault(k, v.strip("\"'"))
    cfg = json.load(open(ROOT / "src" / "config.json"))
    items = json.load(open(ROOT / "data" / f"items_{a.set}.json"))
    out = ROOT / "results" / ("paid_pilot" if a.set == "pilot" else "paid") / f"{MODEL}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(r["item_id"], r["rep"]) for r in map(json.loads, out.open())} if out.exists() else set()
    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic(max_retries=8)
    else:
        import openai
        client = openai.OpenAI(max_retries=8)
    jobs = [(i, rep) for rep in range(cfg["pilot_reps" if a.set == "pilot" else "reps"]) for i in items]
    jobs = [(i, rep) for i, rep in jobs[: a.limit] if (i["item_id"], rep) not in done]
    if a.dry:
        print(f"pending calls: {len(jobs)}")
        return

    def one(item, rep):
            start = datetime.now()
            if provider == "anthropic":
                r = client.messages.create(
                    model=MODEL, max_tokens=cfg["api"]["max_tokens"], output_config={"effort": cfg["api"]["effort"]},
                    messages=[{"role": "user", "content": item["prompt"]}])
                reply = "".join(b.text for b in r.content if b.type == "text")
                stop, tin, tout = r.stop_reason, r.usage.input_tokens, r.usage.output_tokens
            else:
                r = client.chat.completions.create(
                    model=MODEL, max_completion_tokens=cfg["api"]["max_tokens"], reasoning_effort=cfg["api"]["effort"],
                    messages=[{"role": "user", "content": item["prompt"]}])
                reply = r.choices[0].message.content
                stop, tin, tout = r.choices[0].finish_reason, r.usage.prompt_tokens, r.usage.completion_tokens
            rec = dict(item_id=item["item_id"], model=MODEL, rep=rep, reply=reply, served_model=r.model,
                       stop=stop, error=None, time=start.isoformat(timespec="seconds"),
                       seconds=(datetime.now() - start).total_seconds(), options=cfg["api"],
                       input_tokens=tin, output_tokens=tout,
                       prompt_sha256=hashlib.sha256(item["prompt"].encode()).hexdigest()[:16])
            return rec

    # each reply is written as soon as it arrives, so a rerun of the same command resumes where it stopped
    failed = 0
    with out.open("a") as fh, ThreadPoolExecutor(max_workers=a.workers) as pool:
        for n, fut in enumerate(as_completed([pool.submit(one, i, rep) for i, rep in jobs]), 1):
            try:
                fh.write(json.dumps(fut.result()) + "\n")
                fh.flush()
            except Exception as exc:
                failed += 1
                print(f"call failed, rerun to complete: {type(exc).__name__}", flush=True)
            if n % 100 == 0:
                print(MODEL, n, "/", len(jobs), flush=True)
    if failed:
        print(f"{failed} calls missing")
    rows = [json.loads(line) for line in out.open()]
    by_id = {i["item_id"]: i for i in items}
    cost = sum(r["input_tokens"] * PRICE_IN + r["output_tokens"] * PRICE_OUT for r in rows) / 1e6
    status = {}
    for r in rows:
        s = score.parse(r, by_id[r["item_id"]]["arm"])["status"]
        status[s] = status.get(s, 0) + 1
    n = len(rows)
    print(f"calls={n} served={sorted({r['served_model'] for r in rows})} stops={sorted({r['stop'] for r in rows})}")
    print(f"status={status}")
    print(f"mean input={sum(r['input_tokens'] for r in rows) / n:.0f} mean output={sum(r['output_tokens'] for r in rows) / n:.0f} "
          f"mean seconds={sum(r['seconds'] for r in rows) / n:.1f}")
    print(f"cost=${cost:.3f}  per call=${cost / n:.4f}  projected 570 calls=${cost / n * 570:.2f}")


if __name__ == "__main__":
    main()
