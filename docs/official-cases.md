# Official cases

This compares the encoded modules with figures that official sources print for 2025 and 2026.
It covers the figures listed and nothing more. The current results are in the
[scoreboard](official-cases-scoreboard.md).

## The files

- `data/oracles/official-cases.json` holds the cases. Each has the printed figures, the
  publisher, address, page, file digest and retrieval date.
- `src/rulespec_il/official_cases.py` runs the modules on the Axiom rules engine and writes the
  scoreboard.
- `data/oracles/official-cases-scoreboard.json` holds every result.

Each case separates three kinds of input:

- **Facts** come from the source.
- **Assumed** facts are ones the engine needs and the source does not state.
- **Supplied** amounts are ones the rules should derive and do not, such as the value of a credit
  point. The case names the provision that should produce each one.

## How to run it

Build `axiom-rules-engine` at the commit in `.axiom/workflow-toolchain.toml`, commit any change to
`il/`, then run:

```
python src/rulespec_il/official_cases.py --engine /path/to/axiom-rules-engine
```

The scoreboard names the engine commit used and says whether it is the pinned one.

Two tests score every case again on the real engine and compare the answers with the scoreboard.
They use `AXIOM_RULES_ENGINE_BIN`, or else `axiom-rules-engine` on `PATH`, where the shared CI
workflow puts it. Without an engine they are skipped. So a change to `il/` or to the engine pin that
alters an answer needs a new scoreboard in the same pull request.

## What the results mean

- **Match:** the engine's answer is within NIS 1 of the printed figure. Credit points and rates
  must be equal.
- **Mismatch:** the engine answers with something else.
- **Not covered:** no encoded rule gives the figure. The result names the missing provision. The
  scorer checks that the provision is still missing and stops if it has been added.

The scorer does no tax arithmetic. It changes units, and it adds the §121 tax and the §121ב
additional tax where a source prints them as one figure. It does not add up children for a family,
so a family total the modules do not produce is not covered.

A match that uses a supplied amount is weak evidence. It shows that the rules use the amount
correctly, not that they can find it. The one-child allowance is the clearest case: the
Institute's own amount goes in and comes out.

## Why figures miss

Every miss so far has one of three recorded causes. In the first two, the module holds the amount
printed in the law and not the amount in force in the year. In the third, the module follows the
law's text and the Institute appears to round one step.

The scorer lists each known miss with the figure the source prints and the exact answer its cause
produces. A miss on any other figure, or with either number changed, is reported as unexplained,
and a test then fails.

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

The published index and yearly rounding to a whole shekel give all six printed amounts. The law does
not state the rounding. We infer it from the printed amounts. See
`nii-section-1-update-rule-not-encoded` in [encoding gaps](ENCODING-GAPS.md).

**Fix:** a missing provision, then a re-encode. Ingest the Institute's rate table for each year and
encode the amounts, or re-encode §1 with its update rule. Then §68 should read them, and the
composed pipeline can stop taking them as inputs.

### Reduced-rate ceiling for 2026

National Insurance Law §334 raises 7,522 by the rise in the price index. The case supplies the two
published index levels, and the module gives 7,699.59. The Institute prints 7,703, which fits a rise
rounded to 2.4%. The scorer does not use the 2.4%, because it would build the Institute's rounding
into the input. See `nii-section-334-published-ceiling-uses-a-rounded-rise` in
[encoding gaps](ENCODING-GAPS.md).

**Fix:** find what sets the rounding before changing the encoding.

## Where official sources disagree

The Ministry of Finance wage sheet for April 2026 prints a full employee health rate of 5.16%. The
National Insurance Institute's circular prints 5.17%, and so does National Health Insurance Law §14.
The Institute's calculator fits 5.17%. The cases use 5.17%. They take income tax from the wage sheet,
and no contribution rate. The `not_used` list in the case file holds this and the other figures left
out.

## What to add for the figures not covered

The reserve-duty row stands for one case. The Tax Authority's table for 2026 and 2027 has 15 bands,
and the case file uses the top one. The other 14 are also not covered.

| Missing | In the pinned corpus release | Next step |
|---|---|---|
| Income Tax Ordinance §121 for 2025 | No, only the 2026 text | Ingest the earlier text, then encode it |
| Value of a credit point (§33א, §120א, §120ב) | The law, not the year's amount | Ingest the year's amounts, then encode |
| Employee health contribution (National Health Insurance Law §14) | Yes | Encode |
| Employee and employer deductions (National Insurance Law §342) | Yes | Re-encode the deferred parts |
| Single parent, ages 16 and 17, reserve duty (§40, §40ב, §39ב) | Yes | Encode |
| Three or more children, and the supplement for families on income support | Yes, and §68 is encoded | Change the composed pipeline |
