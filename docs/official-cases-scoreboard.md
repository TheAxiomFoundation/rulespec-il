# Official cases scoreboard

`src/rulespec_il/official_cases.py` writes this page. Do not edit it by hand. [Official cases](official-cases.md) explains the terms and the misses.

- Scored: 2026-12-24T03:20:13Z
- Rules: commit `dfb188b20c0013d38ba6fc2d6c890a87f59499db`, the last to change `il/`
- Engine: a binary with SHA-256 `db64f65ee4a064081701b7c9a3bd0bb8707643bb31061fbb65d24cecf7141903`
- Engine source: the checkout that holds the binary is at `363c6a6c56f7ad130996b63f7a09cfd4c3d9b021`, the pinned commit. The scorer does not prove that the binary was built from it.
- Corpus release: `il-rulespec-2026-09-29`

These results hold for the rules and engine named here. `python src/rulespec_il/official_cases.py --check` says if the modules or the pinned engine commit have changed since. It does not look at the engine binary.

The sources state 178 figures for 86 cases: 169 in digits and 9 in words. 56 match, 28 do not match and 94 are not covered. The figures in words are 4 of the matches and 3 of the misses. Of the matches, 6 use an amount given to the engine that the rules should derive, and 24 use a classification given to it. Unexplained misses: 1.

## By year

| Year | Figures | of which in words | Match | with supplied amounts | with supplied classifications | Mismatch | of which unexplained | Not covered |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025 | 100 | 8 | 21 | 1 | 12 | 18 | 0 | 61 |
| 2026 | 78 | 1 | 35 | 5 | 12 | 10 | 1 | 33 |

## By year and output

| Year | Case type | Output | Figures | Match | Mismatch | Not covered |
| --- | --- | --- | --- | --- | --- | --- |
| 2025 | annual income tax table | income tax before credits income from work | 12 | 0 | 0 | 12 |
| 2025 | annual income tax table | income tax before credits other income | 12 | 0 | 0 | 12 |
| 2025 | income tax threshold | monthly income below which income tax is zero | 10 | 0 | 0 | 10 |
| 2025 | basic credit points | resident points | 1 | 1 | 0 | 0 |
| 2025 | basic credit points | travel points | 1 | 1 | 0 | 0 |
| 2025 | basic credit points | woman points | 1 | 1 | 0 | 0 |
| 2025 | basic credit points | single parent points | 1 | 0 | 0 | 1 |
| 2025 | basic credit points | youth 16 17 points | 1 | 0 | 0 | 1 |
| 2025 | basic credit points | credit point value | 1 | 0 | 0 | 1 |
| 2025 | basic credit points | travel points value | 1 | 0 | 0 | 1 |
| 2025 | basic credit points | woman points value | 1 | 0 | 0 | 1 |
| 2025 | child credit points | married man points | 6 | 6 | 0 | 0 |
| 2025 | child credit points | married woman points | 6 | 6 | 0 | 0 |
| 2025 | additional tax example | additional tax 3 percent | 3 | 0 | 3 | 0 |
| 2025 | additional tax example | additional tax 2 percent | 3 | 1 | 2 | 0 |
| 2025 | additional tax example | additional tax total | 3 | 0 | 3 | 0 |
| 2025 | additional tax example | income above threshold | 1 | 0 | 1 | 0 |
| 2025 | additional tax example | capital income above threshold | 1 | 0 | 1 | 0 |
| 2025 | employee contributions | employee national insurance and health contributions | 8 | 0 | 0 | 8 |
| 2025 | contribution rates | employee national insurance reduced rate | 2 | 2 | 0 | 0 |
| 2025 | contribution rates | employee health reduced rate | 2 | 0 | 0 | 2 |
| 2025 | contribution rates | employee total reduced rate | 2 | 0 | 0 | 2 |
| 2025 | contribution rates | employee national insurance full rate | 2 | 2 | 0 | 0 |
| 2025 | contribution rates | employee health full rate | 2 | 0 | 0 | 2 |
| 2025 | contribution rates | employee total full rate | 2 | 0 | 0 | 2 |
| 2025 | contribution rates | employer national insurance reduced rate | 2 | 0 | 0 | 2 |
| 2025 | contribution rates | employer national insurance full rate | 2 | 0 | 0 | 2 |
| 2025 | contribution bounds | maximum income for contributions | 1 | 1 | 0 | 0 |
| 2025 | contribution bounds | reduced rate ceiling | 1 | 0 | 0 | 1 |
| 2025 | child allowance by order | allowance child 1 | 1 | 0 | 1 | 0 |
| 2025 | child allowance by order | allowance child 2 | 1 | 0 | 1 | 0 |
| 2025 | child allowance by order | allowance child 3 | 1 | 0 | 1 | 0 |
| 2025 | child allowance by order | allowance child 4 | 1 | 0 | 1 | 0 |
| 2025 | child allowance by order | allowance child 5 | 1 | 0 | 1 | 0 |
| 2025 | child allowance by order | allowance child 6 | 1 | 0 | 1 | 0 |
| 2025 | child allowance by order | allowance child 7 and later | 1 | 0 | 1 | 0 |
| 2025 | child allowance supplement | supplement family with three children | 1 | 0 | 1 | 0 |
| 2025 | child allowance supplement | supplement family with four or more children | 1 | 0 | 0 | 1 |
| 2026 | child credit points | married man points | 6 | 6 | 0 | 0 |
| 2026 | child credit points | married woman points | 6 | 6 | 0 | 0 |
| 2026 | child credit points | married man points value | 6 | 0 | 0 | 6 |
| 2026 | child credit points | married woman points value | 6 | 0 | 0 | 6 |
| 2026 | monthly income tax | income tax before credits | 13 | 12 | 1 | 0 |
| 2026 | monthly income tax with credits | income tax before credits | 2 | 2 | 0 | 0 |
| 2026 | monthly income tax with credits | basic credit points | 1 | 1 | 0 | 0 |
| 2026 | monthly income tax with credits | income tax after credits | 2 | 2 | 0 | 0 |
| 2026 | monthly income tax with credits | woman points | 1 | 1 | 0 | 0 |
| 2026 | reserve duty credit points | reserve duty points | 1 | 0 | 0 | 1 |
| 2026 | employee contributions | employee national insurance and health contributions | 7 | 0 | 0 | 7 |
| 2026 | contribution rates | employee national insurance reduced rate | 1 | 1 | 0 | 0 |
| 2026 | contribution rates | employee health reduced rate | 1 | 0 | 0 | 1 |
| 2026 | contribution rates | employee total reduced rate | 1 | 0 | 0 | 1 |
| 2026 | contribution rates | employee national insurance full rate | 1 | 1 | 0 | 0 |
| 2026 | contribution rates | employee health full rate | 1 | 0 | 0 | 1 |
| 2026 | contribution rates | employee total full rate | 1 | 0 | 0 | 1 |
| 2026 | contribution rates | employer national insurance reduced rate | 1 | 0 | 0 | 1 |
| 2026 | contribution rates | employer national insurance full rate | 1 | 0 | 0 | 1 |
| 2026 | contribution bounds | maximum income for contributions | 1 | 1 | 0 | 0 |
| 2026 | contribution bounds | reduced rate ceiling | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 1 | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 2 | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 3 | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 4 | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 5 | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 6 | 1 | 0 | 1 | 0 |
| 2026 | child allowance by order | allowance child 7 and later | 1 | 0 | 1 | 0 |
| 2026 | child allowance supplement | supplement family with three children | 1 | 0 | 1 | 0 |
| 2026 | child allowance supplement | supplement family with four or more children | 1 | 0 | 0 | 1 |
| 2026 | child allowance family total | family child allowance | 8 | 2 | 0 | 6 |

## Misses

| Case | Output | Stated | Computed | Difference | Basis | Recorded entry |
| --- | --- | --- | --- | --- | --- | --- |
| `il-2025-surtax-example-3.1` | additional tax 3 percent | 0 (in words) | 1,800 | +1,800 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.1` | additional tax total | 0 (in words) | 1,800 | +1,800 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.2` | income above threshold | 378,440 | 460,000 | +81,560 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.2` | additional tax 3 percent | 11,353 | 13,800 | +2,447 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.2` | additional tax 2 percent | 0 (in words) | 1,200 | +1,200 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.2` | additional tax total | 11,353 | 15,000 | +3,647 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.3` | additional tax 3 percent | 23,353 | 25,800 | +2,447 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.3` | capital income above threshold | 378,440 | 460,000 | +81,560 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.3` | additional tax 2 percent | 7,569 | 9,200 | +1,631 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `il-2025-surtax-example-3.3` | additional tax total | 30,922 | 35,000 | +4,078 | ILS a year | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `child-allowance-by-order-2025` | allowance child 1 | 169 | 150 | -19 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2025` | allowance child 2 | 214 | 188 | -26 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2025` | allowance child 3 | 214 | 188 | -26 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2025` | allowance child 4 | 214 | 188 | -26 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2025` | allowance child 5 | 169 | 150 | -19 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2025` | allowance child 6 | 169 | 150 | -19 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2025` | allowance child 7 and later | 169 | 150 | -19 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-supplement-2025` | supplement family with three children | 111 | 98 | -13 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `il-2026-monthly-60130` | income tax before credits | 18,680 | 18,884.2 | +204.2 | ILS a month | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| `ni-bounds-2026` | reduced rate ceiling | 7,703 | 7,699.5939 | -3.4061 | ILS a month | `nii-section-334-ceiling-differs-from-the-published-figure` (**unexplained**) |
| `child-allowance-by-order-2026` | allowance child 1 | 173 | 150 | -23 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2026` | allowance child 2 | 219 | 188 | -31 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2026` | allowance child 3 | 219 | 188 | -31 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2026` | allowance child 4 | 219 | 188 | -31 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2026` | allowance child 5 | 173 | 150 | -23 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2026` | allowance child 6 | 173 | 150 | -23 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-by-order-2026` | allowance child 7 and later | 173 | 150 | -23 | ILS a month | `nii-section-1-update-rule-not-encoded` |
| `child-allowance-supplement-2026` | supplement family with three children | 113 | 98 | -15 | ILS a month | `nii-section-1-update-rule-not-encoded` |

## Matches that rest on a supplied input

| Case | Output | Supplied |
| --- | --- | --- |
| `il-2025-child-credit-points-birth-year` | married man points | child is in birth year: yes, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-birth-year` | married woman points | child is in birth year: yes, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-1-2` | married man points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-1-2` | married woman points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-3` | married man points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-3` | married woman points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-4-5` | married man points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-4-5` | married woman points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-6-17` | married man points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-6-17` | married woman points | child is in birth year: no, child is in maturity year: no, child is before maturity year: yes |
| `il-2025-child-credit-points-age-18` | married man points | child is in birth year: no, child is in maturity year: yes, child is before maturity year: no |
| `il-2025-child-credit-points-age-18` | married woman points | child is in birth year: no, child is in maturity year: yes, child is before maturity year: no |
| `ni-bounds-2025` | maximum income for contributions | basic amount under section 1 definition paragraph 3: 10,139 |
| `il-2026-child-credit-points-birth-year` | married man points | child is in birth year: yes, child is in maturity year: no |
| `il-2026-child-credit-points-birth-year` | married woman points | child is in birth year: yes, child is in maturity year: no |
| `il-2026-child-credit-points-age-1-2` | married man points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-1-2` | married woman points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-3` | married man points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-3` | married woman points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-4-5` | married man points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-4-5` | married woman points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-6-17` | married man points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-6-17` | married woman points | child is in birth year: no, child is in maturity year: no |
| `il-2026-child-credit-points-age-18` | married man points | child is in birth year: no, child is in maturity year: yes |
| `il-2026-child-credit-points-age-18` | married woman points | child is in birth year: no, child is in maturity year: yes |
| `il-2026-example-8000-man` | income tax after credits | credit point value for tax year ils: 2,904 |
| `il-2026-example-8000-woman` | income tax after credits | credit point value for tax year ils: 2,904 |
| `ni-bounds-2026` | maximum income for contributions | basic amount under section 1 definition paragraph 3: 10,382 |
| `child-allowance-calculator-2026-n1` | family child allowance | current basic amount first and fifth plus ils: 173, current basic amount second third fourth ils: 219 |
| `child-allowance-calculator-2026-n2` | family child allowance | current basic amount first and fifth plus ils: 173, current basic amount second third fourth ils: 219 |

## Not covered, by missing provision

| Missing | Figures |
| --- | --- |
| Income Tax Ordinance §121 as it stood in 2025 (20% band to 193,800, 31% band to 269,280). The corpus holds only the text in force from 1 January 2026. | 30 |
| Income Tax Ordinance §121 as it stood in 2025 (20% band to 193,800, 31% band to 269,280). The corpus holds only the text in force from 1 January 2026. The composed pipeline also holds only two children. | 4 |
| Income Tax Ordinance §40(ב), credit points for a single parent | 1 |
| Income Tax Ordinance §40ב, the credit point at ages 16 and 17 | 1 |
| Income Tax Ordinance §33א with §120א and §120ב, the value of a credit point in the year | 15 |
| National Health Insurance Law §14(ב)(1) and §14(ו1), the employee's health contribution, and National Insurance Law §342(ג)(1), the employee's deduction | 21 |
| National Health Insurance Law §14(ב)(1) and §14(ו1), the health contribution rates | 6 |
| National Insurance Law §342(ב), the employer's own share of the contribution | 6 |
| The rule for the reduced-rate ceiling in 2025, when the source defines it as 60% of a frozen average wage. National Insurance Law §334 is encoded from 2026. | 1 |
| National Insurance Law §68(ג) added up over the third and fourth child | 2 |
| Income Tax Ordinance §39ב, credit points for reserve duty as a combat soldier | 1 |
| National Insurance Law §68(א) added up over a family: the composed pipeline holds two children | 3 |
| National Insurance Law §68(ג) in the composed pipeline, which does not read whether the family gets income support | 3 |
