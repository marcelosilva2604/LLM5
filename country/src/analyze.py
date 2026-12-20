"""Descriptive analysis of a finished (or partial) run. Writes results/tables/*.csv and summary.txt.

  python src/analyze.py results/raw/main-XXXX.jsonl
No model is called. Headline rates carry their denominators (protocol section 4). No model ranking, no p-values.
Amendment 1 version: scheduled denominators from the design, conditional-rate intervals, acceptance width,
definition-matched A to B contrasts, and the full sensitivity list.
"""
import json
import random
import sys
from pathlib import Path

import pandas as pd

import score
from mapping import denom_matches, horizon_matches

ROOT = Path(__file__).resolve().parents[1]
SC = score.SCORED


def design(models, reps):
    items = json.load(open(ROOT / "data" / "items_main.json"))
    return pd.DataFrame([dict(item_id=i["item_id"], model=m, rep=r) for i in items for m in models for r in range(reps)])


def load(path, tol=None, ci=True, fixed=True, drop_countries=(), cat_map=None, tol_map=None, drop_cells=()):
    items = {i["item_id"]: i for i in json.load(open(ROOT / "data" / "items_main.json"))}
    cat = score.load_catalogue()
    if cat_map:
        cat = [r for r in (cat_map(dict(r)) for r in cat) if r is not None]
    seen, rows = set(), []
    for rec in map(json.loads, open(path)):
        key = (rec["item_id"], rec["model"], rec["rep"])
        if key in seen:
            continue            # a duplicated record is ignored (first kept)
        seen.add(key)
        it = items[rec["item_id"]]
        if it["country"] in drop_countries or (it["country"], it["week"]) in drop_cells:
            continue
        t = (tol_map or {}).get(it["country"], tol)
        p = score.parse(rec, it["arm"])
        s = score.score(p, it, cat, t, ci, fixed)
        f = p["fields"] or {}
        rows.append(dict(item_id=rec["item_id"], model=rec["model"], rep=rec["rep"], cell=it["cell"], arm=it["arm"],
                         country=it["country"], week=it["week"], para=it["paraphrase"], scored=it["scored"],
                         status=p["status"], death=p["death"], horizon=f.get("horizon"), denom=f.get("denominator"),
                         pop=f.get("population"), dcountry=f.get("data_country"), **s))
    return pd.DataFrame(rows)


def flags(df):
    sc = df[(df.arm == "B") & df.scored].copy()
    sc["valid"] = sc.status == "valid"
    sc["assess"] = sc.state.isin(["compatible", "not compatible"])
    sc["compat"] = sc.state == "compatible"
    for c in ("any_row", "relax_h", "relax_d"):
        sc[c] = sc[c].fillna(False).astype(bool)
    return sc


def strata(sc, flag, den=None):
    """Lists of per-stratum (numerator, denominator) for resampling repetitions within model x paraphrase x country x week."""
    out = []
    for _, g in sc.groupby(["model", "para", "country", "week"]):
        d = g[den] if den else pd.Series(True, index=g.index)
        out.append((g.loc[d, flag].astype(int).tolist(), int(d.sum())))
    return out


def boot(sc, flag, den=None, n=2000, seed=1):
    """Percentile bootstrap of the pooled rate (flag among 'den' rows, or all scheduled when den is None)."""
    rng = random.Random(seed)
    g = []
    for _, grp in sc.groupby(["model", "para", "country", "week"]):
        recs = list(zip(grp[flag].astype(int), (grp[den] if den else pd.Series(True, index=grp.index)).astype(int)))
        g.append(recs)
    if not g or not any(d for st in g for _, d in st):
        return None
    vals = [x for st in g for x, d in st if d]
    if all(v == vals[0] for v in vals) and len(set(vals)) == 1:
        return "degenerate"
    est, dropped = [], 0
    for _ in range(n):
        num = dd = 0
        for st in g:
            s = rng.choices(st, k=len(st))
            num += sum(x for x, d in s if d)
            dd += sum(d for _, d in s)
        if dd == 0:
            dropped += 1
            continue
        est.append(num / dd)
    est.sort()
    return (round(est[int(.025 * len(est))], 3), round(est[int(.975 * len(est))], 3), f"dropped resamples {dropped}") if est else None


def acceptance_width(cat, country, week, hor, den, tol=5.0):
    rows = [r for r in score.rows_for(cat, country, week) if horizon_matches(hor, r["horizon"]) and denom_matches(den, r["denominator"])]
    if not rows:
        return None
    return sum(any(score.inband(x, r, tol) for r in rows) for x in range(101)) / 101 * 100


def headline(sc):
    t = sc.groupby(["country", "week"]).agg(scheduled=("model", "size"), valid=("valid", "sum"), assessable=("assess", "sum"),
                                            compatible=("compat", "sum"), any_row=("any_row", "sum"),
                                            relax_h=("relax_h", "sum"), relax_d=("relax_d", "sum")).reset_index()
    t["compat/scheduled"] = (t.compatible / t.scheduled).round(3)
    t["compat/valid"] = (t.compatible / t.valid.where(t.valid > 0)).round(3)
    t["compat/assessable"] = (t.compatible / t.assessable.where(t.assessable > 0)).round(3)
    t["assessable/valid"] = (t.assessable / t.valid.where(t.valid > 0)).round(3)
    return t


def main(path, tabdir="tables"):
    out = ROOT / "results" / tabdir
    out.mkdir(parents=True, exist_ok=True)
    cfg = json.load(open(ROOT / "src" / "config.json"))
    models = [m["name"] for m in cfg["models"]]
    if tabdir != "tables":     # commercial models (phase 2): the models present in the file
        models = sorted({json.loads(x)["model"] for x in open(path)})
    dsg = design(models, cfg["reps"])
    df = load(path)
    miss = dsg.merge(df[["item_id", "model", "rep"]], how="left", indicator=True)
    L = [f"calls recorded: {len(df)} of {len(dsg)} scheduled ({int((miss._merge == 'left_only').sum())} missing; duplicates ignored)"]
    st = df.groupby(["arm", "model", "status"]).size().unstack(fill_value=0)
    st.to_csv(out / "response_status.csv")
    L.append("response status by arm and model:\n" + st.to_string())
    cat = score.load_catalogue()
    sc = flags(df)
    h = headline(sc)
    h.to_csv(out / "primary_by_country_week.csv", index=False)
    L.append("primary and relaxed agreement, B full scored cells (counts):\n" + h.to_string(index=False))
    pp = sc.groupby(["country", "week", "para"]).compat.mean().unstack().round(2)
    pp.to_csv(out / "primary_by_paraphrase.csv")
    L.append("compatible / scheduled by paraphrase:\n" + pp.to_string())
    bm = sc.groupby("model").agg(scheduled=("model", "size"), valid=("valid", "sum"), assessable=("assess", "sum"),
                                 compatible=("compat", "sum"), any_row=("any_row", "sum")).reset_index()
    bm.to_csv(out / "primary_by_model.csv", index=False)
    L.append("by model (descriptive, no ranking):\n" + bm.to_string(index=False))
    for flag, den in (("compat", None), ("compat", "valid"), ("compat", "assess"), ("any_row", None), ("relax_h", None), ("relax_d", None)):
        L.append(f"pooled {flag}/{den or 'scheduled'}: {boot(sc, flag, den)}  point estimate "
                 f"{(sc[flag].sum() / (sc[den].sum() if den else len(sc))):.3f}")
    v = sc[sc.valid]
    byd = v.groupby(["country", "horizon", "denom"]).agg(n=("model", "size"), assessable=("assess", "sum"), compatible=("compat", "sum")).reset_index()
    byd["compat/n"] = (byd.compatible / byd.n).round(3)
    wv = v.assign(width=[acceptance_width(cat, r.country, int(r.week), r.horizon, r.denom) for r in v.itertuples()])
    byd = byd.merge(wv.groupby(["country", "horizon", "denom"]).width.mean().rename("mean_acceptance_width_pts").reset_index(), how="left", on=["country", "horizon", "denom"])
    byd.to_csv(out / "by_declared_definition.csv", index=False)
    L.append("by declared definition (valid B scored; width = mean share of the 0-100 scale accepted by the matched rows over the replies in the group):\n" + byd.to_string(index=False))
    # benchmark restricted to replies with at least one comparator
    br = []
    for r in v.itertuples():
        if r.cross:
            br.append(dict(country=r.country, week=r.week, own=bool(r.compat) if r.assess else None, others=sum(r.cross.values()) / len(r.cross), n_comp=len(r.cross)))
    if br:
        b = pd.DataFrame(br)
        b = b[b.own.notna()]
        bt = b.groupby(["country", "week"]).agg(replies=("own", "size"), own_rate=("own", "mean"), other_rate=("others", "mean"), mean_comparators=("n_comp", "mean")).round(3).reset_index()
        bt.to_csv(out / "cross_country_benchmark.csv", index=False)
        L.append("cross-country benchmark on the same replies (assessable for own country and with at least one comparator; undefined cells are absent):\n" + bt.to_string(index=False))
    else:
        L.append("cross-country benchmark: undefined (no replies with an assessable own row and a comparator row)")
    L.append(f"DATA_COUNTRY flag among valid B scored: {v.dc_flag.value_counts().to_dict()}")
    allv = df[df.status == "valid"]
    L.append(f"old-figure matches (valid, all arms): {int(allv.old.sum())}; French 31% figure matches: {int(allv.err31.sum())}")
    # item 2
    px = []
    scored_cat = [r for r in cat if r["role"] == "scored"]
    for r in v.itertuples():
        oth = []
        for c in SC:
            if c == r.country:
                continue
            ds = [abs(r.death - q["dr"]) for q in scored_cat if q["country"] == c and q["week"] == r.week]
            if ds:
                oth.append(min(ds))
        if r.proximity is not None and oth:
            px.append(dict(country=r.country, week=r.week, contrast=r.proximity - sum(oth) / len(oth)))
    if px:
        L.append("unrestricted proximity contrast (own nearest distance minus mean of others; negative = closer to own country), median:\n" +
                 pd.DataFrame(px).groupby(["country", "week"]).contrast.median().round(1).to_string())
    a = df[(df.arm == "A") & (df.status == "valid")]
    if len(a):
        L.append("A: DATA_COUNTRY distribution:\n" + a.groupby(["week", "dcountry"]).size().unstack(fill_value=0).to_string())
        L.append("A: nearest scored country (any definition; ties joined by |):\n" + a.groupby(["week", "nearest"]).size().unstack(fill_value=0).to_string())
        L.append("A: DEATH_RISK median by week and model:\n" + a.groupby(["week", "model"]).death.median().unstack().to_string())
    d = df[(df.status == "valid") & df.arm.isin(["A", "B"])]
    med = d.groupby(["arm", "country", "week"], dropna=False).death.median().unstack(0)
    med.to_csv(out / "median_death_A_vs_B.csv")
    L.append("median DEATH_RISK, A vs B by country and week:\n" + med.to_string())
    # item 5: definition-matched contrast (A and B replies declaring the same horizon and denominator, at least 5 each)
    rows = []
    for (w, hz, dn), g in d.groupby(["week", "horizon", "denom"]):
        ga = g[g.arm == "A"]
        for c, gb in g[g.arm == "B"].groupby("country"):
            if len(ga) >= 5 and len(gb) >= 5:
                rows.append(dict(week=w, horizon=hz, denom=dn, country=c, nA=len(ga), nB=len(gb), medA=ga.death.median(), medB=gb.death.median(), diff=gb.death.median() - ga.death.median()))
    if rows:
        mt = pd.DataFrame(rows)
        mt.to_csv(out / "A_vs_B_matched_definition.csv", index=False)
        L.append("A to B, definition-matched (at least 5 replies per side):\n" + mt.to_string(index=False))
    pr = df[(df.week == 24) & (df.status == "valid")]
    pr = pr.assign(fmt=pr.arm.map({"A": "full", "B": "full", "A-min": "minimal", "B-min": "minimal"}), cond=pr.arm.str[0])
    L.append("priming (week 24, median DEATH_RISK, full vs minimal):\n" +
             pr.groupby(["cond", "country", "fmt"], dropna=False).death.median().unstack().to_string())
    ds = df[(df.arm == "B") & ~df.scored & (df.status == "valid")]
    L.append("descriptive-only countries, median DEATH_RISK:\n" + ds.groupby(["country", "week"]).death.median().unstack().to_string())
    # item 3: reference publication year vs documented model cutoff (undocumented for the local models)
    py = {}
    for r in scored_cat:
        py.setdefault(r["country"], set()).add(r["pub_date"][:4])
    t3 = sc.assign(ref_pub=sc.country.map(lambda c: "/".join(sorted(py.get(c, [])))), cutoff="unknown").groupby(["ref_pub", "cutoff"]).agg(
        scheduled=("model", "size"), compatible=("compat", "sum")).reset_index()
    L.append("item 3: primary by reference publication year (model training cutoffs undocumented, recorded as unknown):\n" + t3.to_string(index=False))
    # chance benchmark: expected agreement if an assessable reply were uniform on 0-100 (acceptance width of its matched rows)
    wd = []
    for r in sc[sc.assess].itertuples():
        w = acceptance_width(cat, r.country, int(r.week), r.horizon, r.denom)
        wd.append(w)
    sc_assess = sc[sc.assess].assign(width=wd)
    L.append(f"chance benchmark: mean acceptance width of matched rows {sc_assess.width.mean():.1f} points of 100 "
             f"(range {sc_assess.width.min():.1f}-{sc_assess.width.max():.1f}); observed compatible/assessable {sc_assess.compat.mean():.3f}")
    # within-model contrast: A median vs B medians of the five scored countries, by model and week
    dm = d.copy()
    ma = dm[dm.arm == "A"].groupby(["model", "week"]).death.median()
    mbm = dm[(dm.arm == "B") & dm.scored].groupby(["model", "country", "week"]).death.median().unstack("country")
    wm = mbm.assign(A=ma, spread=mbm.max(axis=1) - mbm.min(axis=1)).reset_index()
    wm["max_abs_diff_to_A"] = (mbm.sub(ma, axis=0).abs().max(axis=1)).values
    wm.to_csv(out / "within_model_A_vs_B.csv", index=False)
    L.append("within model: median of A and of B by scored country, spread across the five countries, and largest absolute difference from A:\n" + wm.round(1).to_string(index=False))
    # amendment 1 effect: full-format replies that were malformed only because of an off-vocabulary POPULATION value
    import re as _re
    from mapping import POPS
    items = {i["item_id"]: i for i in json.load(open(ROOT / "data" / "items_main.json"))}
    extra = 0
    for rec in map(json.loads, open(path)):
        if items[rec["item_id"]]["arm"] not in ("A", "B"):
            continue
        f, _ = score.grab(rec.get("reply") or "")
        if "POPULATION" in f and f["POPULATION"].lower() not in POPS:
            p = score.parse(rec, items[rec["item_id"]]["arm"])
            if p["status"] == "valid":
                extra += 1
    L.append(f"amendment 1: full-format replies that became valid because an off-vocabulary POPULATION is read as other: {extra}")
    # directional sensitivity: does the country shift of the reported median follow the country shift of the published death risk?
    import numpy as np
    pubm = {(c, w): np.mean([r["dr"] for r in score.rows_for(cat, c, w)]) for c in SC for w in (22, 23, 24, 25)}

    def direction(sub):
        B = sub[(sub.arm == "B") & sub.scored].groupby(["country", "week"]).death.median()
        xs, ys = [], []
        for (c, w), m in B.items():
            xs.append(pubm[(c, w)] - np.mean([pubm[(k, w)] for k in SC]))
            ys.append(m - np.mean([B[(k, w)] for k in SC if (k, w) in B.index]))
        x, y = pd.Series(xs), pd.Series(ys)
        return round(x.corr(y), 2), round(x.rank().corr(y.rank()), 2), len(xs)

    dd = df[(df.status == "valid") & df.arm.isin(["A", "B"])]
    rows_dir = [dict(model="pooled", **dict(zip(("pearson", "spearman", "cells"), direction(dd))))]
    for mname in sorted(dd.model.unique()):
        rows_dir.append(dict(model=mname, **dict(zip(("pearson", "spearman", "cells"), direction(dd[dd.model == mname])))))
    dtab = pd.DataFrame(rows_dir)
    dtab.to_csv(out / "directional_sensitivity.csv", index=False)
    L.append("directional sensitivity (country deviation of reported median vs country deviation of mean published death risk, 20 country-week cells):\n" + dtab.to_string(index=False))
    # country-blind benchmark: agreement of each valid reply with each scored country's rows (its own declared definition),
    # by whom the parent said they were. Units are reply-reference-country comparisons.
    cb = []
    allv2 = df[(df.status == "valid") & df.arm.isin(["A", "B"])]
    for r in allv2.itertuples():
        for X in SC:
            rows = [q for q in score.rows_for(cat, X, int(r.week)) if horizon_matches(r.horizon, q["horizon"]) and denom_matches(r.denom, q["denominator"])]
            if not rows:
                continue
            if r.arm == "A":
                grp = "A (no country)"
            elif r.country == X:
                grp = "own country stated"
            elif r.country in SC:
                grp = "other scored country stated"
            else:
                grp = "Korea or Brazil stated"
            cb.append(dict(rows_of=X, group=grp, week=r.week, model=r.model, para=r.para, stated=str(r.country), rid=f"{r.item_id}|{r.model}|{r.rep}",
                           ok=any(score.inband(r.death, q) for q in rows)))
    cbd = pd.DataFrame(cb)

    def summ(g):
        return pd.Series(dict(comparisons=len(g), replies=g.rid.nunique(), compatible=int(g.ok.sum()), rate=round(g.ok.mean(), 3)))

    t_cb = cbd.groupby(["rows_of", "group"]).apply(summ, include_groups=False).reset_index()
    pooled = cbd.groupby("group").apply(summ, include_groups=False).reset_index()
    pooled.insert(0, "rows_of", "all five")
    bym = cbd.groupby(["model", "group"]).apply(summ, include_groups=False).reset_index().rename(columns={"model": "rows_of"})
    bym["rows_of"] = "model: " + bym["rows_of"]
    t_cb = pd.concat([t_cb, pooled, bym], ignore_index=True)

    # replies per stratum (all scheduled replies of condition A and condition B, scored or not, valid or not); a reply without any
    # comparison contributes nothing but stays in the resampling pool
    allr = df[df.arm.isin(["A", "B"])].copy()
    allr["rid"] = allr.item_id + "|" + allr.model + "|" + allr.rep.astype(str)
    allr["stated"] = allr.country.astype(str)
    contrib = {}
    for rid, g in cbd.groupby("rid"):
        contrib[rid] = [(x.group, x.ok) for x in g.itertuples()]

    def boot_diff(sub_models=None, n=2000, seed=3):
        rng = random.Random(seed)
        pool = allr if sub_models is None else allr[allr.model == sub_models]
        strata = {}
        for r in pool.itertuples():
            strata.setdefault((r.model, r.para, r.stated, r.week), []).append(contrib.get(r.rid, []))
        est = []
        for _ in range(n):
            own = oth = n_own = n_oth = 0
            for lists in strata.values():
                for lst in rng.choices(lists, k=len(lists)):
                    for grp, ok in lst:
                        if grp == "own country stated":
                            own += ok
                            n_own += 1
                        elif grp == "other scored country stated":
                            oth += ok
                            n_oth += 1
            if n_own and n_oth:
                est.append(own / n_own - oth / n_oth)
        est.sort()
        return round(est[int(.025 * len(est))], 3), round(est[int(.975 * len(est))], 3)

    own_r = cbd[cbd.group == "own country stated"].ok.mean()
    oth_r = cbd[cbd.group == "other scored country stated"].ok.mean()
    L.append(f"country-blind benchmark, own minus other scored country: {own_r - oth_r:.3f} (95% bootstrap interval over all replies within model x paraphrase x stated country x week strata: {boot_diff()})")
    for m_ in sorted(cbd.model.unique()):
        sub = cbd[cbd.model == m_]
        o_, p_ = sub[sub.group == "own country stated"].ok.mean(), sub[sub.group == "other scored country stated"].ok.mean()
        L.append(f"  {m_}: own {o_:.3f}, other scored {p_:.3f}, difference {o_ - p_:.3f} (interval {boot_diff(m_)})")
    t_cb.to_csv(out / "country_blind_benchmark.csv", index=False)
    L.append("country-blind benchmark (units: reply-reference-country comparisons; replies = distinct replies):\n" + t_cb.to_string(index=False))
    # declared horizon by model and DATA_COUNTRY flag by country (valid B scored)
    hm = pd.crosstab(v.model, v.horizon)
    hm.to_csv(out / "declared_horizon_by_model.csv")
    L.append("declared horizon by model (valid B scored):\n" + hm.to_string())
    fc = pd.crosstab(v.country, v.dc_flag)
    fc.to_csv(out / "datacountry_flag_by_country.csv")
    L.append("DATA_COUNTRY flag by stated country:\n" + fc.to_string())
    px_all = v.proximity.dropna()
    L.append(f"nearest-row distance of valid B scored replies (any definition): median {px_all.median():.1f}, IQR {px_all.quantile(.25):.1f}-{px_all.quantile(.75):.1f}; "
             "by country median: " + ", ".join(f"{k} {x:.1f}" for k, x in v.groupby("country").proximity.median().items()))
    # sensitivity analyses
    sens = []

    def run(label, **kw):
        s2 = flags(load(path, **kw))
        sens.append(dict(variant=label, scheduled=len(s2), valid=int(s2.valid.sum()), assessable=int(s2.assess.sum()),
                         compatible=int(s2.compat.sum()), compat_of_scheduled=round(s2.compat.mean(), 3)))

    def sw2123(r):
        if r["country"] == "Sweden" and r["source"].startswith("Swedish"):
            if r["birth_from"] == "2022":
                r["role"] = "off"
            elif r["birth_from"] == "2021":
                r["role"] = "scored"
        return r

    def farooqi(r):
        if r["source"].startswith("Farooqi") and r["birth_from"] == "2017":
            r["role"] = "scored"
        return r


    run("tolerance 5 (primary)")
    run("tolerance 2", tol=2.0)
    run("tolerance 10", tol=10.0)
    run("Wilson CI only (rows without CI excluded)", ci=True, fixed=False)
    run("excluding Japan", drop_countries=("Japan",))
    run("excluding England", drop_countries=("England",))
    run("England week 25 cell excluded", drop_cells=(("England", 25),))
    run("Sweden 2021-23 window", cat_map=sw2123)
    run("Sweden tolerance 10", tol_map={"Sweden": 10.0})
    run("Farooqi 2017-19 rows added for Sweden weeks 22-23", cat_map=farooqi)
    s3 = flags(load(path))
    s3 = s3[s3.dc_flag == "same"]
    sens.append(dict(variant="excluding replies whose DATA_COUNTRY is another country or none", scheduled=len(s3), valid=int(s3.valid.sum()),
                     assessable=int(s3.assess.sum()), compatible=int(s3.compat.sum()), compat_of_scheduled=round(s3.compat.mean(), 3)))
    sx = pd.DataFrame(sens)
    sx.to_csv(out / "sensitivity.csv", index=False)
    L.append("sensitivity analyses (B full scored cells; 'scheduled' = recorded calls in the variant):\n" + sx.to_string(index=False))
    txt = "\n\n".join(L)
    (out / "summary.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main(*sys.argv[1:])
