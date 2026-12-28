"""The official cases are well formed, and the scorer reports a wrong value as wrong.

No test depends on what the modules under il/ answer today, so a re-encode or an engine update can
land on its own. The scoreboard is a dated report. While it still names the modules and the pinned
engine in this checkout, the last test scores every case again and compares. After either changes,
that test is skipped until the scoreboard is written again; ``official_cases.py --check`` says so.
It runs the binary that ``AXIOM_RULES_ENGINE_BIN`` names, or else ``axiom-rules-engine`` on PATH,
where the shared CI workflow puts the pinned commit.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import shutil
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rulespec_il import official_cases as oc

DOCUMENT = json.loads(oc.CASES.read_text(encoding="utf-8"))
CASES = {case["id"]: case for case in DOCUMENT["cases"]}
BOARD = json.loads(oc.SCOREBOARD.read_text(encoding="utf-8"))
MISSES = [row for row in BOARD["results"] if row["status"] == "mismatch"]
BINARY = os.environ.get("AXIOM_RULES_ENGINE_BIN") or shutil.which("axiom-rules-engine")
OUT_OF_DATE = oc.out_of_date(BOARD["stamp"])
SUPPLEMENT = "supplement_family_with_three_children"
TIERS = {"policy-publication", "consolidation-knesset-linked", "reference"}


class StandIn:
    """An engine that gives one answer to everything, one per output, or a function's answer."""

    def __init__(self, answer) -> None:
        self.answer = answer

    def run(self, module, inputs, outputs, period):
        given = self.answer(inputs) if callable(self.answer) else self.answer
        answers = given if isinstance(given, dict) else dict.fromkeys(outputs, given)
        return {name: Decimal(str(answers[name])) for name in outputs}


def _figure(case_id: str, output: str) -> dict:
    return next(entry for entry in CASES[case_id]["figures"] if entry["output"] == output)


def _score(case_id: str, output: str, answer) -> dict:
    return oc.score_figure(CASES[case_id], _figure(case_id, output), StandIn(answer))


@pytest.fixture
def recorded(monkeypatch) -> None:
    """Misses recorded for the test, so that a repair can take the real entries away."""
    entries = {
        ("il-2026-monthly-60130", "income_tax_before_credits"): ("18680", "224163.6", "2446.8"),
        ("child-allowance-by-order-2025", "allowance_child_5"): ("169", "150"),
        ("child-allowance-supplement-2026", SUPPLEMENT): ("113", "98"),
        ("ni-bounds-2026", "reduced_rate_ceiling"): ("7703", "7699.59394243"),
    }
    misses = {key: ("entry", tuple(map(Decimal, numbers))) for key, numbers in entries.items()}
    monkeypatch.setattr(oc, "RECORDED_MISSES", misses)
    monkeypatch.setattr(oc, "UNEXPLAINED", frozenset())


def _check_source(source: dict) -> None:
    for key in ("publisher", "title", "url", "page"):
        assert source[key]
    assert source["tier"] in TIERS
    assert source["url"].startswith("https://")
    assert re.fullmatch(r"[0-9a-f]{64}", source["sha256"])
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", source["retrieved"])


def test_reference_file_schema() -> None:
    assert DOCUMENT["schema_version"] == 1
    assert DOCUMENT["jurisdiction"] == "il"
    assert len(CASES) == len(DOCUMENT["cases"]), "case ids repeat"
    for case in DOCUMENT["cases"]:
        required = {"id", "year", "kind", "period", "facts", "assumed", "supplied", "figures"}
        assert required | {"source"} <= set(case) <= required | {"source", "notes"}, case["id"]
        assert case["year"] in (2025, 2026)
        assert set(case["period"]) == {"period_kind", "start", "end"}
        assert case["period"]["start"].startswith(str(case["year"]))
        assert case["facts"]
        _check_source(case["source"])
        for entry in case["assumed"]:
            assert set(entry) == {"fact", "value", "why"}
        assert case["figures"], case["id"]
        outputs = [figure["output"] for figure in case["figures"]]
        assert len(outputs) == len(set(outputs)), case["id"]
        for figure in case["figures"]:
            common = {"output", "value", "unit", "basis", "stated_in"}
            if figure["stated_in"] == "words":
                assert set(figure) == common | {"source_says"}
            else:
                assert figure["stated_in"] == "digits"
                assert set(figure) == common | {"source_rounding"}
                assert figure["source_rounding"] > 0
            assert type(figure["value"]) in (int, float)
            assert figure["unit"] in DOCUMENT["units"]
            assert figure["unit"] in oc.TOLERANCE
            assert (case["kind"], figure["output"]) in oc.ROUTES, figure["output"]


def test_supplied_inputs_are_sourced_and_disclosed() -> None:
    for case in DOCUMENT["cases"]:
        used = set()
        for figure in case["figures"]:
            target = oc.find_target(case, figure)
            if isinstance(target, oc.Route):
                used |= set(target.supplied)
        assert {entry["input"] for entry in case["supplied"]} == used, case["id"]
        for entry in case["supplied"]:
            keys = {"input", "value", "unit", "should_come_from", "source"}
            assert keys <= set(entry) <= keys | {"conversion"}
            _check_source(entry["source"])
            if entry["unit"].startswith("ILS"):
                # docs/sources-and-provenance.md admits only this tier for a regulated amount.
                assert entry["source"]["tier"] == "policy-publication", case["id"]


def test_the_scorer_does_not_classify_a_child_by_age() -> None:
    """Section 66 leaves the birth and maturity years to section 40(b)(3)."""
    for case_id in ("il-2025-child-credit-points-age-18", "il-2026-child-credit-points-age-18"):
        case = copy.deepcopy(CASES[case_id])
        for entry in case["supplied"]:
            entry["value"] = not entry["value"]
        for figure in case["figures"][:2]:
            (before,) = oc.find_target(CASES[case_id], figure).inputs(CASES[case_id])
            (after,) = oc.find_target(case, figure).inputs(case)
            flipped = {name for name in before if before[name] != after[name]}
            assert len(flipped) == len(case["supplied"])


def test_each_year_has_at_least_thirty_cases() -> None:
    for year in (2025, 2026):
        assert sum(case["year"] == year for case in DOCUMENT["cases"]) >= 30


def test_a_wrong_figure_is_a_mismatch() -> None:
    case = CASES["il-2026-monthly-10060"]
    true_value = case["figures"][0]["value"]
    # The route adds two rules and turns a year into a month.
    engine = StandIn(Decimal(true_value) * 12 / 2)
    assert oc.score_figure(case, case["figures"][0], engine)["status"] == "match"

    planted = case["figures"][0] | {"value": true_value + 2}
    row = oc.score_figure(case, planted, engine)
    assert row["status"] == "mismatch"
    assert (row["stated"], row["computed"], row["difference"]) == (true_value + 2, true_value, -2)


@pytest.mark.parametrize(
    ("unit", "off_by", "status"),
    [
        ("ILS", "1", "match"),
        ("ILS", "-1.01", "mismatch"),
        ("credit_points", "0.25", "mismatch"),
        ("percent_of_pay", "0.01", "mismatch"),
    ],
)
def test_tolerance(unit: str, off_by: str, status: str) -> None:
    figure = {"value": 100, "unit": unit, "stated_in": "digits"}
    assert oc.compare(figure, Decimal(100) + Decimal(off_by))["status"] == status


@pytest.mark.parametrize("case_id", ["ni-bounds-2026", "il-2026-monthly-7010"])
def test_a_refusal_by_the_engine_is_never_read_as_not_covered(case_id: str) -> None:
    def refuse(inputs):
        raise RuntimeError("derived `new_dependency` has no formula version at 2026-01-01")

    with pytest.raises(RuntimeError, match="new_dependency"):
        _score(case_id, CASES[case_id]["figures"][-1]["output"], refuse)


def test_a_partial_repair_can_be_recorded(monkeypatch) -> None:
    """One set of inputs is right and another is not, so each needs its own recorded answer."""
    key = ("child-allowance-supplement-2026", SUPPLEMENT)
    sets = oc.find_target(CASES[key[0]], _figure(*key)).inputs(CASES[key[0]])
    assert len(sets) == 3
    given = ["113", "98", "113"]
    entry = ("entry", oc._decimals(("113", *((number,) for number in given))))
    monkeypatch.setattr(oc, "RECORDED_MISSES", {key: entry})

    def gap(answers: list[str]) -> str | None:
        row = _score(*key, lambda inputs: answers[sets.index(inputs)])
        assert row["status"] == "mismatch"
        return row["gap"]

    assert gap(given) == "entry"
    assert gap(["98", "113", "113"]) is None
    assert gap(["98", "98", "98"]) is None


def test_a_charge_the_source_says_is_not_due_must_be_zero() -> None:
    example = ("il-2025-surtax-example-3.1", "additional_tax_2_percent")
    assert _score(*example, "0")["status"] == "match"
    assert _score(*example, "0.01")["status"] == "mismatch"


def test_each_benefit_has_to_give_the_supplement_alone(recorded) -> None:
    names = (
        "parent_receives_income_support_benefit",
        "parent_receives_monthly_maintenance_payment",
    )
    scored = ("child-allowance-supplement-2026", SUPPLEMENT)
    for name in names:
        row = _score(*scored, lambda inputs, name=name: 113 if inputs[name] else 0)
        assert (row["status"], row["computed"]) == ("mismatch", 0)
        # The recorded 98 for two of the three does not cover the third.
        assert _score(*scored, lambda inputs, name=name: 98 if inputs[name] else 0)["gap"] is None
        assert _score(*scored, lambda inputs, name=name: 98 if inputs[name] else 105)["gap"] is None
    assert _score(*scored, 113)["status"] == "match"
    assert _score(*scored, 98)["gap"] == "entry"


MODULE = """
module:
  deferred_outputs:
  - output: il:statutes/act/section-1#left_out
rules:
- name: answer
  versions:
  - {effective_from: '2026-01-01', formula: known_input}
"""


@pytest.mark.parametrize(
    ("still_missing", "filled"),
    [
        (
            {"not_modules": ("statutes/act/section-2",)},
            {"not_modules": ("statutes/act/section-1",)},
        ),
        (
            {"deferred": ("il:statutes/act/section-1#left_out",)},
            {"deferred": ("il:statutes/act/section-1#answer",)},
        ),
        (
            {"not_inputs": (("statutes/act/section-1", "other_input"),)},
            {"not_inputs": (("statutes/act/section-1", "known_input"),)},
        ),
    ],
)
def test_a_gap_that_has_been_filled_is_an_error(tmp_path, still_missing, filled) -> None:
    (tmp_path / "il/statutes/act").mkdir(parents=True)
    (tmp_path / "il/statutes/act/section-1.yaml").write_text(MODULE)
    case = CASES["il-2025-annual-100000"]
    oc.check_gap(oc.Gap("missing", **still_missing), case, tmp_path)
    with pytest.raises(oc.StaleGap):
        oc.check_gap(oc.Gap("filled", **filled), case, tmp_path)


def test_a_rule_with_no_version_yet_is_a_gap_until_it_has_one(tmp_path) -> None:
    (tmp_path / "il/statutes/act").mkdir(parents=True)
    (tmp_path / "il/statutes/act/section-1.yaml").write_text(MODULE)
    gap = oc.Gap("no version", no_version=("il:statutes/act/section-1#answer",))
    oc.check_gap(gap, CASES["il-2025-annual-100000"], tmp_path)
    with pytest.raises(oc.StaleGap):
        oc.check_gap(gap, CASES["il-2026-monthly-10060"], tmp_path)
    gone = oc.Gap("renamed", no_version=("il:statutes/act/section-1#renamed",))
    with pytest.raises(oc.StaleGap):
        oc.check_gap(gone, CASES["il-2025-annual-100000"], tmp_path)


def test_scoreboard_belongs_to_these_cases() -> None:
    assert BOARD["stamp"]["cases_sha256"] == hashlib.sha256(oc.CASES.read_bytes()).hexdigest()
    assert BOARD["summary"] == oc.summarise(BOARD["results"])
    assert oc.SCOREBOARD_DOC.read_text(encoding="utf-8") == oc.render(BOARD)
    figures = [
        (case["id"], figure["output"], figure["value"], figure["stated_in"])
        for case in DOCUMENT["cases"]
        for figure in case["figures"]
    ]
    rows = [(r["case"], r["output"], r["stated"], r["stated_in"]) for r in BOARD["results"]]
    assert rows == figures


def test_every_miss_has_an_entry_in_the_encoding_gaps() -> None:
    """An unexplained miss is allowed when its entry says so and gives both numbers."""
    entries = (ROOT / "docs/ENCODING-GAPS.md").read_text(encoding="utf-8").split("\n### ")
    assert {(row["case"], row["output"]) for row in MISSES} == set(oc.RECORDED_MISSES)
    for row in MISSES:
        assert row["gap"], f"no entry covers {row['case']} {row['output']}"
        (entry,) = [text for text in entries if text.startswith(f"`{row['gap']}`")]
        heading = entry.partition("\n")[0]
        assert ("`unexplained`" in heading) == (row["gap"] in oc.UNEXPLAINED), row["gap"]
        if not row["explained"]:
            assert f"{row['stated']:,}" in entry
            assert f"{row['computed']:,.2f}" in entry


SECTION_121, SECTION_121B = oc._before_credits


@pytest.mark.parametrize(
    ("section_121", "section_121b", "status", "gap"),
    [
        ("224163.6", "2446.8", "mismatch", "entry"),
        ("230000", "2446.8", "mismatch", None),
        ("224163.6", "5000", "mismatch", None),
        ("200000", "0", "mismatch", None),
        # The same 18,884.2 a month, with the whole error in section 121.
        ("226610.4", "0", "mismatch", None),
        ("224163.6", "0", "match", None),
    ],
)
def test_a_wrong_answer_is_not_blamed_on_the_recorded_gap(
    recorded, section_121: str, section_121b: str, status: str, gap: str | None
) -> None:
    answers = {SECTION_121: section_121, SECTION_121B: section_121b}
    row = _score("il-2026-monthly-60130", "income_tax_before_credits", answers)
    assert (row["status"], row.get("gap")) == (status, gap)
    assert oc.summarise([row])["all"]["mismatch_unexplained"] == (status == "mismatch" and not gap)


def test_an_answer_that_only_rounds_to_the_recorded_one_is_another_miss(recorded) -> None:
    ceiling = ("ni-bounds-2026", "reduced_rate_ceiling")
    assert _score(*ceiling, "7699.59394243")["gap"] == "entry"
    assert _score(*ceiling, "7699.59394")["gap"] is None


def test_a_miss_can_have_an_entry_and_no_cause(recorded, monkeypatch) -> None:
    monkeypatch.setattr(oc, "UNEXPLAINED", frozenset({"entry"}))
    row = _score("ni-bounds-2026", "reduced_rate_ceiling", "7699.59394243")
    assert (row["gap"], row["explained"]) == ("entry", False)
    assert oc.summarise([row])["all"]["mismatch_unexplained"] == 1


def test_another_stated_figure_is_not_blamed_on_the_recorded_gap(recorded) -> None:
    case = CASES["child-allowance-by-order-2025"]
    fifth = _figure(case["id"], "allowance_child_5")
    assert oc.score_figure(case, fifth, StandIn(150))["gap"] == "entry"
    assert oc.score_figure(case, fifth | {"value": 999}, StandIn(150))["gap"] is None


@pytest.mark.parametrize(
    ("case_id", "at_640_000"),
    [
        ("3.1", {"additional_tax_3_percent": 1800, "additional_tax_total": 1800}),
        (
            "3.2",
            {
                "income_above_threshold": 460000,
                "additional_tax_3_percent": 13800,
                "additional_tax_2_percent": 1200,
                "additional_tax_total": 15000,
            },
        ),
        (
            "3.3",
            {
                "additional_tax_3_percent": 25800,
                "capital_income_above_threshold": 460000,
                "additional_tax_2_percent": 9200,
                "additional_tax_total": 35000,
            },
        ),
    ],
)
def test_the_threshold_alone_separates_640_000_from_the_directive(
    case_id: str, at_640_000: dict[str, int]
) -> None:
    """The directive's sums with 721,560 give its figures. With 640,000 they give the amounts here.

    This is arithmetic on the source. It does not read the modules or the recorded misses, so it
    still holds after the threshold is repaired.
    """
    case = CASES[f"il-2025-surtax-example-{case_id}"]
    facts = case["facts"]

    def sums(threshold: int) -> dict[str, Decimal]:
        excess = Decimal(max(0, facts["total_income"] - threshold))
        capital = Decimal(max(0, facts["dividend"] + facts["foreign_interest"] - threshold))
        general, extra = excess * 3 / 100, capital * 2 / 100
        return {
            "income_above_threshold": excess,
            "capital_income_above_threshold": capital,
            "additional_tax_3_percent": general,
            "additional_tax_2_percent": extra,
            "additional_tax_total": general + extra,
        }

    for figure in case["figures"]:
        assert abs(sums(721_560)[figure["output"]] - figure["value"]) <= 1, figure["output"]
    for output, amount in at_640_000.items():
        assert sums(640_000)[output] == amount


# Change in the general consumer price index from one November to the next, in percent, for the
# update on 1 January of the year given. Central Bureau of Statistics index, from the Bank of
# Israel's series CP_PCHYTY, retrieved 2026-12-23. The law skips 2025.
INDEX_CHANGE = {
    2015: "-0.0978", 2016: "-0.8972", 2017: "-0.3024", 2018: "0.3000", 2019: "1.1964",
    2020: "0.3034", 2021: "-0.5952", 2022: "2.4021", 2023: "5.2786", 2024: "3.3435",
    2026: "2.3610",
}  # fmt: skip
# National Insurance Institute, annual report for 2024, chapter 3 (children), table 1. It lists only
# the years in which an amount changed. The sources of the cases print the 2025 and 2026 amounts.
REPORT = {
    150: {2015: 150, 2018: 150, 2019: 152, 2020: 152, 2022: 156, 2023: 164, 2024: 169},
    188: {2015: 188, 2018: 189, 2019: 191, 2020: 192, 2022: 197, 2023: 207, 2024: 214},
}


@pytest.mark.parametrize("rise_step", ["0.0001", "0.1"], ids=["full rise", "one decimal"])
def test_the_yearly_update_gives_the_printed_child_amounts(rise_step: str) -> None:
    """Section 1's update, with each year rounded to a whole shekel. See ENCODING-GAPS.md.

    The printed amounts do not show whether the rise is rounded to one decimal first.
    """

    def path(amount: int) -> dict[int, int]:
        years, value = {}, Decimal(amount)
        for year in range(2015, 2027):
            rise = max(Decimal(0), Decimal(INDEX_CHANGE.get(year, "0")))
            rise = rise.quantize(Decimal(rise_step), ROUND_HALF_UP)
            value = (value * (1 + rise / 100)).quantize(Decimal(1), ROUND_HALF_UP)
            years[year] = int(value)
        return years

    for base, printed in REPORT.items():
        assert {year: path(base)[year] for year in printed} == printed
    for year, special in ((2025, 158), (2026, 162)):
        by_order = f"child-allowance-by-order-{year}"
        assert path(150)[year] == _figure(by_order, "allowance_child_1")["value"]
        assert path(188)[year] == _figure(by_order, "allowance_child_2")["value"]
        assert path(140)[year] == special
        supplement = _figure(
            f"child-allowance-supplement-{year}", "supplement_family_with_three_children"
        )
        assert (special * Decimal("0.7")).quantize(Decimal(1), ROUND_HALF_UP) == supplement["value"]


# The scoreboard is a dated result, so it keeps the words it was written with. Drop an entry
# once the scoreboard is written again.
REWORDED = {
    "The corpus holds only the text in force from 1 January 2026.": (
        "This repository encodes only the text in force from 1 January 2026."
    ),
}


def _reworded(results: list) -> list:
    text = json.dumps(results, ensure_ascii=False)
    for old, new in REWORDED.items():
        assert old in text, f"no longer in the scoreboard: {old}"
        text = text.replace(old, new)
    return json.loads(text)


@pytest.mark.parametrize("change", ["module", "pin"])
def test_a_re_encode_or_a_new_pin_puts_the_scoreboard_out_of_date(tmp_path, change: str) -> None:
    (tmp_path / "il").mkdir()
    (tmp_path / ".axiom").mkdir()
    module, pins = tmp_path / "il/module.yaml", tmp_path / ".axiom/workflow-toolchain.toml"
    module.write_text("old")
    pins.write_text('[workflow_toolchain]\naxiom_rules_engine_ref = "old"\n')
    marks = {"rules_sha256": oc.rules_digest(tmp_path), "engine_checkout_commit": "old"}
    assert oc.out_of_date(marks, tmp_path) == []
    changed = module if change == "module" else pins
    changed.write_text(changed.read_text().replace("old", "new"))
    assert len(oc.out_of_date(marks, tmp_path)) == 1


@pytest.mark.skipif(not BINARY, reason="no axiom-rules-engine binary found")
@pytest.mark.skipif(bool(OUT_OF_DATE), reason=f"scoreboard out of date: {OUT_OF_DATE}")
def test_real_engine_reproduces_the_scoreboard(tmp_path) -> None:
    engine = oc.Engine(Path(BINARY), tmp_path)
    assert oc.score(DOCUMENT, engine) == _reworded(BOARD["results"])
