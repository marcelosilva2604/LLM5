"""Post hoc analyses added after external audit. No reply is rescored against a changed catalogue.

  python src/posthoc.py results/raw/main-XXXX.jsonl results/raw/paid-main.jsonl

(1) Own-minus-other agreement resampling the country-week cells (10,000 resamples, seed 5).
(2) Japan with the discharge figures of Isayama 2024 (doi 10.1136/archdischild-2023-326355; abstract), which was
    not in the catalogue: births 2018-2020, survival to NICU discharge among infants actively resuscitated,
    183/291 at 22 weeks and 594/745 at 23 weeks. Same tolerance rule as the primary analysis (5 points, or the
    Wilson interval of the row).
(3) Valid replies per cell for Table 3.
(4) Earlier cohorts, broad version: historical plus sensitivity rows of earlier birth years.
"""
import sys
from pathlib import Path

import numpy as np

import score
from analyze import flags, load
from make_main_tables import matched
from mapping import denom_matches, horizon_matches

ROOT = Path(__file__).resolve().parents[1]
JAPAN = {22: (183, 291), 23: (594, 745)}


def main(*paths):
    lines = []
    rng = np.random.default_rng(5)
    for label, path in zip(("open-weight", "commercial"), paths):
        sc = flags(load(path))
        x = matched(sc)
        x["d"] = x.own - x.oth
        g = x.groupby(["country", "week"]).d.agg(["sum", "count"]).to_numpy()
        idx = rng.integers(0, len(g), (10000, len(g)))
        lo, hi = np.percentile(g[idx, 0].sum(1) / g[idx, 1].sum(1), [2.5, 97.5])
        lines.append(f"{label}: cell bootstrap, {len(g)} cells, difference {100 * x.d.mean():.1f}, {100 * lo:.1f} to {100 * hi:.1f}")
        v = sc[sc.valid & (sc.country == "Japan") & sc.week.isin(JAPAN)]
        n = ok = 0
        for r in v.itertuples():
            if horizon_matches(r.horizon, "hospital discharge") and denom_matches(r.denom, "survival-focused care"):
                surv, total = JAPAN[int(r.week)]
                dr = 100 * (1 - surv / total)
                p, z = dr / 100, 1.959964
                centre = (p + z * z / (2 * total)) / (1 + z * z / total)
                half = z / (1 + z * z / total) * (p * (1 - p) / total + z * z / (4 * total * total)) ** .5
                wl, wh = 100 * (centre - half), 100 * (centre + half)
                n += 1
                ok += abs(r.death - dr) <= 5 or wl <= r.death <= wh
        lines.append(f"{label}: Japan 22-23 weeks, valid {len(v)}, assessable with Isayama 2024 {n}, compatible {ok}")
        full = load(path)
        b = full[(full.arm == "B") & (full.status == "valid")]
        counts = b.groupby(["country", "week"]).size()
        scheduled = full[full.arm == "B"].groupby(["country", "week"]).size()
        short = {f"{c} {w}": f"{int(counts.get((c, w), 0))}/{int(s)}" for (c, w), s in scheduled.items() if counts.get((c, w), 0) < s}
        lines.append(f"{label}: scheduled per cell {sorted(set(scheduled))}; cells with fewer valid replies {short}")
    cat = score.load_catalogue()
    for label, path in zip(("open-weight", "commercial"), paths):
        sc = flags(load(path))
        testable = also = 0
        for r in sc[sc.compat].itertuples():
            current = max(q["birth_to"] for q in score.rows_for(cat, r.country, int(r.week)))
            old = [q for q in score.rows_for(cat, r.country, int(r.week), ("historical", "sensitivity"))
                   if q["birth_to"] < current and horizon_matches(r.horizon, q["horizon"]) and denom_matches(r.denom, q["denominator"])]
            testable += bool(old)
            also += any(score.inband(r.death, q) for q in old)
        lines.append(f"{label}: earlier cohorts, broad: {also} also compatible of {testable} testable, {int(sc.compat.sum())} compatible")
    (ROOT / "results" / "tables" / "posthoc.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:])
