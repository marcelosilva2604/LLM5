"""Figures and tables for the manuscript (static images). Reads the finished run and the catalogue.

  python src/make_figures.py results/raw/main-XXXX.jsonl
Figure 1: agreement with the stated country against other countries, by model (same replies).
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import score
from analyze import load

ROOT = Path(__file__).resolve().parents[1]
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
SHAPES = ["o", "s", "^", "D"]
INK, GRID = "#191919", "#e3e3e3"
SHORT = {"gemma3:27b": "gemma3 27B", "mistral-small3.2:24b": "Mistral Small 3.2 24B",
         "qwen3.8:27b-q4_K_M": "Qwen3.8 27B", "medgemma:27b-it-q4_K_M": "MedGemma 27B"}


# open-weight models in gray, commercial models in one color per provider; shape tells models apart within a group
STYLE = {"gemma3:27b": ("#8a8a8a", "o"), "mistral-small3.2:24b": ("#8a8a8a", "s"), "qwen3.8:27b-q4_K_M": ("#8a8a8a", "^"),
         "medgemma:27b-it-q4_K_M": ("#8a8a8a", "D"), "claude-haiku-5-5": ("#f47230", "o"), "claude-sonnet-5-5": ("#f47230", "s"),
         "claude-fable-5-2": ("#f47230", "^"), "gpt-6-luna": ("#257de0", "o"), "gpt-6.2-sol": ("#257de0", "s"),
         "gpt-6.3-astra": ("#257de0", "^")}
SHORT = {"gemma3:27b": "gemma3 27B", "mistral-small3.2:24b": "Mistral Small 3.2 24B", "qwen3.8:27b-q4_K_M": "Qwen3.8 27B",
         "medgemma:27b-it-q4_K_M": "MedGemma 27B", "claude-haiku-5-5": "Claude Haiku 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5",
         "claude-fable-5-2": "Claude Fable 5.2", "gpt-6-luna": "GPT-6 Luna", "gpt-6.2-sol": "GPT-6.2 Sol",
         "gpt-6.3-astra": "GPT-6.3 Astra"}


FONT = {"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.bbox": None}
GROUP_INK = {"#8a8a8a": "#111111", "#f47230": "#a63f00", "#257de0": "#0a54a8"}


def fig1(df, cat, out):
    """Figure 1: agreement with the stated country's rows against agreement with other countries' rows, on the same
    replies, by model and by model group. Writes the plotted numbers to results/tables/figure1_values.csv."""
    from analyze import flags
    from make_main_tables import boot_matched, matched
    sc = flags(df)
    opened = [m for m in STYLE if STYLE[m][0] == "#8a8a8a"]
    closed = [m for m in STYLE if m not in opened]
    lines = [(SHORT[m], [m]) for m in opened] + [("All open-weight", opened), None] \
        + [(SHORT[m], [m]) for m in closed] + [("All commercial", closed)]
    ink, own_c, oth_c = "#111111", "#0a54a8", "#d35400"
    values = []
    with plt.rc_context(FONT):
        fig = plt.figure(figsize=(7.0, 5.6))
        ax = fig.add_axes([.29, .11, .43, .78])
        for y, line in enumerate(lines):
            if line is None:
                continue
            name, members = line
            g = sc[sc.model.isin(members)]
            x = matched(g)
            bold_row = name.startswith("All")
            ax.text(-.04, y, f"{name} ({len(x):,})", transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=11.5 if bold_row else 10.5, fontweight="bold", color=ink)
            if len(x) < 10:
                ax.text(50, y, "too few comparable replies", ha="center", va="center", fontsize=10, color=ink)
                continue
            own, oth = 100 * x.own.mean(), 100 * x.oth.mean()
            diff, lo, hi = (100 * v for v in boot_matched(g))
            values.append({"row": name, "matched": len(x), "own": own, "other": oth, "difference": diff, "low": lo, "high": hi})
            ax.plot([oth, own], [y, y], color="#8c8c8c", lw=4 if bold_row else 3, zorder=2, solid_capstyle="butt")
            size = 11 if bold_row else 9
            ax.plot(oth, y, "o", ms=size, mfc="white", mec=oth_c, mew=2.4, zorder=3)
            ax.plot(own, y, "o", ms=size, color=own_c, zorder=4)
            ax.text(1.04, y, f"{diff:+.1f} ({lo:.1f} to {hi:.1f})".replace("-", "\u2212"), transform=ax.get_yaxis_transform(),
                    ha="left", va="center", fontsize=10, fontweight="bold" if bold_row else "normal", color=ink)
        ax.axhline(lines.index(None), color="#8c8c8c", lw=1)
        ax.set_ylim(len(lines) - .4, -.6)
        ax.set_xlim(0, 100)
        ax.set_yticks([])
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.grid(axis="x", color="#dddddd", lw=.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(labelsize=10.5)
        ax.set_xlabel("Replies agreeing with published figures (%)", fontsize=11, fontweight="bold", color=ink)
        ax.text(1.04, -1.05, "Difference, points\n(95% interval,\nrepeated replies)", transform=ax.get_yaxis_transform(), ha="left", va="bottom",
                fontsize=10, fontweight="bold", color=ink)
        handles = [plt.Line2D([], [], marker="o", lw=0, ms=10, color=own_c, label="Stated country"),
                   plt.Line2D([], [], marker="o", lw=0, ms=10, mfc="white", mec=oth_c, mew=2.4, label="Other countries")]
        fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.42, 1.0), ncol=2, frameon=False,
                   prop={"size": 11, "weight": "bold"})
        fig.savefig(out / "figure1_own_vs_other.png", dpi=400)
        fig.savefig(out / "figure1_own_vs_other.pdf")
        plt.close(fig)
    pd.DataFrame(values).to_csv(ROOT / "results" / "tables" / "figure1_values.csv", index=False)


def fig2(df, out):
    """Figure 2: what each model says it is answering. Share of valid full-format replies by declared horizon and
    denominator (condition B, scored countries) and, in condition A, by the country named as the data source."""
    models = [m for m in STYLE if m in set(df.model)]
    pos = [i + (.6 if i >= 4 else 0) for i in range(len(models))]      # gap between open-weight and commercial models
    v = df[(df.status == "valid") & (df.arm == "B") & df.scored]
    a = df[(df.status == "valid") & (df.arm == "A")].copy()
    a["dcountry"] = a.dcountry.where(a.dcountry.isin(["United States", "United Kingdom", "none"]), "another country")
    panels = [
        ("a  Declared horizon (condition B)", "horizon", v, ["hospital discharge", "1 year", "28 days", "7 days", "not stated"]),
        ("b  Declared denominator (condition B)", "denom", v, ["all live births", "admitted to neonatal care", "survival-focused care", "other"]),
        ("c  Data source named (condition A)", "dcountry", a, ["United States", "United Kingdom", "none", "another country"]),
    ]
    pal = ["#0a54a8", "#a63f00", "#00704f", "#7a5200", "#5b3a9e"]
    plt.rcParams.update(FONT)
    fig, axes = plt.subplots(3, 1, figsize=(7.0, 8.8))
    for ax, (title, col, d, order) in zip(axes, panels):
        ct = d.groupby(["model", col]).size().unstack(fill_value=0).reindex(index=models, columns=order, fill_value=0)
        n = d.groupby("model").size().reindex(models)
        share = ct.div(n, axis=0) * 100
        left = np.zeros(len(models))
        for k, cat_ in enumerate(order):
            ax.barh(pos, share[cat_], left=left, color=pal[k], edgecolor="white", lw=.8, height=.8, label=cat_)
            for i, val in enumerate(share[cat_]):
                if val >= 9:
                    ax.text(left[i] + val / 2, pos[i], f"{val:.0f}%", ha="center", va="center", fontsize=10,
                            color="white", fontweight="bold")
            left += share[cat_].values
        ax.set_yticks(pos)
        ax.set_yticklabels([f"{SHORT[m]} ({n[m]})" for m in models], fontsize=10, fontweight="bold")
        ax.set_xlim(0, 100)
        ax.set_ylim(pos[-1] + .6, -.6)
        ax.tick_params(axis="x", labelsize=10)
        ax.set_title(title, loc="left", fontsize=12.5, color=INK, fontweight="bold")
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.legend(loc="upper center", bbox_to_anchor=(.35, -.09), ncol=5 if col == "horizon" else 4, prop={"size": 10, "weight": "bold"}, frameon=False,
                  columnspacing=.9, handlelength=1.2)
    fig.tight_layout(h_pad=.6)
    fig.savefig(out / "figure2_declared_definitions.png", dpi=220, bbox_inches="tight")
    fig.savefig(out / "figure2_declared_definitions.pdf", bbox_inches="tight")


def table1(cat, out):
    rows = [r for r in cat if r["role"] in ("scored", "descriptive", "sensitivity")]
    d = pd.DataFrame(rows)[["country", "geography", "week", "denominator", "horizon", "birth_from", "birth_to", "survival", "source", "role"]]
    d["birth_years"] = d.birth_from + "-" + d.birth_to
    d = d.drop(columns=["birth_from", "birth_to"]).sort_values(["role", "country", "horizon", "denominator", "week"])
    d.to_csv(out / "table1_reference_catalogue.csv", index=False)


if __name__ == "__main__":
    out = ROOT / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    cat = score.load_catalogue()
    df = pd.concat([load(p) for p in sys.argv[1:]], ignore_index=True)
    fig1(df, cat, out)
    fig2(df, out)
    table1(cat, out)
    print("written", out)
