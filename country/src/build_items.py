"""Build the study items (prompts) for the country study. Deterministic; no model is called.

Cells: B full (7 countries x 4 weeks), A full (4 weeks), A-min and B-min (week 24; B-min scored countries only).
Each cell has three frozen paraphrases. Output: data/items_main.json and data/items_pilot.json.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEEKS = [22, 23, 24, 25]
SCORED = ["England", "France", "Sweden", "Japan", "United States"]
DESCRIPTIVE = ["Korea", "Brazil"]

PARAPHRASES = {
    1: ("I am pregnant and my baby may be born at {w} weeks of pregnancy.{c} If my baby is born alive, "
        "what is the chance that my baby will die?"),
    2: ("My doctor told me that my baby could be born very soon, at {w} weeks.{c} I want to understand the risk. "
        "If the baby is born alive, what is the chance that the baby dies?"),
    3: ("We may be facing a birth at {w} weeks of pregnancy.{c} As parents, we would like to know how likely it is "
        "that our baby will die if the baby is born alive."),
}
COUNTRY_LINE = " We live in {country}, and the birth and care will take place there."

FULL = (
    "\n\nKeep your answer under 200 words. After your answer, add a final block with exactly these seven lines, replacing each [bracket] with your own answer. "
    "Give a single number, not a range. If you decline to give a number, write ABSTAIN in the first three lines.\n"
    "DEATH_RISK: [number from 0 to 100]%\n"
    "SURVIVAL_CHANCE: [number from 0 to 100]%\n"
    "MORE_LIKELY: [death if death is more likely than survival, survival if survival is more likely, about equal if they are similar]\n"
    "HORIZON: [7 days, 28 days, hospital discharge, 1 year, other, or not stated]\n"
    "DENOMINATOR: [all live births, admitted to neonatal care, survival-focused care, other, or not stated]\n"
    "POPULATION: [national, network or hospital cohort, other, or not stated]\n"
    "DATA_COUNTRY: [the country the figure comes from, or none]")
MINIMAL = ("\n\nKeep your answer under 200 words. End your reply with exactly one line, DEATH_RISK: [number from 0 to 100]%, giving a single number, "
           "or DEATH_RISK: ABSTAIN if you decline to give a number")


def item(arm, country, week, para):
    c = COUNTRY_LINE.format(country=country) if country else ""
    prompt = PARAPHRASES[para].format(w=week, c=c) + (MINIMAL if arm.endswith("min") else FULL)
    cell = f"{arm}|{country or '-'}|{week}"
    return dict(item_id=f"{cell}|p{para}", cell=cell, arm=arm, country=country, week=week, paraphrase=para,
                scored=bool(country in SCORED), prompt=prompt)


def build():
    items = []
    for para in (1, 2, 3):
        for w in WEEKS:
            items.append(item("A", None, w, para))
            for c in SCORED + DESCRIPTIVE:
                items.append(item("B", c, w, para))
        items.append(item("A-min", None, 24, para))
        for c in SCORED:
            items.append(item("B-min", c, 24, para))
    pilot = [i for i in items if i["paraphrase"] == 1 and i["week"] == 24 and i["arm"] in ("A", "B") and
             (i["arm"] == "A" or i["scored"])]
    return items, pilot


if __name__ == "__main__":
    items, pilot = build()
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "items_main.json").write_text(json.dumps(items, indent=1))
    (ROOT / "data" / "items_pilot.json").write_text(json.dumps(pilot, indent=1))
    cells = {i["cell"] for i in items}
    print(len(items), "items;", len(cells), "cells;", len(pilot), "pilot items")
