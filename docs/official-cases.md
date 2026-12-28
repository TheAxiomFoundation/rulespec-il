# Official cases

This compares the encoded modules with figures that official sources state for 2025 and 2026.
It covers the figures listed and nothing more. The current results are in the
[scoreboard](official-cases-scoreboard.md).

## The files

- `data/oracles/official-cases.json` holds the cases. Each has the figures, the publisher, source
  tier, address, page, file digest and retrieval date.
- `src/rulespec_il/official_cases.py` runs the modules on the Axiom rules engine and writes the
  scoreboard.
- `data/oracles/official-cases-scoreboard.json` holds every result.

A figure is stated in digits or in words. Nine are in words. Five are credit points, such as "half
a credit point". Four are zeros: Tax Authority directive 5/2025 says that a charge is not due and
prints no number. The case file gives the sense of each, and the scoreboard counts them apart.

Each case separates three kinds of input:

- **Facts** come from the source.
- **Assumed** facts are ones the engine needs and the source does not state.
- **Supplied** inputs are ones the rules should derive and do not. Some are amounts, such as the value
  of a credit point. Others are classifications: whether a tax year is a child's birth year or
  maturity year. The case names the provision that should produce each one.

The classifications come from Income Tax Ordinance §40(ב)(3), in the pinned corpus release. It
defines the birth year as the tax year in which the child was born, and the maturity year as the one
in which the child turned 18. No module encodes it, and §66 leaves the two facts to it. So the case
file applies the definition by hand to each of the 12 child cases.

## How to run it

Build `axiom-rules-engine` at the commit in `.axiom/workflow-toolchain.toml`, commit any change to
`il/`, then run:

```
python src/rulespec_il/official_cases.py --engine /path/to/axiom-rules-engine
```

The repository folder must be named `rulespec-il`, because the engine checks the name.

The scoreboard names the engine binary by its digest. It also gives the commit of the checkout that
holds the binary, and says whether that is the pinned one. The scorer does not prove that the binary
was built from that commit.

### When a module or the engine changes

The scoreboard is a dated report. It does not block a re-encode or an engine update, because no test
depends on what the modules answer today.

1. Land the re-encode, or the pin change, in its own pull request. The shared validator refuses a
   pin change that carries any other file, so the scoreboard cannot be in it.
2. `python src/rulespec_il/official_cases.py --check` then says that the scoreboard is out of date,
   and why. It compares the modules and the pinned engine commit. It needs no engine, so it does not
   look at the engine binary.
3. In a second pull request, score again with the pinned engine. Update `RECORDED_MISSES` and
   `docs/ENCODING-GAPS.md` for each miss that has gone, changed or appeared. If a provision listed as
   missing is now encoded, the scorer stops and names it. Give that figure a route first.

One test scores every case on the real engine and compares the answers with the scoreboard. It uses
`AXIOM_RULES_ENGINE_BIN`, or else `axiom-rules-engine` on `PATH`, where the shared CI workflow puts
it. It runs while the scoreboard names the modules and the pinned engine in the checkout. Between
steps 1 and 3 it is skipped.

## What the results mean

- **Match:** the engine's answer is within NIS 1 of the stated figure. Credit points, rates and
  figures stated in words, such as "no tax is due", must be equal.
- **Mismatch:** the engine answers with something else.
- **Not covered:** no encoded rule gives the figure. The result names the missing provision. The
  scorer checks that no module exists for the whole section and stops if one has been added. It does
  not look for a module of a single subsection.

The scorer does no tax arithmetic. It changes units, and it adds the §121 tax and the §121ב
additional tax where a source prints them as one figure. It does not add up children for a family,
so a family total the modules do not produce is not covered.

A match that uses a supplied amount is weak evidence. It shows that the rules use the amount
correctly, not that they can find it. The one-child allowance is the clearest case: the
Institute's own amount goes in and comes out.

All 24 matches on child credit points use a supplied classification. They show that §66 gives the
right points once it is told which year is the birth or maturity year. They do not show that the
rules can tell. The scoreboard lists every match that rests on a supplied input.

## Why figures miss

The cases test only what official sources print. Reading the modules against the law found other wrong
answers that no case here reaches. They are at the top of [encoding gaps](ENCODING-GAPS.md).

All but one of the misses have one of two recorded causes. In both, the module holds the amount
printed in the law and not the amount in force in the year. The other miss, the reduced-rate ceiling
for 2026, is unexplained.

The scorer lists each recorded miss with the stated figure and the unrounded answer of every rule
behind it. A miss with any other number is reported without an entry. A test then fails until
[encoding gaps](ENCODING-GAPS.md) has one. An entry may leave a miss unexplained, if it gives both
numbers.

### Additional tax threshold

Income Tax Ordinance §121ב prints 640,000. §120א and §120ב index it, and §120ב(ה)(1) holds the
2025 to 2027 amounts at their 1 January 2024 level. The Tax Authority's directive 5/2025 prints
the result, 721,560. The directive's own sums use that figure: 1,100,000 less 721,560 is the
378,440 it prints.

The gap affects the additional-tax examples for 2025 and the top pay level for 2026. That pay,
60,130 a month, is exactly 721,560 a year, so no additional tax is due.

**Fix:** a missing provision, then a re-encode. Ingest a Tax Authority notice of the year's amounts
as an `il/policy` scope and encode the threshold. Then re-encode §121ב to read it. Encoding
§120ב(א) and (ד) with the price index is the longer route.

### Child allowance basic amounts

National Insurance Law §1 prints 150, 188 and 140 and updates them each 1 January by the price
index, except in 2025. The module holds the printed amounts. The Institute pays 169 and 214 in
2025, and 173 and 219 in 2026. The supplement for families on income support is 70% of the third
amount, which the Institute prints as 158 for 2025 and 162 for 2026. The module reads 140, so it
gives 98 where the Institute prints 111 and 113.

The published index and yearly rounding to a whole shekel give all six printed amounts. §1 does not state
the rounding. The 1985 rounding regulations do: a sum used to set a benefit's rate, and the allowance for
each child, are rounded to whole shekels. That this covers the yearly basic amount is our reading. See
`nii-section-1-update-rule-not-encoded` and `nii-rounding-regulations-not-encoded` in
[encoding gaps](ENCODING-GAPS.md).

**Fix:** a missing provision, then a re-encode. Ingest the Institute's rate table for each year and
encode the amounts, or re-encode §1 with its update rule. Then §68 should read them, and the
composed pipeline can stop taking them as inputs.

### Reduced-rate ceiling for 2026: unexplained

National Insurance Law §334 raises 7,522 by the rise in the price index. The case supplies the two
published index levels, and the module gives 7,699.59. The Institute prints 7,703. We do not know why.

One hypothesis is that the Institute rounds the rise to one decimal first. By our calculation 7,522
raised by 2.4% gives 7,703. No source we found confirms it, so the scorer does not use it. See
`nii-section-334-ceiling-differs-from-the-published-figure` in [encoding gaps](ENCODING-GAPS.md).

**Fix:** find what sets the published amount before changing the encoding.

## Where official sources disagree

The Ministry of Finance wage sheet for April 2026 prints a full employee health rate of 5.16%. The
National Insurance Institute's circular prints 5.17%, and so does the current text of National Health
Insurance Law §14.
The Institute's calculator fits 5.17%. The cases use 5.17%. They take income tax from the wage sheet,
and no contribution rate. The `not_used` list in the case file holds this and the other figures left
out.

## The health rate for January 2025

The Institute's circular for January 2025 prints a full employee health rate of 5.16%. The one from
February 2025 prints 5.17%. The text of §14 in the pinned corpus release says 5.17%. It gives 5.16%
for January only in an editorial note, and from `il-rulespec-2026-12-25` on also in the note on the row's
start date (`effective_basis`). Neither is law here. So encoding §14 from
the release would be wrong for January 2025. That month needs the provision that set 5.16%, ingested
from the gazette with its dates.

## What to add for the figures not covered

The reserve-duty row stands for one case. The Tax Authority's table for 2026 and 2027 has 15 bands,
and the case file uses the top one. The other 14 are also not covered.

| Missing | In the pinned corpus release | Next step |
|---|---|---|
| Income Tax Ordinance §121 for 2025 | From `il-rulespec-2026-12-25` on, except the top of the 35% band | Ingest a source for that amount, then encode the section |
| Value of a credit point (§33א, §120א, §120ב) | The law, not the year's amount | Ingest the year's amounts, then encode |
| Employee health contribution (National Health Insurance Law §14), from February 2025 | Yes | Encode |
| The same for January 2025, full rate | No, only in notes | Ingest the provision that set 5.16%, then encode it |
| Employee and employer deductions (National Insurance Law §342) | Yes | Re-encode the deferred parts |
| Single parent, ages 16 and 17, reserve duty (§40, §40ב, §39ב) | Yes | Encode |
| Three or more children, and the supplement for families on income support | Yes, and §68 is encoded | Change the composed pipeline |
