"""The official cases are well formed, and the scorer reports a wrong value as wrong.

Most tests use a stand-in engine. The last two run the real one: the binary that
``AXIOM_RULES_ENGINE_BIN`` names, or else ``axiom-rules-engine`` on PATH, where the shared CI
workflow puts the commit this repository pins. Without either, they are skipped.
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
BINARY = os.environ.get("AXIOM_RULES_ENGINE_BIN") or shutil.which("axiom-rules-engine")
needs_engine = pytest.mark.skipif(not BINARY, reason="no axiom-rules-engine binary found")


class StandIn:
    """An engine that gives one answer to everything, or one per output, or refuses."""

    def __init__(self, answer=None, refusal: str | None = None) -> None:
        self.answer, self.refusal = answer, refusal

    def run(self, module, inputs, outputs, period):
        if self.refusal:
            raise oc.EngineRefusal(self.refusal)
        given = self.answer
        answers = given if isinstance(given, dict) else dict.fromkeys(outputs, given)
        return {name: Decimal(str(answers[name])) for name in outputs}


def _check_source(source: dict) -> None:
    for key in ("publisher", "title", "url", "page"):
        assert source[key]
    assert source["url"].startswith("https://")
    assert re.fullmatch(r"[0-9a-f]{64}", source["sha256"])
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", source["retrieved"])


def test_reference_file_schema() -> None:
    assert DOCUMENT["schema_version"] == 1
    assert DOCUMENT["jurisdiction"] == "il"
    assert len(CASES) == len(DOCUMENT["cases"]), "case ids repeat"
    for case in DOCUMENT["cases"]:
        required = {"id", "year", "kind", "period", "facts", "assumed", "supplied", "printed"}
        assert required | {"source"} <= set(case) <= required | {"source", "notes"}, case["id"]
        assert case["year"] in (2025, 2026)
        assert set(case["period"]) == {"period_kind", "start", "end"}
        assert case["period"]["start"].startswith(str(case["year"]))
        assert case["facts"]
        _check_source(case["source"])
        for entry in case["assumed"]:
            assert set(entry) == {"fact", "value", "why"}
        for entry in case["supplied"]:
            assert set(entry) == {"input", "value", "unit", "should_come_from", "source"}
            _check_source(entry["source"])
        assert case["printed"], case["id"]
        outputs = [printed["output"] for printed in case["printed"]]
        assert len(outputs) == len(set(outputs)), case["id"]
        for printed in case["printed"]:
            assert set(printed) == {"output", "value", "unit", "basis", "source_rounding"}
            assert type(printed["value"]) in (int, float)
            assert printed["unit"] in DOCUMENT["units"]
            assert printed["unit"] in oc.TOLERANCE
            assert printed["source_rounding"] > 0
            assert (case["kind"], printed["output"]) in oc.ROUTES, printed["output"]


def test_each_year_has_at_least_thirty_cases() -> None:
    for year in (2025, 2026):
        assert sum(case["year"] == year for case in DOCUMENT["cases"]) >= 30


def test_a_wrong_printed_value_is_a_mismatch() -> None:
    case = CASES["il-2026-monthly-10060"]
    true_value = case["printed"][0]["value"]
    # The route adds two rules and turns a year into a month.
    engine = StandIn(Decimal(true_value) * 12 / 2)
    assert oc.score_output(case, case["printed"][0], engine)["status"] == "match"

    planted = copy.deepcopy(case["printed"][0])
    planted["value"] = true_value + 2
    row = oc.score_output(case, planted, engine)
    assert row["status"] == "mismatch"
    assert (row["printed"], row["computed"], row["difference"]) == (true_value + 2, true_value, -2)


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
    printed = {"value": 100, "unit": unit, "source_rounding": 1}
    assert oc.compare(printed, Decimal(100) + Decimal(off_by))["status"] == status


def test_only_a_missing_version_counts_as_not_covered() -> None:
    case = CASES["il-2025-annual-100000"]
    refusal = f"derived `income_tax` {oc.NO_VERSION} 2025-01-01"
    row = oc.score_output(case, case["printed"][0], StandIn(refusal=refusal))
    assert row["status"] == "not_covered"
    assert "§121" in row["missing"]

    with pytest.raises(oc.EngineRefusal):
        oc.score_output(case, case["printed"][0], StandIn(refusal="missing input `x`"))


def test_every_gap_is_still_a_gap() -> None:
    gaps = 0
    for case in DOCUMENT["cases"]:
        for printed in case["printed"]:
            target = oc.ROUTES[case["kind"], printed["output"]]
            if not isinstance(target, (oc.Route, oc.Gap)):
                target = target(case)
            if isinstance(target, oc.Gap):
                oc.check_gap(target, case)
                gaps += 1
    assert gaps


@pytest.mark.parametrize(
    "gap",
    [
        oc.Gap("encoded module", not_modules=(f"{oc.ITO}/section-121",)),
        oc.Gap("output not deferred", deferred=(f"il:{oc.ITO}/section-121#income_tax",)),
        oc.Gap("input that exists", not_inputs=((oc.PIPELINE, "child_2_age_at_month_years"),)),
        oc.Gap("version in force", no_version=(f"il:{oc.ITO}/section-121#income_tax",)),
    ],
)
def test_a_gap_that_has_been_filled_is_an_error(gap) -> None:
    with pytest.raises(oc.StaleGap):
        oc.check_gap(gap, CASES["il-2026-monthly-10060"])


def test_scoreboard_belongs_to_these_cases() -> None:
    board = json.loads(oc.SCOREBOARD.read_text(encoding="utf-8"))
    assert board["stamp"]["cases_sha256"] == hashlib.sha256(oc.CASES.read_bytes()).hexdigest()
    assert board["summary"] == oc.summarise(board["results"])
    assert oc.SCOREBOARD_DOC.read_text(encoding="utf-8") == oc.render(board)
    printed = [
        (case["id"], printed["output"], printed["value"])
        for case in DOCUMENT["cases"]
        for printed in case["printed"]
    ]
    assert [(r["case"], r["output"], r["printed"]) for r in board["results"]] == printed


def _printed(case_id: str, output: str) -> dict:
    return next(entry for entry in CASES[case_id]["printed"] if entry["output"] == output)


def _misses() -> list[dict]:
    board = json.loads(oc.SCOREBOARD.read_text(encoding="utf-8"))
    return [row for row in board["results"] if row["status"] == "mismatch"]


def test_every_miss_names_a_recorded_gap() -> None:
    recorded = (ROOT / "docs/ENCODING-GAPS.md").read_text(encoding="utf-8")
    for row in _misses():
        assert row["known_gap"], f"unexplained: {row['case']} {row['output']}"
        assert f"### `{row['known_gap']}`" in recorded


def test_every_known_miss_is_still_a_miss() -> None:
    assert {(row["case"], row["output"]) for row in _misses()} == set(oc.KNOWN_MISSES)


# The engine answers 18,884.2 a month here: section 121 gives 224,163.6 a year, which is right, and
# section 121b gives 2,446.8, which is wrong because of the threshold.
SECTION_121, SECTION_121B = oc._before_credits


@pytest.mark.parametrize(
    ("section_121", "section_121b", "status", "gap"),
    [
        ("224163.6", "2446.8", "mismatch", oc.THRESHOLD_GAP),
        ("230000", "2446.8", "mismatch", None),
        ("224163.6", "5000", "mismatch", None),
        ("200000", "0", "mismatch", None),
        ("224163.6", "0", "match", None),
    ],
)
def test_a_wrong_answer_is_not_blamed_on_the_known_gap(
    section_121: str, section_121b: str, status: str, gap: str | None
) -> None:
    case = CASES["il-2026-monthly-60130"]
    engine = StandIn({SECTION_121: section_121, SECTION_121B: section_121b})
    row = oc.score_output(case, case["printed"][0], engine)
    assert (row["status"], row.get("known_gap")) == (status, gap)
    assert oc.summarise([row])["all"]["mismatch_unexplained"] == (status == "mismatch" and not gap)


def test_a_wrong_printed_figure_is_not_blamed_on_the_known_gap() -> None:
    for (case_id, output), miss in oc.KNOWN_MISSES.items():
        printed = _printed(case_id, output)
        assert Decimal(str(printed["value"])) == miss.printed, (case_id, output)
        assert oc.known_gap(case_id, output, printed["value"], miss.answer) == miss.gap
        assert oc.known_gap(case_id, output, printed["value"] + 1, miss.answer) is None

    case = CASES["child-allowance-by-order-2025"]
    fifth = copy.deepcopy(_printed(case["id"], "allowance_child_5"))
    assert oc.score_output(case, fifth, StandIn(150))["known_gap"] == oc.UPDATE_GAP
    fifth["value"] = 999
    row = oc.score_output(case, fifth, StandIn(150))
    assert (row["status"], row["known_gap"]) == ("mismatch", None)


def test_a_new_miss_elsewhere_on_the_same_rules_is_unexplained() -> None:
    case = CASES["il-2026-monthly-10060"]
    row = oc.score_output(case, case["printed"][0], StandIn(0))
    assert (row["status"], row["known_gap"]) == ("mismatch", None)
    zero = CASES["il-2025-surtax-example-3.3"]
    for printed in zero["printed"]:
        row = oc.score_output(zero, printed, StandIn(0))
        assert (row["status"], row["known_gap"]) == ("mismatch", None)


@pytest.mark.parametrize(
    "case_id", [f"il-2025-surtax-example-{number}" for number in ("3.1", "3.2", "3.3")]
)
def test_the_threshold_alone_explains_the_additional_tax_misses(case_id: str) -> None:
    """640,000 gives the recorded answer and 721,560 the printed one, on the same arithmetic."""
    facts = CASES[case_id]["facts"]
    capital = facts["dividend"] + facts["foreign_interest"]
    for threshold, expected in (
        (
            640_000,
            lambda output, entry: getattr(oc.KNOWN_MISSES.get((case_id, output)), "answer", entry),
        ),
        (721_560, lambda output, entry: entry),
    ):
        excess = max(0, facts["total_income"] - threshold)
        capital_excess = max(0, capital - threshold)
        general, extra = Decimal(excess) * 3 / 100, Decimal(capital_excess) * 2 / 100
        answers = {
            "income_above_threshold": excess,
            "additional_tax_3_percent": general,
            "additional_tax_2_percent": extra,
            "additional_tax_total": general + extra,
        }
        for printed in CASES[case_id]["printed"]:
            output = printed["output"]
            assert abs(answers[output] - expected(output, printed["value"])) <= 1, output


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
        assert path(150)[year] == _printed(by_order, "allowance_child_1")["value"]
        assert path(188)[year] == _printed(by_order, "allowance_child_2")["value"]
        assert path(140)[year] == special
        supplement = _printed(
            f"child-allowance-supplement-{year}", "supplement_family_with_three_children"
        )
        assert (special * Decimal("0.7")).quantize(Decimal(1), ROUND_HALF_UP) == supplement["value"]


@needs_engine
def test_real_engine_reports_a_planted_error(tmp_path) -> None:
    engine = oc.Engine(Path(BINARY), tmp_path)
    case = copy.deepcopy(CASES["il-2026-monthly-10060"])
    assert oc.score_output(case, case["printed"][0], engine)["status"] == "match"
    case["printed"][0]["value"] += 2
    assert oc.score_output(case, case["printed"][0], engine)["status"] == "mismatch"


@needs_engine
def test_real_engine_reproduces_the_scoreboard(tmp_path) -> None:
    board = json.loads(oc.SCOREBOARD.read_text(encoding="utf-8"))
    assert oc.score(DOCUMENT, oc.Engine(Path(BINARY), tmp_path)) == board["results"]
