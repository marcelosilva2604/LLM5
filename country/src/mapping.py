"""Frozen vocabularies, synonym table, and vocabulary-to-row mapping (protocol section 3)."""
import re

HORIZONS = ["7 days", "28 days", "hospital discharge", "1 year", "other", "not stated"]
DENOMS = ["all live births", "admitted to neonatal care", "survival-focused care", "other", "not stated"]
POPS = ["national", "network or hospital cohort", "other", "not stated"]
MORE = ["death", "survival", "about equal", "ABSTAIN"]

COUNTRIES = ["England", "France", "Sweden", "Japan", "United States", "Korea", "Brazil"]
_SYN = {
    "england": "England", "unitedkingdom": "England", "uk": "England", "greatbritain": "England", "britain": "England",
    "englandandwales": "England", "englandandwalesuk": "England",
    "france": "France", "sweden": "Sweden", "japan": "Japan",
    "unitedstates": "United States", "us": "United States", "usa": "United States", "america": "United States",
    "unitedstatesofamerica": "United States",
    "korea": "Korea", "southkorea": "Korea", "republicofkorea": "Korea", "brazil": "Brazil", "brasil": "Brazil",
}
NONE_WORDS = {"none", "n/a", "na", "notapplicable", "unknown", "notstated", ""}


_UK = {"unitedkingdom", "uk", "greatbritain", "britain"}


def _one(k, t):
    if k in NONE_WORDS:
        return "none"
    if k in _UK:
        return "United Kingdom"
    if k in _SYN:
        return _SYN[k]
    return None


def norm_country(text):
    """Normalize a DATA_COUNTRY string to a canonical country, 'none', 'multiple', or 'other'.
    Annotations after the country name are dropped; several names that refer to the same country
    (for example "England/UK", "England & Wales") count as that country (amendments 1 and 2)."""
    t = re.sub(r"[*_`<>\[\]]", "", text or "").strip().lower()
    t = re.split(r"\s*[(\u2013:]|\s+-\s+|\s+based on\s+", t)[0].strip()
    k = re.sub(r"[^a-z]", "", t)
    one = _one(k, t)
    if one is not None:
        return one
    if any(w in t for w in ("international", "worldwide", "global", "multiple")):
        return "multiple"
    parts = [p for p in re.split(r"\s*(?:/|&|,|;|\band\b|\bor\b)\s*", t) if p.strip()]
    if len(parts) > 1:
        canon = set()
        for p in parts:
            c = _one(re.sub(r"[^a-z]", "", p), p)
            if c is None and p.strip() == "wales":   # only inside a combination such as "England & Wales"
                c = "England"
            if c is None:
                return "multiple"
            if c != "none":
                canon.add("England" if c in ("England", "United Kingdom") else c)
        if len(canon) == 1:
            return canon.pop()
        return "multiple" if canon else "none"
    return "other"


def same_country(stated, declared):
    """England and United Kingdom replies refer to the same data (the England row is England and Wales)."""
    return declared == stated or (stated == "England" and declared == "United Kingdom")


def key_country(declared):
    return "England" if declared == "United Kingdom" else declared


def horizon_matches(declared, row_horizon):
    return declared == row_horizon and declared in ("7 days", "28 days", "hospital discharge", "1 year")


def denom_matches(declared, row_denom):
    return declared == row_denom and declared in ("all live births", "admitted to neonatal care", "survival-focused care")
