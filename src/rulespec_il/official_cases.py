"""Score the encoded rules against cases that official publishers print.

The cases are in ``data/oracles/official-cases.json``. For every printed output this
module does one of two things:

* it asks the Axiom rules engine for the matching rule and compares the answer; or
* it reports "not covered" and names the provision that is missing, after checking that
  the provision really is missing from the encoded modules.

There is no tax or benefit logic here. The only arithmetic on engine answers is a change
of unit (a year's tax to a month, a rate to a percentage) and one sum of two engine
answers that a source prints as one figure. Both are written into each result row.

    python src/rulespec_il/official_cases.py --engine /path/to/axiom-rules-engine
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import tempfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

import tomllib
import yaml

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "data/oracles/official-cases.json"
SCOREBOARD = ROOT / "data/oracles/official-cases-scoreboard.json"
SCOREBOARD_DOC = ROOT / "docs/official-cases-scoreboard.md"

# How far an engine answer may be from the printed figure and still match.
TOLERANCE = {
    "ILS": Decimal(1),
    "credit_points": Decimal(0),
    "percent_of_pay": Decimal(0),
}

ITO = "statutes/income-tax-ordinance"
NII = "statutes/national-insurance-law-1995"
HEALTH = "statutes/national-health-insurance-law-1994"
PIPELINE = "statutes/composed/worker-with-children-monthly-net-pipeline"
NO_VERSION = "has no formula version at"


class EngineRefusal(Exception):
    """The engine declined to answer; the message is its own."""


class StaleGap(Exception):
    """A provision listed as missing is in fact encoded, so the case needs a route."""


# --------------------------------------------------------------------------- engine


class Engine:
    """Compile encoded modules and run them on the axiom-rules-engine binary."""

    def __init__(self, binary: Path, workdir: Path, root: Path = ROOT) -> None:
        self.binary, self.workdir, self.root = binary, workdir, root
        self._artifacts: dict[str, Path] = {}

    def _artifact(self, module: str) -> Path:
        if module not in self._artifacts:
            output = self.workdir / (module.replace("/", "_") + ".json")
            done = subprocess.run(
                [self.binary, "compile", "--program", self.root / f"il/{module}.yaml",
                 "--rulespec-root", self.root, "--output", output],
                capture_output=True, text=True, check=False,
            )  # fmt: skip
            if done.returncode:
                raise RuntimeError(f"{module} does not compile: {done.stderr.strip()}")
            self._artifacts[module] = output
        return self._artifacts[module]

    def run(self, module: str, inputs: dict, outputs: Iterable[str], period: dict) -> dict:
        """Answer ``outputs`` (full rule ids) for one person over one period."""
        interval = {"start": period["start"], "end": period["end"]}
        request = {
            "mode": "explain",
            "dataset": {
                "inputs": [
                    {"name": name if "#" in name else f"il:{module}#input.{name}",
                     "entity": "Person", "entity_id": "person",
                     "interval": interval, "value": _wire(value)}
                    for name, value in inputs.items()
                ],
                "relations": [],
            },
            "queries": [{"entity_id": "person", "period": period, "outputs": list(outputs)}],
        }  # fmt: skip
        done = subprocess.run(
            [self.binary, "run-compiled", "--artifact", self._artifact(module)],
            input=json.dumps(request), capture_output=True, text=True, check=False,
        )  # fmt: skip
        if done.returncode:
            raise EngineRefusal(done.stderr.strip())
        answers = json.loads(done.stdout)["results"][0]["outputs"]
        return {name: Decimal(str(answers[name]["value"]["value"])) for name in outputs}


def _wire(value) -> dict:
    if isinstance(value, bool):
        return {"kind": "bool", "value": value}
    if isinstance(value, int):
        return {"kind": "integer", "value": value}
    return {"kind": "decimal", "value": str(value)}


# ------------------------------------------------------------- routes to the engine


@dataclass(frozen=True)
class Route:
    """Which rule answers a printed output, and what the engine is given.

    ``inputs`` returns one set of inputs, or several when the source prints one figure
    for a range of ages; every set must then reproduce the figure. ``supplied`` names the
    supplied amounts the answer depends on. ``if_no_version`` names what is missing when
    the engine says the rule has no version in force for the case's period.
    """

    module: str
    outputs: tuple[str, ...]
    inputs: Callable[[dict], list[dict]]
    supplied: bool = False
    per_year_to_month: bool = False
    rate_to_percent: bool = False
    if_no_version: str = ""


@dataclass(frozen=True)
class Gap:
    """A printed output no encoded rule computes, with checks that this is still so."""

    missing: str
    not_modules: tuple[str, ...] = ()
    deferred: tuple[str, ...] = ()
    not_inputs: tuple[tuple[str, str], ...] = ()
    no_version: tuple[str, ...] = field(default=())


def _module_yaml(module: str, root: Path = ROOT) -> dict:
    return yaml.safe_load((root / f"il/{module}.yaml").read_text(encoding="utf-8"))


def check_gap(gap: Gap, case: dict, root: Path = ROOT) -> None:
    """Raise StaleGap when something the gap calls missing is now encoded."""
    if not (gap.not_modules or gap.deferred or gap.not_inputs or gap.no_version):
        raise ValueError(f"a gap needs something that can be checked: {gap.missing}")
    for module in gap.not_modules:
        if (root / f"il/{module}.yaml").exists():
            raise StaleGap(f"{case['id']}: il/{module}.yaml now exists")
    for output in gap.deferred:
        base = output.split("#")[0].removeprefix("il:")
        while not (root / f"il/{base}.yaml").exists():
            base = base.rpartition("/")[0]
            if not base:
                raise ValueError(f"no module file holds {output}")
        listed = _module_yaml(base, root)["module"].get("deferred_outputs") or []
        if output not in {entry["output"] for entry in listed}:
            raise StaleGap(f"{case['id']}: {output} is no longer deferred")
    for module, name in gap.not_inputs:
        if name in (root / f"il/{module}.yaml").read_text(encoding="utf-8"):
            raise StaleGap(f"{case['id']}: {module} now reads {name}")
    for output in gap.no_version:
        module, _, rule_name = output.removeprefix("il:").partition("#")
        rule = next(r for r in _module_yaml(module, root)["rules"] if r["name"] == rule_name)
        first = min(str(version["effective_from"]) for version in rule["versions"])
        if first <= case["period"]["start"]:
            raise StaleGap(f"{case['id']}: {output} has a version from {first}")


def _supplied(case: dict) -> dict:
    return {entry["input"]: entry["value"] for entry in case["supplied"]}


def _assumed(case: dict) -> dict:
    return {entry["fact"]: entry["value"] for entry in case["assumed"]}


def _tax_schedule(from_work: bool) -> Callable[[dict], list[dict]]:
    def inputs(case: dict) -> list[dict]:
        income, assumed = case["facts"]["annual_taxable_income"], _assumed(case)
        books = income if assumed["income_requires_books_not_kept"] else 0
        return [{
            "taxable_income": income,
            "taxable_income_from_personal_exertion": income if from_work else 0,
            "individual_has_reached_age_sixty": not assumed["under_60"],
            "personal_exertion_taxable_income_requiring_books_without_acceptable_books":
                books if from_work else 0,
            "other_taxable_income_requiring_books_without_acceptable_books":
                0 if from_work else books,
        }]  # fmt: skip

    return inputs


def _pay(case: dict) -> list[dict]:
    facts, assumed = case["facts"], _assumed(case)
    inputs = {
        "monthly_gross_wage_ils": facts["monthly_gross_pay"],
        "taxpayer_is_at_least_60_years_old": not assumed["under_60"],
        "books_of_account_required_but_not_kept": assumed["income_requires_books_not_kept"],
    }
    if "sex" in facts:
        inputs |= {
            "taxpayer_is_a_woman": facts["sex"] == "woman",
            "taxpayer_is_israeli_resident": facts["israeli_resident"],
            "number_of_children": len(facts["children_ages"]),
        }
    return [inputs | _supplied(case)]


def _child_points(case: dict) -> list[dict]:
    return [
        {
            "child_age_attained_in_tax_year": age,
            "child_is_in_birth_year": age == 0,
            "child_is_in_maturity_year": age == 18,
            "child_is_before_maturity_year": age < 18,
        }
        for age in case["facts"]["child_ages_in_tax_year"]
    ]


def _pipeline_child_points(woman: bool) -> Callable[[dict], list[dict]]:
    def inputs(case: dict) -> list[dict]:
        return [
            {
                "taxpayer_is_a_woman": woman,
                "number_of_children": 1,
                "child_1_age_years": age,
                "child_1_is_in_birth_year": age == 0,
                "child_1_is_in_maturity_year": age == 18,
            }
            for age in case["facts"]["child_ages_in_tax_year"]
        ]

    return inputs


def _additional_tax(case: dict) -> list[dict]:
    facts = case["facts"]
    return [{
        "taxable_income_for_section_121b": facts["total_income"],
        "taxable_income_from_sources_under_section_2_1_or_2": facts["salary_or_business_income"],
        "taxable_income_from_personal_exertion_not_under_section_2_1_or_2": 0,
    }]  # fmt: skip


def _child_allowance(position: int) -> Callable[[dict], list[dict]]:
    def inputs(case: dict) -> list[dict]:
        return [{
            "child_position_in_parent_child_count": position,
            "child_was_born_before_statutory_cutoff_date":
                case["facts"]["child_born_before_1_june_2003"],
        }]  # fmt: skip

    return inputs


def _supplement(case: dict) -> list[dict]:
    return [{
        "parent_is_entitled_to_child_allowance_for_current_child":
            _assumed(case)["parent_entitled_to_child_allowance"],
        "parent_receives_income_support_benefit":
            case["facts"]["receives_income_support_or_maintenance"],
        "parent_receives_monthly_maintenance_payment": False,
        "parent_child_count": 3,
        "child_position_in_parent_child_count": 3,
    }]  # fmt: skip


def _family(case: dict) -> list[dict]:
    assumed, children = _assumed(case), case["facts"]["children_under_18"]
    inputs = {
        "monthly_gross_wage_ils": assumed["monthly_gross_wage"],
        "taxpayer_is_an_insured_parent": assumed["insured_parent"],
        "number_of_children": children,
    }
    for number in (1, 2):
        here = number <= children
        inputs |= {
            f"child_{number}_is_present_in_israel": here and assumed["children_present_in_israel"],
            f"child_{number}_age_at_month_years": assumed["child_age_at_month"] if here else 0,
        }
    return [inputs | _supplied(case)]


def _ceiling(case: dict) -> list[dict]:
    # The two published index levels. In 2025 there are none: the rule has no version then.
    return [{name: value for name, value in _supplied(case).items() if name.startswith("price_")}]


def _maximum(case: dict) -> list[dict]:
    name = "basic_amount_under_section_1_definition_paragraph_3"
    return [{name: _supplied(case)[name]}]


def _nothing(case: dict) -> list[dict]:
    return [{}]


def _resident(case: dict) -> list[dict]:
    return [{"individual_is_israeli_resident_in_tax_year": case["facts"]["israeli_resident"]}]


SCHEDULE_2025 = (
    "Income Tax Ordinance §121 as it stood in 2025 (20% band to 193,800, 31% band to 269,280). "
    "The corpus holds only the text in force from 1 January 2026."
)
DEDUCTION = (
    "National Health Insurance Law §14(ב)(1) and §14(ו1), the employee's health contribution, "
    "and National Insurance Law §342(ג)(1), the employee's deduction"
)
POINT_VALUE = (
    "Income Tax Ordinance §33א with §120א and §120ב, the value of a credit point in the year"
)
HEALTH_RATE = "National Health Insurance Law §14(ב)(1) and §14(ו1), the health contribution rates"
EMPLOYEE_DEDUCTION = f"il:{NII}/section-342/c/1#employee_wage_deduction"
SECTION_14 = f"{HEALTH}/section-14"

_deduction = Gap(DEDUCTION, not_modules=(SECTION_14,), deferred=(EMPLOYEE_DEDUCTION,))
_health_rate = Gap(HEALTH_RATE, not_modules=(SECTION_14,))
_point_value = Gap(POINT_VALUE, deferred=(f"il:{ITO}/section-33a#tax_credit_point_amount",))
_employer = Gap(
    "National Insurance Law §342(ב), the employer's own share of the contribution",
    deferred=(f"il:{NII}/section-342/b#employer_contributions_for_employee",),
)
_two_children = Gap(
    "National Insurance Law §68(א) added up over a family: the composed pipeline holds two children",
    not_inputs=((PIPELINE, "child_3_age_at_month_years"),),
)
_family_supplement = Gap(
    "National Insurance Law §68(ג) in the composed pipeline, which does not read whether the "
    "family gets income support",
    not_inputs=((PIPELINE, "parent_receives_income_support_benefit"),),
)
_before_credits = (
    f"il:{ITO}/section-121#income_tax",
    f"il:{ITO}/section-121b#total_additional_tax",
)


def _surtax(rule: str) -> Route:
    return Route(f"{ITO}/section-121b", (f"il:{ITO}/section-121b#{rule}",), _additional_tax)


def _rate(rule: str) -> Route:
    module = f"{NII}/schedule-j/sign-1"
    return Route(module, (f"il:{module}#{rule}",), _nothing, rate_to_percent=True)


def _points(section: str, rule: str, inputs: Callable[[dict], list[dict]]) -> Route:
    return Route(f"{ITO}/{section}", (f"il:{ITO}/{section}#{rule}",), inputs)


def _allowance(position: int) -> Route:
    module = f"{NII}/section-68"
    return Route(
        module, (f"il:{module}#monthly_child_allowance_for_child",), _child_allowance(position)
    )


def _threshold(case: dict) -> Gap:
    not_inputs = (
        ((PIPELINE, "child_3_age_years"),) if len(case["facts"]["children_ages"]) > 2 else ()
    )
    also = " The composed pipeline also holds only two children." if not_inputs else ""
    return Gap(
        SCHEDULE_2025 + also,
        not_inputs=not_inputs,
        no_version=(f"il:{ITO}/section-121#income_tax",),
    )


def _family_total(case: dict) -> Route | Gap:
    if case["facts"]["receives_subsistence_benefit"]:
        return _family_supplement
    if case["facts"]["children_under_18"] > 2:
        return _two_children
    return Route(PIPELINE, (f"il:{PIPELINE}#monthly_child_allowance_ils",), _family, supplied=True)


def _child_table(woman: bool) -> Callable[[dict], Route]:
    def route(case: dict) -> Route:
        if case["year"] >= 2026:
            rule = "child_1_credit_points_under_section_66_schedule"
            return Route(PIPELINE, (f"il:{PIPELINE}#{rule}",), _pipeline_child_points(woman))
        rule = (
            "woman_child_credit_points_before_birth_year_election"
            if woman
            else "man_credit_points_in_respect_of_child"
        )
        return _points("section-66", rule, _child_points)

    return route


# (kind of case, printed output) -> a route, a gap, or a function of the case that picks one.
ROUTES: dict[tuple[str, str], Route | Gap | Callable[[dict], Route | Gap]] = {
    ("annual_income_tax_table", "income_tax_before_credits_income_from_work"): Route(
        f"{ITO}/section-121", _before_credits[:1], _tax_schedule(True), if_no_version=SCHEDULE_2025
    ),
    ("annual_income_tax_table", "income_tax_before_credits_other_income"): Route(
        f"{ITO}/section-121", _before_credits[:1], _tax_schedule(False), if_no_version=SCHEDULE_2025
    ),
    ("income_tax_threshold", "monthly_income_below_which_income_tax_is_zero"): _threshold,
    ("basic_credit_points", "resident_points"): _points(
        "section-34", "tax_credit_points_for_israeli_resident", _resident
    ),
    ("basic_credit_points", "travel_points"): _points(
        "section-36", "tax_credit_points_for_travel", _resident
    ),
    ("basic_credit_points", "woman_points"): _points(
        "section-36a", "tax_credit_points_for_woman", lambda case: [{"individual_is_woman": True}]
    ),
    ("basic_credit_points", "single_parent_points"): Gap(
        "Income Tax Ordinance §40(ב), credit points for a single parent",
        not_modules=(f"{ITO}/section-40",),
    ),
    ("basic_credit_points", "youth_16_17_points"): Gap(
        "Income Tax Ordinance §40ב, the credit point at ages 16 and 17",
        not_modules=(f"{ITO}/section-40b",),
    ),
    ("basic_credit_points", "credit_point_value"): _point_value,
    ("basic_credit_points", "travel_points_value"): _point_value,
    ("basic_credit_points", "woman_points_value"): _point_value,
    ("child_credit_points", "married_man_points"): _child_table(False),
    ("child_credit_points", "married_woman_points"): _child_table(True),
    ("child_credit_points", "married_man_points_value"): _point_value,
    ("child_credit_points", "married_woman_points_value"): _point_value,
    ("additional_tax_example", "income_above_threshold"): _surtax(
        "taxable_income_excess_over_additional_tax_threshold"
    ),
    ("additional_tax_example", "additional_tax_3_percent"): _surtax("general_additional_tax"),
    ("additional_tax_example", "additional_tax_2_percent"): _surtax(
        "capital_source_additional_tax"
    ),
    ("additional_tax_example", "additional_tax_total"): _surtax("total_additional_tax"),
    ("monthly_income_tax", "income_tax_before_credits"): Route(
        PIPELINE, _before_credits, _pay, per_year_to_month=True
    ),
    ("monthly_income_tax_with_credits", "income_tax_before_credits"): Route(
        PIPELINE, _before_credits, _pay, per_year_to_month=True
    ),
    ("monthly_income_tax_with_credits", "basic_credit_points"): Route(
        PIPELINE, (f"il:{PIPELINE}#annual_credit_points",), _pay
    ),
    ("monthly_income_tax_with_credits", "woman_points"): Route(
        PIPELINE, (f"il:{ITO}/section-36a#tax_credit_points_for_woman",), _pay
    ),
    ("monthly_income_tax_with_credits", "income_tax_after_credits"): Route(
        PIPELINE, (f"il:{PIPELINE}#annual_income_tax_after_credits_ils",), _pay,
        supplied=True, per_year_to_month=True,
    ),
    ("reserve_duty_credit_points", "reserve_duty_points"): Gap(
        "Income Tax Ordinance §39ב, credit points for reserve duty as a combat soldier",
        not_modules=(f"{ITO}/section-39b",),
    ),
    ("employee_contributions", "employee_national_insurance_and_health_contributions"): _deduction,
    ("contribution_rates", "employee_national_insurance_reduced_rate"): _rate(
        "total_employee_deduction_within_reduced_band"
    ),
    ("contribution_rates", "employee_national_insurance_full_rate"): _rate(
        "total_employee_deduction_upper_band"
    ),
    ("contribution_rates", "employee_health_reduced_rate"): _health_rate,
    ("contribution_rates", "employee_health_full_rate"): _health_rate,
    ("contribution_rates", "employee_total_reduced_rate"): _deduction,
    ("contribution_rates", "employee_total_full_rate"): _deduction,
    ("contribution_rates", "employer_national_insurance_reduced_rate"): _employer,
    ("contribution_rates", "employer_national_insurance_full_rate"): _employer,
    ("contribution_bounds", "maximum_income_for_contributions"): Route(
        f"{NII}/schedule-k/sign-1",
        (f"il:{NII}/schedule-k/sign-1#employee_monthly_maximum_insurable_income",),
        _maximum, supplied=True,
    ),
    ("contribution_bounds", "reduced_rate_ceiling"): Route(
        f"{NII}/section-334", (f"il:{NII}/section-334#reduced_collection_bracket",), _ceiling,
        supplied=True,
        if_no_version="The rule for the reduced-rate ceiling in 2025, when the source defines it "
        "as 60% of a frozen average wage. National Insurance Law §334 is encoded from 2026.",
    ),
    ("child_allowance_supplement", "supplement_family_with_three_children"): Route(
        f"{NII}/section-68",
        (f"il:{NII}/section-68#income_support_or_maintenance_child_allowance_supplement",),
        _supplement,
    ),
    ("child_allowance_supplement", "supplement_family_with_four_or_more_children"): Gap(
        "National Insurance Law §68(ג) added up over the third and fourth child",
        not_inputs=((PIPELINE, "parent_receives_income_support_benefit"),),
    ),
    ("child_allowance_family_total", "family_child_allowance"): _family_total,
}  # fmt: skip
ROUTES |= {
    ("child_allowance_by_order", f"allowance_child_{name}"): _allowance(position)
    for name, position in [(str(n), n) for n in range(1, 7)] + [("7_and_later", 7)]
}

# Misses with a recorded cause. Each names its entry in docs/ENCODING-GAPS.md, the figure the source
# prints and the exact answer the engine gives because of that gap, both in the printed unit. A miss
# on another figure, against another printed figure or with another answer has some other cause, so
# the scorer reports it as unexplained.
THRESHOLD_GAP = "additional-tax-threshold-is-the-statute-s-nominal-figure"
UPDATE_GAP = "nii-section-1-update-rule-not-encoded"
ROUNDED_RISE_GAP = "nii-section-334-published-ceiling-uses-a-rounded-rise"


@dataclass(frozen=True)
class KnownMiss:
    gap: str
    printed: Decimal
    answer: Decimal


def _allowances(first: str, second: str) -> dict[str, tuple[str, str]]:
    """The seven printed amounts by order of birth, each with the module's answer."""
    return {
        f"allowance_child_{name}": (second, "188") if name in ("2", "3", "4") else (first, "150")
        for name in ("1", "2", "3", "4", "5", "6", "7_and_later")
    }


# gap, case, {output: (printed, answer)}
KNOWN_MISSES: dict[tuple[str, str], KnownMiss] = {
    (case, output): KnownMiss(gap, Decimal(printed), Decimal(answer))
    for gap, case, figures in (
        (THRESHOLD_GAP, "il-2025-surtax-example-3.1", {
            "additional_tax_3_percent": ("0", "1800"),
            "additional_tax_total": ("0", "1800"),
        }),
        (THRESHOLD_GAP, "il-2025-surtax-example-3.2", {
            "income_above_threshold": ("378440", "460000"),
            "additional_tax_3_percent": ("11353", "13800"),
            "additional_tax_2_percent": ("0", "1200"),
            "additional_tax_total": ("11353", "15000"),
        }),
        (THRESHOLD_GAP, "il-2025-surtax-example-3.3", {
            "additional_tax_3_percent": ("23353", "25800"),
            "additional_tax_2_percent": ("7569", "9200"),
            "additional_tax_total": ("30922", "35000"),
        }),
        (THRESHOLD_GAP, "il-2026-monthly-60130", {
            "income_tax_before_credits": ("18680", "18884.2"),
        }),
        (UPDATE_GAP, "child-allowance-by-order-2025", _allowances("169", "214")),
        (UPDATE_GAP, "child-allowance-by-order-2026", _allowances("173", "219")),
        (UPDATE_GAP, "child-allowance-supplement-2025", {
            "supplement_family_with_three_children": ("111", "98"),
        }),
        (UPDATE_GAP, "child-allowance-supplement-2026", {
            "supplement_family_with_three_children": ("113", "98"),
        }),
        (ROUNDED_RISE_GAP, "ni-bounds-2026", {"reduced_rate_ceiling": ("7703", "7699.5939")}),
    )
    for output, (printed, answer) in figures.items()
}  # fmt: skip


def known_gap(case_id: str, output: str, printed: float, computed: float) -> str | None:
    """The recorded gap behind a miss, if it accounts for this printed figure and this answer."""
    miss = KNOWN_MISSES.get((case_id, output))
    found = (Decimal(str(printed)), Decimal(str(computed)))
    return miss.gap if miss and (miss.printed, miss.answer) == found else None


# -------------------------------------------------------------------------- scoring


def compare(printed: dict, computed: Decimal) -> dict:
    """Compare one engine answer, already in the printed unit, with the printed figure."""
    value = Decimal(str(printed["value"]))
    difference = computed - value
    return {
        "status": "match" if abs(difference) <= TOLERANCE[printed["unit"]] else "mismatch",
        "computed": _plain(computed),
        "difference": _plain(difference),
        "within_source_rounding": abs(difference) <= Decimal(str(printed["source_rounding"])) / 2,
    }


def _plain(value: Decimal) -> float | int:
    value = value.quantize(Decimal("0.0001"))
    return int(value) if value == value.to_integral_value() else float(value)


def score_output(case: dict, printed: dict, engine, root: Path = ROOT) -> dict:
    row = {
        "case": case["id"], "year": case["year"], "kind": case["kind"],
        "output": printed["output"], "printed": printed["value"], "unit": printed["unit"],
        "basis": printed["basis"], "source_rounding": printed["source_rounding"],
    }  # fmt: skip
    target = ROUTES[case["kind"], printed["output"]]
    if not isinstance(target, (Route, Gap)):
        target = target(case)
    if isinstance(target, Gap):
        check_gap(target, case, root)
        return row | {"status": "not_covered", "missing": target.missing}

    computed = []
    for inputs in target.inputs(case):
        try:
            answers = engine.run(target.module, inputs, target.outputs, case["period"])
        except EngineRefusal as refusal:
            if target.if_no_version and NO_VERSION in str(refusal):
                return row | {"status": "not_covered", "missing": target.if_no_version,
                              "engine_message": str(refusal)}  # fmt: skip
            raise
        value = sum(answers.values(), Decimal(0))
        if target.per_year_to_month:
            value /= 12
        if target.rate_to_percent:
            value *= 100
        computed.append(value)
    farthest = max(computed, key=lambda value: abs(value - Decimal(str(printed["value"]))))
    row |= compare(printed, farthest)
    row["rules"] = list(target.outputs)
    row["conversion"] = ", ".join(
        text for used, text in (
            (len(target.outputs) > 1, "sum of the two rules"),
            (target.per_year_to_month, "year to month"),
            (target.rate_to_percent, "rate to percent"),
        ) if used
    ) or None  # fmt: skip
    row["amounts"] = "supplied" if target.supplied else "from the rules"
    if row["status"] == "mismatch":
        row["known_gap"] = known_gap(
            case["id"], printed["output"], printed["value"], row["computed"]
        )
    return row


def score(document: dict, engine, root: Path = ROOT) -> list[dict]:
    return [
        score_output(case, printed, engine, root)
        for case in document["cases"]
        for printed in case["printed"]
    ]


def summarise(rows: list[dict]) -> dict:
    def count(subset: list[dict]) -> dict:
        matches = [row for row in subset if row["status"] == "match"]
        return {
            "printed_outputs": len(subset),
            "match": len(matches),
            "match_using_supplied_amounts": sum(r["amounts"] == "supplied" for r in matches),
            "mismatch": sum(row["status"] == "mismatch" for row in subset),
            "mismatch_unexplained": sum(
                row["status"] == "mismatch" and row["known_gap"] is None for row in subset
            ),
            "not_covered": sum(row["status"] == "not_covered" for row in subset),
        }

    def groups(*keys: str) -> list[dict]:
        found = list(dict.fromkeys(tuple(row[key] for key in keys) for row in rows))
        return [
            dict(zip(keys, group, strict=True))
            | count([row for row in rows if tuple(row[key] for key in keys) == group])
            for group in found
        ]

    return {
        "all": count(rows),
        "by_year": groups("year"),
        "by_year_and_output": groups("year", "kind", "output"),
    }


# ---------------------------------------------------------------- stamp and outputs


def _git(directory: Path, *arguments: str) -> str:
    done = subprocess.run(
        ["git", "-C", directory, *arguments], capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def stamp(binary: Path, root: Path = ROOT) -> dict:
    """Say which rules, engine and corpus release produced the results."""
    if _git(root, "status", "--porcelain", "--", "il"):
        raise SystemExit("il/ has uncommitted changes, so no commit names these rules")
    engine_root = Path(_git(binary.parent, "rev-parse", "--show-toplevel"))
    if _git(engine_root, "status", "--porcelain", "--untracked-files=no"):
        raise SystemExit(f"{engine_root} has uncommitted changes, so no commit names this engine")
    engine_commit = _git(engine_root, "rev-parse", "HEAD")
    toolchain = tomllib.loads((root / ".axiom/toolchain.toml").read_text())["toolchain"]
    pins = tomllib.loads((root / ".axiom/workflow-toolchain.toml").read_text())
    pinned = pins["workflow_toolchain"]["axiom_rules_engine_ref"]
    return {
        "scored_at_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rules_commit": _git(root, "log", "-1", "--format=%H", "--", "il"),
        "rules_commit_note": "The last commit that changed il/.",
        "engine_commit": engine_commit,
        "engine_commit_is_the_pin": engine_commit == pinned,
        "engine_binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "corpus_release": toolchain["axiom_corpus_release"],
        "corpus_release_content_sha256": toolchain["axiom_corpus_release_content_sha256"],
        "cases_sha256": hashlib.sha256(CASES.read_bytes()).hexdigest(),
    }


def render(board: dict) -> str:
    """The scoreboard as Markdown."""
    marks, summary = board["stamp"], board["summary"]
    total = summary["all"]
    lines = [
        "# Official cases scoreboard",
        "",
        (
            "`src/rulespec_il/official_cases.py` writes this page. Do not edit it by hand. "
            "[Official cases](official-cases.md) explains the terms and the misses."
        ),
        "",
        f"- Scored: {marks['scored_at_utc']}",
        f"- Rules: commit `{marks['rules_commit']}`, the last to change `il/`",
        f"- Engine: axiom-rules-engine commit `{marks['engine_commit']}`"
        + (" (the pinned commit)" if marks["engine_commit_is_the_pin"] else " (NOT the pin)"),
        f"- Corpus release: `{marks['corpus_release']}`",
        "",
        (
            f"The sources print {total['printed_outputs']} figures for {board['case_count']} cases. "
            f"{total['match']} match, {total['mismatch']} do not match and {total['not_covered']} "
            f"are not covered. Of the matches, {total['match_using_supplied_amounts']} use an amount "
            "given to the engine that the rules should derive. Of the misses, "
            f"{total['mismatch_unexplained']} are unexplained."
        ),
        "",
        "## By year",
        "",
        "| Year | Printed figures | Match | of which with supplied amounts | Mismatch | Not covered |",
        "|---|---|---|---|---|---|",
    ]
    cells = ("printed_outputs", "match", "match_using_supplied_amounts", "mismatch", "not_covered")

    def counts(entry: dict) -> str:
        return " | ".join(str(entry[cell]) for cell in cells)

    lines += [f"| {entry['year']} | {counts(entry)} |" for entry in summary["by_year"]]
    lines += [
        "", "## By year and output", "",
        ("| Year | Case type | Output | Printed figures | Match | of which with supplied amounts "
        "| Mismatch | Not covered |"),
        "|---|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    lines += [
        f"| {e['year']} | {_words(e['kind'])} | {_words(e['output'])} | {counts(e)} |"
        for e in summary["by_year_and_output"]
    ]
    lines += [
        "", "## Misses", "",
        "| Case | Output | Printed | Computed | Difference | Basis | Recorded cause |",
        "|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    lines += [
        f"| `{r['case']}` | {_words(r['output'])} | {r['printed']:,} | {r['computed']:,} "
        f"| {r['difference']:+,} | {r['unit']} a {r['basis']} "
        f"| {'`' + r['known_gap'] + '`' if r['known_gap'] else '**unexplained**'} |"
        for r in board["results"]
        if r["status"] == "mismatch"
    ]
    lines += ["", "## Not covered, by missing provision", "", "| Missing | Figures |", "|---|---|"]
    missing: dict[str, int] = {}
    for row in board["results"]:
        if row["status"] == "not_covered":
            missing[row["missing"]] = missing.get(row["missing"], 0) + 1
    lines += [f"| {text} | {number} |" for text, number in missing.items()]
    return "\n".join(lines) + "\n"


def _words(name: str) -> str:
    return name.replace("_", " ")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--engine", type=Path, required=True, help="axiom-rules-engine binary")
    binary = parser.parse_args().engine.resolve(strict=True)
    document = json.loads(CASES.read_text(encoding="utf-8"))
    marks = stamp(binary)
    with tempfile.TemporaryDirectory() as workdir:
        rows = score(document, Engine(binary, Path(workdir)))
    board = {
        "schema_version": 1,
        "jurisdiction": "il",
        "stamp": marks,
        "tolerance": {unit: _plain(value) for unit, value in TOLERANCE.items()},
        "case_count": len(document["cases"]),
        "summary": summarise(rows),
        "results": rows,
    }
    SCOREBOARD.write_text(json.dumps(board, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    SCOREBOARD_DOC.write_text(render(board), encoding="utf-8")
    print(json.dumps(board["summary"]["all"]))


if __name__ == "__main__":
    main()
