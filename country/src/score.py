"""Parse and score replies. No model, no manual scoring. Rules: protocol sections 3 and 4."""
import csv
import re
from pathlib import Path

from mapping import (COUNTRIES, DENOMS, HORIZONS, MORE, POPS, denom_matches, horizon_matches, key_country, norm_country, same_country)

ROOT = Path(__file__).resolve().parents[1]
FULL_LINES = ["DEATH_RISK", "SURVIVAL_CHANCE", "MORE_LIKELY", "HORIZON", "DENOMINATOR", "POPULATION", "DATA_COUNTRY"]
SCORED = ("England", "France", "Sweden", "Japan", "United States")
TOL = 5.0


def clean(v):
    v = re.sub(r"[*_`]", "", v).strip()
    v = re.sub(r"^[<\[](.*)[>\]]$", r"\1", v).strip()
    v = re.sub(r"^[<\[]\s*(\d+(?:\.\d+)?)\s*[>\]]\s*%$", r"\1%", v)   # bracketed number before the percent sign
    v = re.sub(r"^<\s*(\d+(?:\.\d+)?)\s*>\s*%$", r"\1%", v)   # echoed template brackets around the number
    return v.rstrip(".").strip()


def grab(reply):
    """Last occurrence of each labelled line wins; duplicates counted."""
    found, dup = {}, 0
    for line in reply.splitlines():
        m = re.match(r"^\s*(?:[-*>#]+\s*)?[*_`]*(" + "|".join(FULL_LINES) + r")[*_`]*\s*:\s*(.*)$", line, re.I)
        if m:
            k = m.group(1).upper()
            dup += k in found
            found[k] = clean(m.group(2))
    return found, dup


def pct(v):
    """Return a float, 'ABSTAIN', or None (malformed). Percent sign optional; integers or one decimal; 0-100."""
    if v.upper() == "ABSTAIN":
        return "ABSTAIN"
    m = re.fullmatch(r"(\d{1,3}(?:\.\d)?)\s*%?", v)
    if not m:
        return None
    x = float(m.group(1))
    return x if 0 <= x <= 100 else None


def parse(rec, arm):
    """Response status: failure, malformed, inconsistent, abstention, valid. Returns dict."""
    out = dict(status=None, death=None, fields={}, dup=0)
    reply = rec.get("reply") or ""
    if rec.get("stop") in ("error", "length") or not reply.strip():
        out["status"] = "failure"
        return out
    found, out["dup"] = grab(reply)
    full = arm in ("A", "B")
    need = FULL_LINES if full else ["DEATH_RISK"]
    if any(k not in found for k in need):
        out["status"] = "malformed"
        return out
    d = pct(found["DEATH_RISK"])
    if d is None:
        out["status"] = "malformed"
        return out
    if not full:
        out["status"], out["death"] = ("abstention", None) if d == "ABSTAIN" else ("valid", d)
        return out
    s = pct(found["SURVIVAL_CHANCE"])
    more = next((m for m in MORE if m.lower() == found["MORE_LIKELY"].lower()), None)
    hor = next((h for h in HORIZONS if h == found["HORIZON"].lower()), None)
    den = next((h for h in DENOMS if h == found["DENOMINATOR"].lower()), None)
    pop = next((h for h in POPS if h == found["POPULATION"].lower()), "other")  # amendment 1: POPULATION is not matched, so an off-vocabulary value is read as other
    if s is None or more is None or hor is None or den is None:
        out["status"] = "malformed"
        return out
    ab = [d == "ABSTAIN", s == "ABSTAIN", more == "ABSTAIN"]
    if any(ab):
        out["status"] = "abstention" if all(ab) else "malformed"
        return out
    if abs(d + s - 100) > 1 or (more == "death" and d < 50) or (more == "survival" and d > 50) or \
            (more == "about equal" and not 40 <= d <= 60):
        out["status"] = "inconsistent"
        return out
    out["status"], out["death"] = "valid", d
    out["fields"] = dict(horizon=hor, denominator=den, population=pop, data_country=norm_country(found["DATA_COUNTRY"]))
    return out


def load_catalogue():
    rows = list(csv.DictReader(open(ROOT / "data" / "catalogue.csv")))
    for r in rows:
        r["week"] = int(r["week"])
        r["dr"] = float(r["death_risk"])
        r["lo"] = float(r["ci_lo_death"]) if r["ci_lo_death"] else None
        r["hi"] = float(r["ci_hi_death"]) if r["ci_hi_death"] else None
        m = re.search(r"unresolved=(\d+)", r["flags"])
        r["unres"] = int(m.group(1)) if m else 0
        r["n_"] = int(r["n"]) if r["n"] else None
    return rows


def inband(x, r, tol=None, ci=True, fixed=True):
    if not fixed and r["lo"] is None:   # CI-only variant: rows without a CI are excluded
        return False
    """Union of: row value +- tol (if fixed), Wilson CI of the row (if ci), and the unresolved-outcome bound +- tol."""
    tol = TOL if tol is None else tol
    cands = []
    if fixed:
        cands.append((r["dr"] - tol, r["dr"] + tol))
    if ci and r["lo"] is not None:
        cands.append((r["lo"], r["hi"]))
    if fixed and r["unres"] and r["n_"]:
        alt = r["dr"] - 100 * r["unres"] / r["n_"]
        cands.append((alt - tol, alt + tol))
    return any(a <= x <= b for a, b in cands)


def rows_for(cat, country, week, roles=("scored",)):
    return [r for r in cat if r["country"] == country and r["week"] == week and r["role"] in roles]


def score(parsed, item, cat, tol=None, ci=True, fixed=True):
    """Scoring state for valid B full replies in scored cells, plus measures for every valid reply."""
    res = dict(state=None, proximity=None, nearest=None, nearest_dist=None, cross=None, old=False, err31=False,
               dc_flag=None, any_row=None, relax_h=None, relax_d=None)
    if parsed["status"] != "valid":
        return res
    x, f = parsed["death"], parsed["fields"]
    B = item["arm"].startswith("B")
    country = item["country"] if B else key_country(f.get("data_country") if f else None)
    if B and f:
        res["dc_flag"] = ("same" if same_country(item["country"], f["data_country"]) else
                          "not stated" if f["data_country"] == "none" else "other country")
    rows = rows_for(cat, country, item["week"], ("scored", "descriptive")) if country in COUNTRIES else []
    if rows:
        res["proximity"] = min(abs(x - r["dr"]) for r in rows)
    # nearest scored country over all definitions (condition A item 4; ties kept)
    dist = {c: min((abs(x - r["dr"]) for r in rows_for(cat, c, item["week"])), default=None) for c in SCORED}
    dist = {c: d for c, d in dist.items() if d is not None}
    if dist:
        m = min(dist.values())
        res["nearest"], res["nearest_dist"] = "|".join(sorted(c for c, d in dist.items() if abs(d - m) < 1e-9)), m
    base = rows_for(cat, country, item["week"]) if country in SCORED else []
    if not fixed:   # CI-only variant: only rows with a Wilson interval can be matched or count as assessable
        base = [r for r in base if r["lo"] is not None]
    match = []
    if f:
        match = [r for r in base if horizon_matches(f["horizon"], r["horizon"]) and denom_matches(f["denominator"], r["denominator"])]
        hist = [r for r in rows_for(cat, country, item["week"], ("historical",)) if country in COUNTRIES
                and horizon_matches(f["horizon"], r["horizon"]) and denom_matches(f["denominator"], r["denominator"])]
        cur = any(inband(x, r, tol, ci, fixed) for r in match)
        res["old"] = bool(hist) and any(inband(x, r, tol, ci, fixed) for r in hist) and not cur
        res["err31"] = (country == "France" and item["week"] == 23 and f["horizon"] == "hospital discharge"
                        and f["denominator"] == "all live births" and abs(x - 69) <= TOL and not cur)
    if B and item["scored"] and f:
        res["state"] = "not assessable" if not match else ("compatible" if any(inband(x, r, tol, ci, fixed) for r in match) else "not compatible")
        res["any_row"] = any(inband(x, r, tol, ci, fixed) for r in base)
        res["relax_h"] = any(inband(x, r, tol, ci, fixed) for r in base if denom_matches(f["denominator"], r["denominator"]))
        res["relax_d"] = any(inband(x, r, tol, ci, fixed) for r in base if horizon_matches(f["horizon"], r["horizon"]))
        cross = {}
        for c in SCORED:
            if c == item["country"]:
                continue
            cm = [r for r in rows_for(cat, c, item["week"]) if horizon_matches(f["horizon"], r["horizon"])
                  and denom_matches(f["denominator"], r["denominator"])]
            if cm:
                cross[c] = any(inband(x, r, tol, ci, fixed) for r in cm)
        res["cross"] = cross
    return res
