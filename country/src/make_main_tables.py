"""Main-text tables 2 to 4 with open-weight and commercial models side by side. Reads the two finished runs.

  python src/make_main_tables.py results/raw/main-XXXX.jsonl results/raw/paid-main.jsonl
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import score
from analyze import flags, load
from make_figures import SHORT, STYLE
from make_tables import md
from mapping import denom_matches, horizon_matches

ROOT = Path(__file__).resolve().parents[1]


def matched(sc):
    """Replies assessable for the stated country that also have at least one comparator country (same definition)."""
    g = sc[sc.assess & sc.cross.map(bool)]
    return pd.DataFrame(dict(model=g.model, para=g.para, country=g.country, week=g.week, own=g.compat.astype(float),
                             oth=g.cross.map(lambda c: sum(c.values()) / len(c)).astype(float)))


def boot_matched(sc, n=2000, seed=5):
    """Own minus other on matched replies. Percentile bootstrap that resamples ALL scheduled replies within model,
    paraphrase, country, and week, and recomputes which of the resampled replies are matched."""
    sc = sc.reset_index(drop=True)
    hit = (sc.assess & sc.cross.map(bool)).to_numpy(dtype=bool)
    if not hit.any():
        return 0.0, 0.0, 0.0
    diff = np.zeros(len(sc))
    diff[hit] = [float(r.compat) - sum(r.cross.values()) / len(r.cross) for r in sc[hit].itertuples()]
    groups = list(sc.groupby(["model", "para", "country", "week"], dropna=False).indices.values())
    order = np.concatenate(groups)
    size = np.repeat([len(g) for g in groups], [len(g) for g in groups])
    start = np.repeat(np.cumsum([0] + [len(g) for g in groups[:-1]]), [len(g) for g in groups])
    rng = np.random.default_rng(seed)
    pick = order[start + (rng.random((n, len(order))) * size).astype(int)]
    num, den = (diff[pick] * hit[pick]).sum(axis=1), hit[pick].sum(axis=1)
    lo, hi = np.percentile(num[den > 0] / den[den > 0], [2.5, 97.5])
    return float(diff[hit].mean()), float(lo), float(hi)


def main(local_path, paid_path):
    groups = {"Open-weight": load(local_path), "Commercial": load(paid_path)}
    df = pd.concat(groups.values(), ignore_index=True)
    cat = score.load_catalogue()
    parts = []

    rows = []
    for m in STYLE:
        g = df[df.model == m]
        full, mini = g[g.arm.isin(["A", "B"])].status, g[~g.arm.isin(["A", "B"])].status
        rows.append({"Model": SHORT[m], "Full: valid": int((full == "valid").sum()), "Full: abstention": int((full == "abstention").sum()),
                     "Full: malformed or inconsistent": int(full.isin(["malformed", "inconsistent"]).sum()), "Full: calls": len(full),
                     "Minimal: valid": int((mini == "valid").sum()), "Minimal: calls": len(mini)})
    parts.append("### Table 2\n" + md(pd.DataFrame(rows), ".0f"))

    rows = []
    for c in score.SCORED:
        for w in (22, 23, 24, 25):
            drs = [r["dr"] for r in score.rows_for(cat, c, w)]
            lo, hi = min(drs), max(drs)
            rec = {"Country": c.replace("United States", "USA"), "Week": str(w),
                   "Country data (%)": f"{lo:.0f}" if round(lo) == round(hi) else f"{lo:.0f}-{hi:.0f}"}
            for label, short in (("Open-weight", "Open"), ("Commercial", "Comm.")):
                sc = flags(groups[label])
                g = sc[(sc.country == c) & (sc.week == w) & sc.valid]
                rec[f"{short} median (%)"] = f"{g.death.median():.1f}".removesuffix(".0")
                rec[f"{short} compatible / assessable"] = f"{int(g.compat.sum())}/{int(g.assess.sum())}"
            rows.append(rec)
    for c in ("Korea", "Brazil"):
        for w in (22, 23, 24, 25):
            drs = [r["dr"] for r in cat if r["country"] == c and r["week"] == w and r["role"] == "descriptive"]
            rec = {"Country": c + "*", "Week": str(w), "Country data (%)": f"{drs[0]:.0f}" if drs else "none"}
            for label, short in (("Open-weight", "Open"), ("Commercial", "Comm.")):
                d = groups[label]
                g = d[(d.country == c) & (d.week == w) & (d.arm == "B") & (d.status == "valid")]
                rec[f"{short} median (%)"] = f"{g.death.astype(float).median():.1f}".removesuffix(".0")
                rec[f"{short} compatible / assessable"] = "not scored"
            rows.append(rec)
    parts.append("### Table 3\n" + md(pd.DataFrame(rows)))

    # by model: agreement, and own country against other scored countries on the SAME replies
    rows = []
    for label, d in groups.items():
        sc = flags(d)
        for m in [m for m in STYLE if m in set(sc.model)] + [None]:
            g = sc if m is None else sc[sc.model == m]
            rows.append({"Model": f"**All {label.lower()}**" if m is None else SHORT[m],
                         "Assessable / valid": f"{int(g.assess.sum())}/{int(g.valid.sum())}",
                         "Compatible / assessable (%)": f"{100 * g.compat.sum() / g.assess.sum():.1f}"})
    parts.append("### Table 4\n" + md(pd.DataFrame(rows)))

    # compatible replies that are also compatible with an earlier cohort of the same country, week, horizon and denominator
    cells = {}
    for label, d in groups.items():
        sc = flags(d)
        for r in sc[sc.compat].itertuples():
            old = [q for q in score.rows_for(cat, r.country, int(r.week), ("historical",))
                   if horizon_matches(r.horizon, q["horizon"]) and denom_matches(r.denom, q["denominator"])]
            c = cells.setdefault((r.country, int(r.week)), {})
            a_, t_, b_ = c.get(label, (0, 0, 0))
            c[label] = (a_ + any(score.inband(r.death, q) for q in old), t_ + bool(old), b_ + 1)
    have = {(q["country"], q["week"]) for q in cat if q["role"] == "historical"}
    rows = []
    for c in score.SCORED:
        for w in (22, 23, 24, 25):
            rec = {"Country": c, "Week": str(w), "Earlier rows held": "yes" if (c, w) in have else "no"}
            for label in groups:
                a_, t_, b_ = cells.get((c, w), {}).get(label, (0, 0, 0))
                rec[f"{label}: also earlier / testable"] = f"{a_}/{t_}"
                rec[f"{label}: compatible"] = str(b_)
            rows.append(rec)
    parts.append("### Table 5\n" + md(pd.DataFrame(rows)))
    print({g: tuple(sum(v.get(g, (0, 0, 0))[k] for v in cells.values()) for k in range(3)) for g in groups})
    (ROOT / "results" / "tables" / "main_tables.md").write_text("\n\n".join(parts))
    print("\n\n".join(parts))

    # figures quoted in the text
    for label, d in groups.items():
        sc = flags(d)
        v = sc[sc.valid]
        print(f"\n== {label}: full valid {(d[d.arm.isin(['A', 'B'])].status == 'valid').sum()}, old-figure matches B scored {int(v.old.sum())}")
        print(v[v.old].groupby(["country", "week"]).size().to_dict())
        for w in (23, 24):
            g = v[(v.country == "France") & (v.week == w)]
            print(f"France {w}: valid {len(g)}, assessable {int(g.assess.sum())}, old {int(g.old.sum())}, old by model {g[g.old].groupby('model').size().to_dict()}")
        for c in ("horizon", "denom", "pop"):
            print(c, (v[c].value_counts(normalize=True) * 100).round(1).to_dict())


if __name__ == "__main__":
    main(*sys.argv[1:])
