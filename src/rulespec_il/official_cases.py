"""Score the encoded rules against cases that official publishers state.

The cases are in ``data/oracles/official-cases.json``. For every figure this module does one
of two things:

* it asks the Axiom rules engine for the matching rule and compares the answer; or
* it reports "not covered" and names the provision that is missing, after checking that
  the provision really is missing from the encoded modules.

There is no tax or benefit logic here. The only arithmetic on engine answers is a change
of unit (a year's tax to a month, a rate to a percentage) and one sum of two engine
answers that a source prints as one figure. Both are written into each result row.

    python src/rulespec_il/official_cases.py --engine /path/to/axiom-rules-engine
    python src/rulespec_il/official_cases.py --check
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import tempfile
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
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
            raise RuntimeError(f"the engine refused {module}: {done.stderr.strip()}")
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
    """Which rule answers a figure, and what the engine is given.

    ``inputs`` returns one set of inputs, or several when the source states one figure for
    several situations; every set must then reproduce the figure. ``supplied`` names the
    supplied amounts and classifications the answer depends on.
    """

    module: str
    outputs: tuple[str, ...]
    inputs: Callable[[dict], list[dict]]
    supplied: tuple[str, ...] = ()
    per_year_to_month: bool = False
    rate_to_percent: bool = False


@dataclass(frozen=True)
class Gap:
    """A figure no encoded rule computes, with checks that this is still so."""

    missing: str
    not_modules: tuple[str, ...] = ()
    deferred: tuple[str, ...] = ()
    not_inputs: tuple[tuple[str, str], ...] = ()
    no_version: tuple[str, ...] = ()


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
        first = [
            min(str(version["effective_from"]) for version in rule["versions"])
            for rule in _module_yaml(module, root)["rules"]
            if rule["name"] == rule_name
        ]
        if not first or first[0] <= case["period"]["start"]:
            raise StaleGap(f"{case['id']}: {output} is gone, or has a version from {first}")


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
    ages = case["facts"]["child_ages_in_tax_year"]
    return [{"child_age_attained_in_tax_year": age} | _supplied(case) for age in ages]


def _pipeline_child_points(woman: bool) -> Callable[[dict], list[dict]]:
    def inputs(case: dict) -> list[dict]:
        classified = {
            name.replace("child_", "child_1_", 1): value for name, value in _supplied(case).items()
        }
        return [
            {"taxpayer_is_a_woman": woman, "number_of_children": 1, "child_1_age_years": age}
            | classified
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
    """The source states one amount for either benefit, so each has to give it alone."""
    assert case["facts"]["receives_income_support_or_maintenance"]
    return [{
        "parent_is_entitled_to_child_allowance_for_current_child":
            _assumed(case)["parent_entitled_to_child_allowance"],
        "parent_receives_income_support_benefit": income_support,
        "parent_receives_monthly_maintenance_payment": maintenance,
        "parent_child_count": 3,
        "child_position_in_parent_child_count": 3,
    } for income_support, maintenance in ((True, False), (False, True), (True, True))]  # fmt: skip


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


def _only(*names: str) -> Callable[[dict], list[dict]]:
    return lambda case: [{name: _supplied(case)[name] for name in names}]


def _nothing(case: dict) -> list[dict]:
    return [{}]


def _resident(case: dict) -> list[dict]:
    return [{"individual_is_israeli_resident_in_tax_year": case["facts"]["israeli_resident"]}]


SCHEDULE_2025 = (
    "Income Tax Ordinance §121 as it stood in 2025 (20% band to 193,800, 31% band to 269,280). "
    "This repository encodes only the text in force from 1 January 2026."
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

CLASSIFICATIONS = ("child_is_in_birth_year", "child_is_in_maturity_year")
CHILD_AMOUNTS = (
    "current_basic_amount_first_and_fifth_plus_ils",
    "current_basic_amount_second_third_fourth_ils",
)
INDEX_LEVELS = (
    "price_index_last_published_before_january_first",
    "price_index_last_published_before_previous_january_first",
)
CONTRIBUTION_AMOUNT = "basic_amount_under_section_1_definition_paragraph_3"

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


_schedule_2025 = Gap(SCHEDULE_2025, no_version=_before_credits[:1])
_ceiling_2025 = Gap(
    "The rule for the reduced-rate ceiling in 2025, when the source defines it as 60% of a frozen "
    "average wage. National Insurance Law §334 is encoded from 2026.",
    no_version=(f"il:{NII}/section-334#reduced_collection_bracket",),
)


def _from_2026(route: Route, before: Gap) -> Callable[[dict], Route | Gap]:
    return lambda case: route if case["year"] >= 2026 else before


def _surtax(rule: str) -> Route:
    return Route(f"{ITO}/section-121b", (f"il:{ITO}/section-121b#{rule}",), _additional_tax)


def _rate(rule: str) -> Route:
    module = f"{NII}/schedule-j/sign-1"
    return Route(module, (f"il:{module}#{rule}",), _nothing, rate_to_percent=True)


def _points(
    section: str, rule: str, inputs: Callable[[dict], list[dict]], supplied: tuple[str, ...] = ()
) -> Route:
    return Route(f"{ITO}/{section}", (f"il:{ITO}/{section}#{rule}",), inputs, supplied)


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
        no_version=_before_credits[:1],
    )


def _family_total(case: dict) -> Route | Gap:
    if case["facts"]["receives_subsistence_benefit"]:
        return _family_supplement
    if case["facts"]["children_under_18"] > 2:
        return _two_children
    return Route(PIPELINE, (f"il:{PIPELINE}#monthly_child_allowance_ils",), _family, CHILD_AMOUNTS)


def _child_table(woman: bool) -> Callable[[dict], Route]:
    def route(case: dict) -> Route:
        if case["year"] >= 2026:
            rule = "child_1_credit_points_under_section_66_schedule"
            inputs = _pipeline_child_points(woman)
            return Route(PIPELINE, (f"il:{PIPELINE}#{rule}",), inputs, CLASSIFICATIONS)
        rule = (
            "woman_child_credit_points_before_birth_year_election"
            if woman
            else "man_credit_points_in_respect_of_child"
        )
        supplied = (*CLASSIFICATIONS, "child_is_before_maturity_year")
        return _points("section-66", rule, _child_points, supplied)

    return route


# (kind of case, output) -> a route, a gap, or a function of the case that picks one.
ROUTES: dict[tuple[str, str], Route | Gap | Callable[[dict], Route | Gap]] = {
    ("annual_income_tax_table", "income_tax_before_credits_income_from_work"): _from_2026(
        Route(f"{ITO}/section-121", _before_credits[:1], _tax_schedule(True)), _schedule_2025
    ),
    ("annual_income_tax_table", "income_tax_before_credits_other_income"): _from_2026(
        Route(f"{ITO}/section-121", _before_credits[:1], _tax_schedule(False)), _schedule_2025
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
    ("additional_tax_example", "capital_income_above_threshold"): _surtax(
        "capital_source_taxable_income_excess_over_additional_tax_threshold"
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
        ("credit_point_value_for_tax_year_ils",), per_year_to_month=True,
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
        _only(CONTRIBUTION_AMOUNT), (CONTRIBUTION_AMOUNT,),
    ),
    ("contribution_bounds", "reduced_rate_ceiling"): _from_2026(
        Route(
            f"{NII}/section-334", (f"il:{NII}/section-334#reduced_collection_bracket",),
            _only(*INDEX_LEVELS), INDEX_LEVELS,
        ),
        _ceiling_2025,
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

# Misses with an entry in docs/ENCODING-GAPS.md. Each holds the figure the source states, in its own
# unit, and then the unrounded answer of every rule the figure needs, in the engine's unit. Where the
# figure is scored on several sets of inputs that give different answers, a tuple of answers for each
# set, in order, takes the place of the numbers. A miss with any other number has some other cause, so
# the scorer reports it without an entry.
THRESHOLD_GAP = "additional-tax-threshold-is-the-statute-s-nominal-figure"
UPDATE_GAP = "nii-section-1-update-rule-not-encoded"
CEILING_GAP = "nii-section-334-ceiling-differs-from-the-published-figure"
# Entries that record both numbers and no established cause.
UNEXPLAINED = frozenset({CEILING_GAP})


def _allowances(first: str, second: str) -> dict[str, tuple[str, str]]:
    """The seven printed amounts by order of birth, each with the module's answer."""
    return {
        f"allowance_child_{name}": (second, "188") if name in ("2", "3", "4") else (first, "150")
        for name in ("1", "2", "3", "4", "5", "6", "7_and_later")
    }


def _decimals(numbers: tuple) -> tuple:
    return tuple(_decimals(n) if isinstance(n, tuple) else Decimal(n) for n in numbers)


# gap, case, {output: (stated figure, engine answers)}
RECORDED_MISSES: dict[tuple[str, str], tuple[str, tuple]] = {
    (case, output): (gap, _decimals(numbers))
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
            "capital_income_above_threshold": ("378440", "460000"),
            "additional_tax_2_percent": ("7569", "9200"),
            "additional_tax_total": ("30922", "35000"),
        }),
        # Section 121 for the year, which is right, and section 121b, which is not.
        (THRESHOLD_GAP, "il-2026-monthly-60130", {
            "income_tax_before_credits": ("18680", "224163.6", "2446.8"),
        }),
        (UPDATE_GAP, "child-allowance-by-order-2025", _allowances("169", "214")),
        (UPDATE_GAP, "child-allowance-by-order-2026", _allowances("173", "219")),
        (UPDATE_GAP, "child-allowance-supplement-2025", {
            "supplement_family_with_three_children": ("111", "98"),
        }),
        (UPDATE_GAP, "child-allowance-supplement-2026", {
            "supplement_family_with_three_children": ("113", "98"),
        }),
        (CEILING_GAP, "ni-bounds-2026", {
            "reduced_rate_ceiling": ("7703", "7699.5939424395499758181660221"),
        }),
    )
    for output, numbers in figures.items()
}  # fmt: skip


def recorded_gap(case_id: str, figure: dict, answers: list[dict[str, Decimal]]) -> str | None:
    """The entry behind a miss, if it accounts for this figure and for every engine answer."""
    if (case_id, figure["output"]) not in RECORDED_MISSES:
        return None
    gap, (stated, *numbers) = RECORDED_MISSES[case_id, figure["output"]]
    if not isinstance(numbers[0], tuple):
        numbers = [tuple(numbers)] * len(answers)
    found = [tuple(each.values()) for each in answers]
    return gap if stated == Decimal(str(figure["value"])) and found == numbers else None


# -------------------------------------------------------------------------- scoring


def compare(figure: dict, computed: Decimal) -> dict:
    """Compare one engine answer, already in the source's unit, with the source's figure.

    A figure in words, such as "no tax is due", was not rounded, so the answer must equal it.
    """
    difference = computed - Decimal(str(figure["value"]))
    tolerance = 0 if figure["stated_in"] == "words" else TOLERANCE[figure["unit"]]
    return {
        "status": "match" if abs(difference) <= tolerance else "mismatch",
        "computed": _plain(computed),
        "difference": _plain(difference),
    }


def _plain(value: Decimal) -> float | int:
    value = value.quantize(Decimal("0.0001"))
    return int(value) if value == value.to_integral_value() else float(value)


def find_target(case: dict, figure: dict) -> Route | Gap:
    target = ROUTES[case["kind"], figure["output"]]
    return target if isinstance(target, (Route, Gap)) else target(case)


def score_figure(case: dict, figure: dict, engine, root: Path = ROOT) -> dict:
    row = {
        "case": case["id"], "year": case["year"], "kind": case["kind"],
        "output": figure["output"], "stated": figure["value"], "stated_in": figure["stated_in"],
        "unit": figure["unit"], "basis": figure["basis"],
    }  # fmt: skip
    target = find_target(case, figure)
    if isinstance(target, Gap):
        check_gap(target, case, root)
        return row | {"status": "not_covered", "missing": target.missing}

    def in_the_source_unit(answers: dict[str, Decimal]) -> Decimal:
        value = sum(answers.values(), Decimal(0))
        value = value / 12 if target.per_year_to_month else value
        return value * 100 if target.rate_to_percent else value

    # One answer for each set of inputs. The one farthest from the figure decides.
    answers = [
        engine.run(target.module, inputs, target.outputs, case["period"])
        for inputs in target.inputs(case)
    ]
    stated = Decimal(str(figure["value"]))
    row |= compare(figure, max(map(in_the_source_unit, answers), key=lambda v: abs(v - stated)))
    row["answers"] = [
        {rule: format(value, "f") for rule, value in each.items()}
        for number, each in enumerate(answers)
        if each not in answers[:number]
    ]
    row["conversion"] = ", ".join(
        text for used, text in (
            (len(target.outputs) > 1, "sum of the two rules"),
            (target.per_year_to_month, "year to month"),
            (target.rate_to_percent, "rate to percent"),
        ) if used
    ) or None  # fmt: skip
    row["supplied"] = {name: _supplied(case)[name] for name in target.supplied}
    if row["status"] == "mismatch":
        row["gap"] = recorded_gap(case["id"], figure, answers)
        row["explained"] = row["gap"] is not None and row["gap"] not in UNEXPLAINED
    return row


def score(document: dict, engine, root: Path = ROOT) -> list[dict]:
    return [
        score_figure(case, figure, engine, root)
        for case in document["cases"]
        for figure in case["figures"]
    ]


def summarise(rows: list[dict]) -> dict:
    def supplied(row: dict, classification: bool) -> bool:
        return any(isinstance(value, bool) == classification for value in row["supplied"].values())

    def count(subset: list[dict]) -> dict:
        def number(status: str, also: Callable[[dict], bool] = lambda row: True) -> int:
            return sum(row["status"] == status and also(row) for row in subset)

        def in_words(row: dict) -> bool:
            return row["stated_in"] == "words"

        return {
            "figures": len(subset),
            "stated_in_words": sum(map(in_words, subset)),
            "match": number("match"),
            "match_stated_in_words": number("match", in_words),
            "match_using_supplied_amounts": number("match", lambda r: supplied(r, False)),
            "match_using_supplied_classifications": number("match", lambda r: supplied(r, True)),
            "mismatch": number("mismatch"),
            "mismatch_stated_in_words": number("mismatch", in_words),
            "mismatch_unexplained": number("mismatch", lambda row: not row["explained"]),
            "not_covered": number("not_covered"),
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


def rules_digest(root: Path = ROOT) -> str:
    """One digest for the content of every module, so any re-encode changes it."""
    digest = hashlib.sha256()
    for path in sorted((root / "il").rglob("*.yaml")):
        if not path.name.endswith(".test.yaml"):
            content = hashlib.sha256(path.read_bytes()).hexdigest()
            digest.update(f"{path.relative_to(root).as_posix()} {content}\n".encode())
    return digest.hexdigest()


def pinned_engine(root: Path = ROOT) -> str:
    pins = tomllib.loads((root / ".axiom/workflow-toolchain.toml").read_text())
    return pins["workflow_toolchain"]["axiom_rules_engine_ref"]


def out_of_date(marks: dict, root: Path = ROOT) -> list[str]:
    """What has changed since the scoreboard with this stamp was written."""
    reasons = []
    if marks["rules_sha256"] != rules_digest(root):
        reasons.append("the modules under il/ are not the ones scored")
    if marks["engine_checkout_commit"] != pinned_engine(root):
        reasons.append("the pinned engine is not the one used")
    return reasons


def stamp(binary: Path, root: Path = ROOT) -> dict:
    """Say which rules, engine and corpus release produced the results."""
    if _git(root, "status", "--porcelain", "--", "il"):
        raise SystemExit("il/ has uncommitted changes, so no commit names these rules")
    toolchain = tomllib.loads((root / ".axiom/toolchain.toml").read_text())["toolchain"]
    engine_commit = _git(binary.parent, "rev-parse", "HEAD")
    return {
        "scored_at_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rules_commit": _git(root, "log", "-1", "--format=%H", "--", "il"),
        "rules_sha256": rules_digest(root),
        "engine_checkout_commit": engine_commit,
        "engine_checkout_is_the_pin": engine_commit == pinned_engine(root),
        "engine_binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "corpus_release": toolchain["axiom_corpus_release"],
        "corpus_release_content_sha256": toolchain["axiom_corpus_release_content_sha256"],
        "cases_sha256": hashlib.sha256(CASES.read_bytes()).hexdigest(),
    }


def _table(headings: list[str], rows: Iterable[Iterable]) -> list[str]:
    lines = [headings, ["---"] * len(headings), *rows]
    return ["| " + " | ".join(str(cell) for cell in line) + " |" for line in lines]


def render(board: dict) -> str:
    """The scoreboard as Markdown."""
    marks, summary, rows = board["stamp"], board["summary"], board["results"]
    total = summary["all"]
    matches = [row for row in rows if row["status"] == "match" and row["supplied"]]
    missing = Counter(row["missing"] for row in rows if row["status"] == "not_covered")
    short = {
        "figures": "Figures", "stated_in_words": "of which in words", "match": "Match",
        "match_using_supplied_amounts": "with supplied amounts",
        "match_using_supplied_classifications": "with supplied classifications",
        "mismatch": "Mismatch", "mismatch_unexplained": "of which unexplained",
        "not_covered": "Not covered",
    }  # fmt: skip
    brief = ("figures", "match", "mismatch", "not_covered")

    def cause(row: dict) -> str:
        if not row["gap"]:
            return "**unexplained, no entry**"
        return f"`{row['gap']}`" + ("" if row["explained"] else " (**unexplained**)")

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
        f"- Engine: a binary with SHA-256 `{marks['engine_binary_sha256']}`",
        f"- Engine source: the checkout that holds the binary is at `{marks['engine_checkout_commit']}`"
        + (", the pinned commit" if marks["engine_checkout_is_the_pin"] else ", NOT the pin")
        + ". The scorer does not prove that the binary was built from it.",
        f"- Corpus release: `{marks['corpus_release']}`",
        "",
        (
            "These results hold for the rules and engine named here. "
            "`python src/rulespec_il/official_cases.py --check` says if the modules or the pinned "
            "engine commit have changed since. It does not look at the engine binary."
        ),
        "",
        (
            f"The sources state {total['figures']} figures for {board['case_count']} cases: "
            f"{total['figures'] - total['stated_in_words']} in digits and "
            f"{total['stated_in_words']} in words. {total['match']} match, {total['mismatch']} do "
            f"not match and {total['not_covered']} are not covered. The figures in words are "
            f"{total['match_stated_in_words']} of the matches and "
            f"{total['mismatch_stated_in_words']} of the misses. Of the matches, "
            f"{total['match_using_supplied_amounts']} use an amount given to the engine that the "
            f"rules should derive, and {total['match_using_supplied_classifications']} use a "
            f"classification given to it. Unexplained misses: {total['mismatch_unexplained']}."
        ),
        "",
        "## By year",
        "",
        *_table(
            ["Year", *short.values()],
            ([entry["year"], *(entry[key] for key in short)] for entry in summary["by_year"]),
        ),
        "",
        "## By year and output",
        "",
        *_table(
            ["Year", "Case type", "Output", *(short[key] for key in brief)],
            (
                [e["year"], _words(e["kind"]), _words(e["output"]), *(e[key] for key in brief)]
                for e in summary["by_year_and_output"]
            ),
        ),
        "",
        "## Misses",
        "",
        *_table(
            ["Case", "Output", "Stated", "Computed", "Difference", "Basis", "Recorded entry"],
            (
                [
                    f"`{r['case']}`", _words(r["output"]),
                    f"{r['stated']:,}" + (" (in words)" if r["stated_in"] == "words" else ""),
                    f"{r['computed']:,}", f"{r['difference']:+,}", f"{r['unit']} a {r['basis']}",
                    cause(r),
                ]
                for r in rows
                if r["status"] == "mismatch"
            ),
        ),
        "",
        "## Matches that rest on a supplied input",
        "",
        *_table(
            ["Case", "Output", "Supplied"],
            (
                [f"`{r['case']}`", _words(r["output"]),
                 ", ".join(f"{_words(name)}: {_shown(v)}" for name, v in r["supplied"].items())]
                for r in matches
            ),
        ),
        "",
        "## Not covered, by missing provision",
        "",
        *_table(["Missing", "Figures"], missing.items()),
    ]  # fmt: skip
    return "\n".join(lines) + "\n"


def _shown(value) -> str:
    return {True: "yes", False: "no"}[value] if isinstance(value, bool) else f"{value:,}"


def _words(name: str) -> str:
    return name.replace("_", " ")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--engine", type=Path, help="score with this axiom-rules-engine binary")
    action.add_argument("--check", action="store_true", help="say if the scoreboard is out of date")
    arguments = parser.parse_args()
    if arguments.check:
        reasons = out_of_date(json.loads(SCOREBOARD.read_text(encoding="utf-8"))["stamp"])
        print("out of date: " + "; ".join(reasons) if reasons else "up to date")
        raise SystemExit(bool(reasons))

    binary = arguments.engine.resolve(strict=True)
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
