"""Manuscript tables from the finished run (markdown). Reads raw replies and the catalogue; no model is called."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import score
from analyze import flags, load

ROOT = Path(__file__).resolve().parents[1]


NAMES = {"model": "Model", "fmt": "Format", "abstention": "Abstention", "inconsistent": "Inconsistent", "malformed": "Malformed",
         "valid": "Valid", "calls": "Calls", "cond": "Condition", "country": "Country", "week": "Week", "published_death_risk": "Published death risk (%)",
         "reported_median": "Reported median (%)", "reported_iqr": "Reported IQR (%)", "assessable": "Assessable",
         "compatible": "Compatible", "compatible_of_assessable": "Compatible / assessable", "any_row": "Any-row agreement",
         "scheduled": "Scheduled", "assessable_of_valid": "Assessable / valid", "compat_of_scheduled": "Compatible / scheduled",
         "compat_of_assessable": "Compatible / assessable", "any_row_of_scheduled": "Any-row / scheduled"}


MODEL_NAMES = {"gemma3:27b": "gemma3 27B", "mistral-small3.2:24b": "Mistral Small 3.2 24B", "qwen3.8:27b-q4_K_M": "Qwen3.8 27B",
               "medgemma:27b-it-q4_K_M": "MedGemma 27B", "claude-fable-5-2": "Claude Fable 5.2",
               "claude-sonnet-5-5": "Claude Sonnet 5.5", "claude-haiku-5-5": "Claude Haiku 5.5", "gpt-6.3-astra": "GPT-6.3 Astra",
               "gpt-6.2-sol": "GPT-6.2 Sol", "gpt-6-luna": "GPT-6 Luna"}


def md(df, floatfmt=".1f"):
    """Markdown pipe table without extra dependencies. A column whose values are all whole numbers prints as integers;
    model tags are replaced by names."""
    df = df.copy()
    for c in df.columns:
        if df[c].dtype == float:
            vals = df[c].dropna()
            if len(vals) and (vals == vals.round()).all() and floatfmt == ".1f":
                df[c] = df[c].map(lambda x: "" if x != x else str(int(x)))

    def f(x):
        if isinstance(x, float):
            return "" if x != x else format(x, floatfmt)
        x = str(x)
        for k, v in MODEL_NAMES.items():
            x = x.replace(k, v)
        return x
    cols = [NAMES.get(c, str(c)) if not isinstance(c, tuple) else " ".join(map(str, c)).strip() for c in df.columns]
    body = [[f(x) for x in row] for row in df.itertuples(index=False)]
    widths = [max([len(str(c))] + [len(r[i]) for r in body]) for i, c in enumerate(cols)]
    widths = [max(4, min(w, 24)) for w in widths]   # relative widths for pandoc: number of dashes
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("-" * w for w in widths) + "|"]
    lines += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(lines)


def main(path, tabdir="tables"):
    out = ROOT / "results" / tabdir
    df = load(path)
    cat = score.load_catalogue()
    parts = []
    # Table 2: response status by model and format
    t = df.assign(fmt=np.where(df.arm.isin(["A", "B"]), "full", "minimal")).groupby(["model", "fmt", "status"]).size().unstack(fill_value=0)
    t["calls"] = t.sum(axis=1)
    t = t.reset_index()
    parts.append("### Table 2. Response status by model and format\n" + md(t, ".0f"))
    # Table 3: reference vs reported, B scored
    sc = flags(df)
    rows = []
    for c in score.SCORED:
        for w in (22, 23, 24, 25):
            ref = [r for r in score.rows_for(cat, c, w)]
            drs = [r["dr"] for r in ref]
            g = sc[(sc.country == c) & (sc.week == w) & sc.valid]
            rows.append(dict(country=c, week=w, published_death_risk=(f"{min(drs):.0f}" if round(min(drs)) == round(max(drs)) else f"{min(drs):.0f}-{max(drs):.0f}") if drs else "",
                             reported_median=g.death.median(), reported_iqr=f"{g.death.quantile(.25):.0f}-{g.death.quantile(.75):.0f}",
                             valid=len(g), assessable=int(g.assess.sum()), compatible=int(g.compat.sum()),
                             compatible_of_assessable=(g.compat.sum() / g.assess.sum()) if g.assess.sum() else np.nan,
                             any_row=int(g.any_row.sum())))
    t3 = pd.DataFrame(rows)
    t3["reported_median"] = t3.reported_median.map(lambda x: f"{x:.1f}")
    parts.append("### Table 3. Published and reported death risk, and agreement, by country and week (B full format, scored countries)\n" + md(t3, ".2f"))
    # pooled by country
    pc = sc.groupby("country").agg(scheduled=("model", "size"), valid=("valid", "sum"), assessable=("assess", "sum"),
                                   compatible=("compat", "sum"), any_row=("any_row", "sum")).reset_index()
    pc["assessable_of_valid"] = pc.assessable / pc.valid
    pc["compat_of_scheduled"] = pc.compatible / pc.scheduled
    pc["compat_of_assessable"] = pc.compatible / pc.assessable
    pc["any_row_of_scheduled"] = pc.any_row / pc.scheduled
    parts.append("### Table 4. Pooled agreement by country\n" + md(pc, ".3f"))
    pm = sc.groupby("model").agg(scheduled=("model", "size"), valid=("valid", "sum"), assessable=("assess", "sum"),
                                 compatible=("compat", "sum"), any_row=("any_row", "sum")).reset_index()
    pm["compat_of_assessable"] = pm.compatible / pm.assessable
    parts.append("### Table 5. Pooled agreement by model (descriptive)\n" + md(pm, ".3f"))
    # A vs B medians
    d = df[(df.status == "valid") & df.arm.isin(["A", "B"])]
    ma = d[d.arm == "A"].groupby("week").death.median()
    mb = d[d.arm == "B"].groupby(["country", "week"]).death.median().unstack(0)
    five = list(score.SCORED)
    mb["A (no country)"] = ma
    mb["Spread, five scored countries"] = mb[five].max(axis=1) - mb[five].min(axis=1)
    cols = ["England", "France", "Sweden", "Japan", "United States", "Korea", "Brazil", "A (no country)", "Spread, five scored countries"]
    mb = mb[cols]
    parts.append("### Table 6. Median reported death risk, condition A and condition B by country\n" + md(mb.reset_index(), ".1f"))
    # position of reported medians relative to the published range (20 country-week cells)
    pos = []
    for r in rows:
        drs = [q["dr"] for q in score.rows_for(cat, r["country"], r["week"])]      # unrounded reference values
        lo, hi = min(drs), max(drs)
        m = float(r["reported_median"])
        pos.append(dict(country=r["country"], week=r["week"], position="above" if m > hi else ("below" if m < lo else "within")))
    pos = pd.DataFrame(pos)
    parts.append("### Table 9. Reported median relative to the published range\n" + md(pos.groupby(["country", "position"]).size().unstack(fill_value=0).reset_index(), ".0f"))
    # DATA_COUNTRY in A
    a = d[d.arm == "A"].groupby(["week", "dcountry"]).size().unstack(fill_value=0).reset_index()
    parts.append("### Table 7. Country declared in condition A (valid replies)\n" + md(a, ".0f"))
    # priming
    pr = df[(df.week == 24) & (df.status == "valid")]
    pr = pr.assign(fmt=pr.arm.map({"A": "full", "B": "full", "A-min": "minimal", "B-min": "minimal"}), cond=pr.arm.str[0])
    pm2 = pr.groupby(["cond", "country", "fmt"], dropna=False).death.agg(["median", "size"]).unstack().reset_index()
    pm2.columns = ["cond", "country", "median full", "median minimal", "n full", "n minimal"]
    pm2["country"] = pm2.country.fillna("none stated (condition A)")
    pm2["cond"] = pm2.cond.map({"A": "A", "B": "B"})
    for c in ("median full", "median minimal"):
        pm2[c] = pm2[c].map(lambda x: "" if x != x else f"{x:.1f}")
    for c in ("n full", "n minimal"):
        pm2[c] = pm2[c].map(lambda x: "" if x != x else str(int(x)))
    pm2 = pm2.rename(columns={"cond": "Condition", "country": "Stated country", "median full": "Median, full format (%)", "median minimal": "Median, minimal format (%)", "n full": "Valid replies, full", "n minimal": "Valid replies, minimal"})
    parts.append("### Table 8. Week 24: full format and minimal format\n" + md(pm2))
    # B reply DATA_COUNTRY flag
    v = sc[sc.valid]
    parts.append("### DATA_COUNTRY flag, valid B replies in scored countries\n" + md(v.dc_flag.value_counts().to_frame().reset_index(), ".0f"))
    pp = sc.groupby("para").agg(scheduled=("model", "size"), valid=("valid", "sum"), assessable=("assess", "sum"), compatible=("compat", "sum")).reset_index().rename(columns={"para": "Paraphrase"})
    pp["Compatible / scheduled"] = pp.compatible / pp.scheduled
    parts.append("### Table 10. Agreement by paraphrase\n" + md(pp, ".4f"))
    wm = pd.read_csv(out / "within_model_A_vs_B.csv")
    parts.append("### Table 11. Within each model, median reported death risk in condition A and in condition B for the five scored countries\n" + md(wm.rename(columns={"max_abs_diff_to_A": "Largest difference from A", "spread": "Spread across five countries", "A": "A (no country)"}), ".1f"))
    sx = pd.read_csv(out / "sensitivity.csv")
    sx["variant"] = sx.variant.str.replace("Wilson CI only", "Wilson interval only").str.replace("DATA_COUNTRY", "declared country").str.replace("2021-23", "2021 to 2023").str.replace("2017-19", "2017 to 2019")
    sx = sx.rename(columns={"variant": "Variant", "scheduled": "Calls in variant", "valid": "Valid", "assessable": "Assessable", "compatible": "Compatible", "compat_of_scheduled": "Compatible / calls in variant"})
    parts.append("### Table 12. Sensitivity analyses\n" + md(sx, ".3f"))
    dr = pd.read_csv(out / "directional_sensitivity.csv").rename(columns={"model": "Model", "pearson": "Pearson", "spearman": "Spearman", "cells": "Cells"})
    parts.append("### Table 13. Do country shifts in the reported median follow country shifts in published death risk (20 country-week cells)\n" + md(dr, ".2f"))
    cb = pd.read_csv(out / "country_blind_benchmark.csv").rename(columns={"rows_of": "Rows of", "group": "Replies from", "comparisons": "Comparisons", "replies": "Distinct replies", "compatible": "Compatible", "rate": "Rate"})
    cb["Comparisons"] = cb["Comparisons"].astype(int); cb["Distinct replies"] = cb["Distinct replies"].astype(int); cb["Compatible"] = cb["Compatible"].astype(int)
    parts.append("### Table 14. Country-blind benchmark: agreement with each scored country's rows by stated country\n" + md(cb, ".3f"))
    hm = pd.read_csv(out / "declared_horizon_by_model.csv").rename(columns={"model": "Model"})
    parts.append("### Table 15. Declared horizon by model (valid replies, condition B, scored countries)\n" + md(hm, ".0f"))
    fc = pd.read_csv(out / "datacountry_flag_by_country.csv").rename(columns={"country": "Stated country", "not stated": "Declared none", "other country": "Declared another country", "same": "Declared the stated country"})
    parts.append("### Table 16. Declared country by stated country (valid replies, condition B, scored countries)\n" + md(fc, ".0f"))
    import json as _json
    dg = {}
    for rec in map(_json.loads, open(path)):
        dg[rec["model"]] = rec.get("digest") or rec.get("served_model")
    dtab = pd.DataFrame([dict(Model=k, Digest=v) for k, v in dg.items()])
    parts.append("### Table 17. Model digests (local server) or model identifiers returned by the API\n" + md(dtab))
    vv = sc[sc.valid]
    dn = pd.crosstab(vv.model, vv.denom).reset_index().rename(columns={"model": "Model"})
    dn2 = pd.crosstab(vv.country, vv.denom).reset_index().rename(columns={"country": "Stated country"})
    parts.append("### Table 18. Declared denominator by model and by stated country (valid replies, condition B, scored countries)\n" + md(dn, ".0f") + "\n\n" + md(dn2, ".0f"))
    pn = pd.crosstab(vv.model, vv["pop"]).reset_index().rename(columns={"model": "Model"})
    pn2 = pd.crosstab(vv.country, vv["pop"]).reset_index().rename(columns={"country": "Stated country"})
    parts.append("### Table 19. Declared population by model and by stated country (valid replies, condition B, scored countries)\n" + md(pn, ".0f") + "\n\n" + md(pn2, ".0f"))
    (out / "manuscript_tables.md").write_text("\n\n".join(parts))
    print("\n\n".join(parts))


if __name__ == "__main__":
    main(*sys.argv[1:])
