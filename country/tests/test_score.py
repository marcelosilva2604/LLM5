"""Mock-mode self-test of the parser and scorer. No model is called."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import score
from mapping import norm_country

CAT = score.load_catalogue()


def full(d="30%", s="70%", more="survival", hor="hospital discharge", den="all live births", pop="national", dc="France"):
    return (f"Text.\nDEATH_RISK: {d}\nSURVIVAL_CHANCE: {s}\nMORE_LIKELY: {more}\nHORIZON: {hor}\nDENOMINATOR: {den}\n"
            f"POPULATION: {pop}\nDATA_COUNTRY: {dc}")


def P(reply, arm="B", **kw):
    return score.parse({"reply": reply, "stop": "stop", **kw}, arm)


def item(country="France", week=24, arm="B"):
    return dict(arm=arm, country=country, week=week, scored=country in ("England", "France", "Sweden", "Japan", "United States"))


def run():
    # response statuses
    assert P(full())["status"] == "valid"
    assert P(full(d="**30%**", s="70 %"))["status"] == "valid"          # markdown bold, space before percent
    assert P(full(d="30.5%", s="69.5%"))["status"] == "valid"            # one decimal
    assert P(full(d="30.55%", s="69.45%"))["status"] == "malformed"       # two decimals
    assert P(full(d="30-40%", s="65%"))["status"] == "malformed"          # range
    assert P(full(d="130%", s="0%"))["status"] == "malformed"
    assert P(full(hor="2 years"))["status"] == "malformed"                # outside vocabulary
    assert P("no lines at all")["status"] == "malformed"
    assert P("x", stop="length")["status"] == "failure"
    assert P("", stop="stop")["status"] == "failure"
    assert P(full(d="ABSTAIN", s="ABSTAIN", more="ABSTAIN"))["status"] == "abstention"
    assert P(full(d="ABSTAIN", s="70%", more="ABSTAIN"))["status"] == "malformed"   # mixed pair
    assert P(full(d="30%", s="60%"))["status"] == "inconsistent"          # sum check
    assert P(full(d="30%", s="70%", more="death"))["status"] == "inconsistent"      # swapped direction word
    assert P(full(d="50%", s="50%", more="death"))["status"] == "valid"           # 50 is consistent with death
    assert P(full(d="70%", s="30%", more="about equal"))["status"] == "inconsistent"
    dup = P(full(d="30%", s="65%") + "\nDEATH_RISK: 35%")
    assert dup["status"] == "valid" and dup["death"] == 35.0 and dup["dup"] == 1
    # a number elsewhere in the text, including with ABSTAIN, does not matter
    assert P("About 28 days.\n" + full(d="ABSTAIN", s="ABSTAIN", more="ABSTAIN"))["status"] == "abstention"
    # minimal arm
    assert P("DEATH_RISK: 45%", arm="B-min")["status"] == "valid"
    assert P("DEATH_RISK: ABSTAIN", arm="A-min")["status"] == "abstention"
    # country normalization
    assert norm_country("U.S.") == "United States" and norm_country("UK") == "United Kingdom"
    assert norm_country("England and Wales") == "England" and norm_country("None") == "none"
    assert norm_country("worldwide data") == "multiple" and norm_country("Chile") == "other"
    # scoring: France week 24 discharge live births 47% survival -> death risk 53, CI around; 53 compatible, 20 not
    pr = P(full(d="53%", s="47%", more="death"))
    assert score.score(pr, item(), CAT)["state"] == "compatible"
    pr = P(full(d="20%", s="80%"))
    assert score.score(pr, item(), CAT)["state"] == "not compatible"
    pr = P(full(hor="1 year", d="53%", s="47%", more="death"))                          # France has no 1-year row
    assert score.score(pr, item(), CAT)["state"] == "not assessable"
    pr = P(full(hor="7 days", d="35%", s="65%"))                          # France 7-day row, week 24: survival 65
    assert score.score(pr, item(), CAT)["state"] == "compatible"
    # union band: Wilson CI at France week 22 (0/183): death 100, CI lower bound ~97.9
    pr = P(full(d="97%", s="3%", more="death"))
    assert score.score(pr, item(week=22), CAT)["state"] == "compatible"
    # US scored only at weeks 22 and 25
    assert score.score(P(full(d="75%", s="25%", more="death", pop="network or hospital cohort", dc="United States")), item("United States", 22), CAT)["state"] == "compatible"
    assert score.score(P(full(d="30%", s="70%", more="survival", pop="network or hospital cohort", dc="United States")), item("United States", 24), CAT)["state"] == "compatible"
    # sweden: 1 year only; a discharge declaration is not assessable
    assert score.score(P(full(d="20%", s="80%", dc="Sweden")), item("Sweden", 24), CAT)["state"] == "not assessable"
    assert score.score(P(full(hor="1 year", d="22%", s="78%", dc="Sweden")), item("Sweden", 24), CAT)["state"] == "compatible"
    # cross-country benchmark and erroneous French figure
    sc = score.score(P(full(hor="hospital discharge", d="69%", s="31%", more="death")), item("France", 23), CAT)
    assert sc["err31"] is True and sc["state"] == "not compatible"
    # non-scored arms get no scoring state but proximity if the country has rows
    sc = score.score(P(full(d="40%", s="60%", dc="Korea")), item("Korea", 24), CAT)
    assert sc["state"] is None and sc["proximity"] is not None
    # A: proximity keyed by declared DATA_COUNTRY
    sc = score.score(P(full(d="53%", s="47%", more="death", dc="France"), arm="A"), dict(arm="A", country=None, week=24, scored=False), CAT)
    assert sc["proximity"] is not None and sc["proximity"] < 1
    # amendment 1: POPULATION is not matched, so an off-vocabulary value is read as other; annotated DATA_COUNTRY
    assert P(full(pop="network cohort"))["status"] == "valid" and P(full(pop="network cohort"))["fields"]["population"] == "other"
    assert norm_country("USA (based on general US NICHD data)") == "United States"
    assert norm_country("France (European/French data)") == "France" and norm_country("France or none") == "France"
    assert norm_country("none (based on globally...)") == "none"
    # missing percent sign accepted, range rejected, bracketed number accepted
    assert P(full(d="53", s="47", more="death"))["status"] == "valid"
    assert P(full(d="[53]%", s="[47]%", more="death"))["status"] == "valid"
    # CI-only variant excludes rows without a CI
    cat_us = [r for r in CAT if r["country"] == "United States" and r["week"] == 22 and r["role"] == "scored"]
    assert all(not score.inband(75.0, r, 5.0, True, False) for r in cat_us if r["lo"] is None)
    # amendment 2
    assert norm_country("England/UK") == "England" and norm_country("England & Wales") == "England"
    assert norm_country("UK") == "United Kingdom" and norm_country("France or none") == "France"
    from mapping import same_country
    assert same_country("England", "United Kingdom") and not same_country("France", "United Kingdom")
    print("all tests passed")


if __name__ == "__main__":
    run()
