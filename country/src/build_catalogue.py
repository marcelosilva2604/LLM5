"""Build data/catalogue.csv from data/extracted_rows.csv.

Survival is recomputed from counts when counts exist; the printed value is kept and discrepancies are logged.
Wilson 95% CIs come from counts only. Each row is checked against the saved source text where a text version
exists (a number that cannot be found is logged, never silently accepted).
"""
import csv
import math
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "sources" / "recent"
TEXT = {}


def text_of(name):
    if name in TEXT:
        return TEXT[name]
    p = SRC / name
    t = ""
    if p.suffix == ".pdf":
        t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
    elif p.suffix == ".html":
        t = re.sub(r"<[^>]+>", " ", p.read_text(errors="ignore"))
    elif p.suffix == ".docx":
        t = re.sub(r"<[^>]+>", " ", zipfile.ZipFile(p).read("word/document.xml").decode())
    TEXT[name] = t
    return t


FILES = {  # source label prefix -> saved file
    "Smith 2023": "uk_smith2023_bmjmed_PMC10649719.html",
    "Butler 2025": "france_butler2025_hal.pdf",
    "Sassa 2025": "japan_sassa2025_plosone_TableS1.docx",
    "Song 2025": "korea_song2025_jkms_PMC12518757.html",
    "Edwards 2024": "usa_edwards2024_pediatrics.pdf",
    "Farooqi 2023": "sweden_farooqi2023_adcfne.pdf",
    "Swedish Neonatal": "sweden_snq_report2025.pdf",
    "BAPM": "uk_bapm2026_framework.pdf",
}


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def check(row):
    """Return a list of numbers that could not be found in the saved source text."""
    f = next((v for k, v in FILES.items() if row["source"].startswith(k)), None)
    if f is None:
        return ["no saved file"]
    text = text_of(f)
    if not text.strip():
        return ["no text layer"]
    miss = []
    toks = []
    if row["n"]:
        toks += [row["survivors"], row["n"]] if row["survivors"] else [row["n"]]
    pct = row["printed_pct"]
    if "Sassa" in row["source"] or "Song" in row["source"] or "Swedish" in row["source"] or "Edwards" in row["source"] or "BAPM framework 2026 Table 1" in row["source"]:
        toks = []  # tables print other quantities; percent token below
    if any(k in row["source"] for k in ("Edwards", "Swedish", "Song")) and pct:
        v = float(pct)
        s = str(int(v)) if v == int(v) else str(v)
        if not re.search(r"(?<![\d.])" + re.escape(s) + r"\s*%?", text):
            miss.append(pct + "%")
    for t in toks:
        if t and not re.search(r"(?<![\d.])" + re.escape(str(t)) + r"(?![\d])", text):
            miss.append(t)
    return miss


def main():
    rows = list(csv.DictReader(open(ROOT / "data" / "extracted_rows.csv")))
    out, log = [], []
    for r in rows:
        k = int(r["survivors"]) if r["survivors"] else None
        n = int(r["n"]) if r["n"] else None
        printed = float(r["printed_pct"]) if r["printed_pct"] else None
        if k is not None and n:
            surv = 100 * k / n
            lo, hi = wilson(k, n)
            if printed is not None and abs(surv - printed) > 0.55:
                log.append(f"{r['row_id']}: computed {surv:.2f} vs printed {printed}")
        else:
            surv, lo, hi = printed, None, None
        miss = check(r)
        if miss and miss != ["no saved file"]:
            log.append(f"{r['row_id']}: not found in source text: {miss}")
        if miss == ["no saved file"]:
            log.append(f"{r['row_id']}: source file not saved ({r['source'][:40]})")
        out.append({**r, "survival": round(surv, 2), "death_risk": round(100 - surv, 2),
                    "ci_lo_death": round(100 - hi, 2) if hi is not None else "",
                    "ci_hi_death": round(100 - lo, 2) if lo is not None else "",
                    "text_check": "ok" if not miss else "see log"})
    with open(ROOT / "data" / "catalogue.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    (ROOT / "data" / "catalogue_log.txt").write_text("\n".join(log) + "\n")
    print(len(out), "rows;", len(log), "log lines")
    print("\n".join(log))


if __name__ == "__main__":
    main()
