# Encoding gaps

What this pilot does not do, could not verify from primary law, or verified against
something weaker — as far as its own review rounds have found. This is a record of
known gaps, not a proof that no others exist; review round 2 added four entries below
that two earlier rounds had missed. A divergence from a reference is first recorded here as
`unexplained` with both numbers, and the entry names a cause once one is established. For the
official published cases, the [scoreboard](official-cases-scoreboard.md) gives both numbers for
every miss. No issue is ever filed against an external reference.

## Errors found by reading the modules against the law

On 24 December 2026 AI agents that did not write the modules read them against the Hebrew text,
section by section. Nothing was run on the engine: what a module "gives" below is what its formula
gives by hand. A "wrong answer" means that true inputs give a result the law does not. Every fix is an
encoder run with the entry as its findings file, never a hand edit. The law here is the words of the
text. How the National Insurance Institute applies them was mostly not checked, and each entry says so
where it matters.

The wrong answers, the ones that reach the composed pipeline first:

| Wrong answer | Who it touches | Does another merged file read the rule? | Entry |
|---|---|---|---|
| Additional tax starts at 640,000, not at the indexed amount | Income above 640,000 a year | Yes: the composed pipeline | `additional-tax-threshold-is-the-statute-s-nominal-figure` |
| The high-income exclusion from child allowance looks at the wrong parent | Couples whose only earner is the mother, above the threshold | Yes: the composed pipeline | `composed-capstone-does-not-apply-nii-67-or-68b-c` |
| Child allowance stays at the printed 150, 188 and 140 | Most families from 2018 on, and all from 2019 | Yes: §68, and the pipeline's nominal line. The pipeline's main figure uses supplied amounts | `nii-section-1-update-rule-not-encoded` |
| Every employee is charged the full National Insurance rate | Household workers, old-age and disability pensioners, minors, controlling shareholders, non-residents | No | `nii-section-337-charges-every-employee-the-full-rate` |
| The counting rule answers "not counted" for a child with only one parent, or with a natural and an "other" parent of whom one is not insured | Widowed and other lone parents, and parents who share a child with an "other" parent (הורה אחר) | No | `nii-section-67-counts-a-lone-parent-s-child-with-nobody` |
| Contribution rates start in the wrong year | Employees in 2019 to 2023 get the older, lower rate. The self-employed before 2017 get the newer one | Not for those years | `nii-schedule-j-rates-have-wrong-start-dates` |
| Seven of the contribution rates by insurance branch are wrong. The totals are right | A calculation that adds up branches, for example for a pensioner | No | `schedule-j-rows-do-not-sum-to-printed-totals` |
| The 2% tax on capital income is charged before 2025 | Capital income above the threshold | Not for those years | `section-121b-a1-capital-charge-not-dated-from-2025` |
| Other rules answer for years before they began | Child credit points before 2024, child allowance before 2015, and others | Only §68, which reads the §1 amounts | `effective-from-is-not-commencement` |

### `nii-section-337-charges-every-employee-the-full-rate`
The module charges every employee the full rate of לוח י׳: in 2026, 5.55% up to the bracket and 14.6%
above it. §337(א)(1) sets the rate "לפי סעיף 335", and §335 lists the branches that each person pays for.
Household workers have a rate of their own.

The module takes the income already assessed for contributions, as `employee_monthly_income_counted_for_contributions`.
§348(ב) and לוח י״א פרט 1 raise an employee's lower income to the minimum wage, and no module does that. So
the examples use an assessed income of 7,000 a month in 2026. That is above the monthly minimum wage, which
is [6,443.85 from April](https://www.btl.gov.il/Mediniyut/GeneralData/Pages/%D7%A9%D7%9B%D7%A8%20%D7%9E%D7%99%D7%A0%D7%99%D7%9E%D7%95%D7%9D.aspx),
and below the bracket. The module gives 388.50 to everyone. The law's words and the printed branch
rates give:

| Employee | What the law says | Rate | Contribution |
|---|---|---|---|
| Household worker insured under chapter 11 | §340א(א)(1): "על אף האמור בסעיפים 337 ו־340", 7.85% in 2025 and 2026. The employer pays it by the quarter, on the wages paid in it | 7.85% | 549.50 a month: 1,648.50 on a quarter's 21,000 |
| Controlling shareholder of a close company (חברת מעטים) | §335(ה) and (ו), unemployment and insolvency: "למעט בעל שליטה בחברת מעטים" | 5.48% | 383.60 |
| Neither a resident nor a temporary resident (תושב ארעי) | §335(א): maternity. Work injury (§75) and insolvency (§§180, 181) do not ask for residence | 0.85% | 59.50. For a person who lives in the Area and is not an Israeli resident there, §340(ג) takes 70% of the maternity rate: 0.778%, 54.46 |
| Draws an old-age pension | §351(ב): "לא ישולמו דמי ביטוח לפי סעיף 335(ב), (ה), (ז), (ח) ו־(ט)". Accident insurance ends at retirement age (§150) | 0.61% | 42.70 |
| Draws a pension for a stable disability (§105 or §200) | §351(ד) leaves only work injury and insolvency, "אף אם יש לו הכנסה אחרת" | 0.61% | 42.70 |
| Under 18 | §§150, 158, 195 and 240 insure from 18. Work injury and insolvency remain | 0.61% | 42.70 |

The Institute's employee-rates page prints the same 5.48% for a controlling shareholder and 0.61% for an
old-age pensioner and a minor. We found no page that prints the rate for a non-resident.

The table is not a full list. Employees past retirement age who draw no pension miss some branches too.
§75(א)(1) leaves police officers, prison officers and security-service employees out of work injury. And
§340א(ב) sets 3.6% for a household worker who is not insured under chapter 11, or to whom §351(ב) or (ד)
applies.

No merged file reads this rule. The figures cover employer and employee together. The rules for permit
workers in other laws were not checked.
**Resolution:** an encoder run that builds the rate from the §335 branches that apply to the person and
leaves household workers out, then one for §340א. Use the gazette's branch rates: seven of the
consolidation's are wrong, see `schedule-j-rows-do-not-sum-to-printed-totals`.

### `nii-section-67-counts-a-lone-parent-s-child-with-nobody`
`child_counted_with_insured_parent` holds only for a child with two parents. For a widower's child,
`child_has_two_parents` is false and the module answers `not_holds`. The test
`father_default_requires_two_parents` fixes that answer.

§67(ב) only chooses between parents: "ילד שיש לו שני הורים, יבוא במנין האב המבוטח". It says nothing about
a child with one parent, so the module has no rule for that case, and its `not_holds` reads as an answer
that the section does not give. The right comes from §66: "הורה מבוטח זכאי לקצבת ילדים חודשית ... בעד כל
ילד". We infer from §§65 to 68 that such a child is in the lone parent's count.

The module computes no allowance, and no merged file reads this rule. So the loss is only possible: a
caller who took `not_holds` as "no allowance" would give an insured widower with one child 0, where §§66 and
68 give 150 a month at the printed amount. The same goes for a mother whose child has no legal father. The
composed pipeline assumes that every child is in the modelled parent's count.

Other cases stay open. For a child with two parents, §67(ב) names "האב המבוטח", unless the child is with the
mother alone. So an insured father who lives with the child counts it, whether or not the mother is insured.
We infer that a child who is with an insured mother alone counts with her. For two ordinary parents the module
agrees with both. A second limb covers a natural parent and an "other" parent (הורה אחר), and only if "והם
מבוטחים". When one of those two is not insured, we read the first limb as still deciding, but the module
answers `not_holds` for the insured one, and the test `overlapping_parent_facts_require_other_parent_insured`
fixes that for a father.

In these cases the text names no single parent:
* The father is not insured and the child is not with the mother alone.
* The child is with the mother alone and she is not insured.
* A natural and an "other" parent are both insured and the child lives with both. The module counts the child
  with each of them, though §67(א) allows only one.
* Two mothers live with the child. Entered simply as a child with two parents, the child is counted by the
  module with neither.

**Resolution:** an encoder run that gives a child with one insured parent and no other to that parent, on
§66, or that names the output for children with two parents only. Use the widower as a test, and a
natural and an "other" parent of whom one is not insured. Settle the open cases from a source before encoding them.

### `nii-schedule-j-rates-have-wrong-start-dates`
The module starts the rates of לוח י׳ on 1 April 2011, from the heading "בעד אפריל שנת 2011 ואילך". Later
acts changed some of them, so the heading is not the start of each printed rate. Some rates start too early
in the module, and one rise starts too late. Three changes are
known. The first two are in the National Insurance Institute's
[annual report for 2024](https://www.btl.gov.il/Publications/Skira_shnatit/2024/Documents/chap-4-geviya.pdf)
(chapter 4, table 2).
* **Employees, 2019.** The total rose by 0.1 of a point in both bands. The module has the rise only from
  2024, so for 2019 to 2023 it gives the older rate. For July 2020 and 10,000 of pay above the bracket it gives 1,450, against 1,460.
* **The self-employed, 2017.** The lower rate fell from 6.72% to 2.87%, and the upper rate rose. For 2016
  and 5,000 of income in the lower band the module gives 143.50, against 336.00.
* **Maternity for people who do not work, 2026.** ס״ח 3347 prints 0.17% for the lower band. ס״ח 3384,
  §§20(1) and 21, makes it 0.16% from 1 January 2026. The module has 0.16% from 2025, so on 5,000 it gives
  8.00 for 2025, against 8.50. The column's total, 6.92, is right. It already fits 0.16, so the 0.17 may have
  been a misprint.

§337 reads only the totals, and only from 2026, so no merged file gives these answers. Rates before
2016 were not checked.
**Resolution:** an encoder run that starts each rate where a gazette act starts it, and gives no answer
for earlier years.

## Parts of the law found missing in the same reading

No module holds these rules. Where one of them applies, a module or the composed pipeline can also give a
figure that the law does not. The examples show it.

### `ito-section-66-registered-spouse-route-not-encoded`
The rule on who may ask for separate calculation requires `person_is_nonregistered_spouse`. That is right
for §66(א)(1): "בן זוג שאיננו בן זוג רשום". But §66(ג)(1א) opens a second route to any spouse: "בן זוג
רשאי, אף אם לבן זוגו אין הכנסה מיגיעה אישית, לבקש חישוב נפרד על הכנסתו מיגיעה אישית", with the child
points of paragraphs (4) or (5). No module has it.

Example: a father is the only earner and the registered spouse, and his child turns 2 in 2026. The law
gives him 4.5 child points. The rule says that separate calculation is not available. No merged file
reads it: the point rules and the pipeline take the choice as made.
**Resolution:** an encoder run that adds (ג)(1א) as a second route, or that names the rule for (א)(1) alone.

### `ito-section-41-part-year-marriage-not-encoded`
Every §66 figure here is for a whole year. §41 splits the year for a spouse who is not the registered
spouse and was married for part of it. A married month brings "1⁄12 מנקודות הזיכוי לפי סעיף 66". Any other
month brings 1/12 of the points of §§34, 36, 40(ב) and 40ב.

Example: such a man marries on 1 July and the couple's first child is born in November. His §66 points for
a full year are 2 + 0.25 + 2.5 = 4.75. The law gives 4.75 × 6/12 + 2.25 × 6/12 = 3.5. The modules' points add
up to 4.75.
**Resolution:** encode §41.

### `new-immigrant-exemption-for-2026-not-encoded`
The act that set the 2026 tax bands also exempts new immigrants and veteran returning residents who
became resident from 5 November 2025 to the end of 2026: "יהיו פטורים ממס על הכנסתם המזכה" (ס״ח 3511,
chapter 4, §2 of the law printed there). The limit for 2026 is 600,000, in proportion to the time resident in the year. It is
lower for income from a relative. The composed pipeline does not ask about this and does not say so.

Example: a woman without children became resident on 1 December 2025 and earns 15,000 a month in 2026 from
an unrelated employer. She is under the limit, so the law gives no income tax. The pipeline gives 17,406
for the year.
**Resolution:** ingest the chapter and encode it. Until then the pipeline is not for these workers.

### `ito-section-120b-freeze-years-are-an-input`
§120ב(ה)(1) fixes the years in which nothing is indexed: "ב־1 בינואר של שנות המס 2025 עד 2027 לא יתואמו
הסכומים". The module returns its own input, `tax_year_is_in_indexation_freeze_period`. A caller who enters
"false" for 2026 is told that indexation is not suspended, and "true" for 2030 is accepted. The two tests
only repeat their input. No merged file reads the rule.
**Resolution:** an encoder run that takes the years 2025 to 2027 from the text.

### `nii-section-69a-children-of-several-women-not-encoded`
§69א overrides §67 for a man with children of several women: "על אף האמור בכל מקום אחר בסימן זה". If none
of them was born before June 2003, "יבואו הילדים במניין האב", unless the mother proves that she keeps no
common household with him and that he does not support the child.

Example at the printed amounts: a father has two children with each of two women, and nobody has proved
anything. The law makes one count of four: 150 + 3 × 188 = 714 a month. §67 alone, with each pair living
with its mother, makes two counts of two: 2 × (150 + 188) = 676.
**Resolution:** encode §69א, and make §67 give way to it.

### `nii-child-allowance-months-and-neighbouring-rules-not-encoded`
Five rules next to §66 are missing.
* **The first and last month, §72(א).** Entitlement that arises after the 15th is paid "החל ב־1 בחודש
  שלאחריו". Payment ends "ביום האחרון של החודש שבו נפסקה הזכאות". The pipeline takes one age for the month
  and does not say for which day. A first child born on 20 January brings nothing for January; the pipeline
  pays the first-child amount if the caller enters age 0. A child who turns 18 on 10 March is paid for all of
  March; the pipeline pays nothing if the caller enters 18.
* **The first days and a death, §72(ב) and (ג).** The allowance is paid only for a child who lived seven days
  or left hospital. If a child for whom it was paid dies ("ילד שבעדו שולמה קצבת ילדים"), it goes on for "שלושה
  חודשים מתום החודש שבו נפטר".
* **A parent's death, §71.** The allowance goes on after the insured parent dies or stops being insured.
* **A parent abroad, §70.** A parent who is away for up to six months may direct that the allowance be paid
  "לאדם פלוני בישראל" for that time. This is about who is paid. §65(ב) is a different rule: it is about a
  child who is abroad.
* **Married minors, §1.** "ילד" is defined there "למעט נער ונערה נשואים". We read that as reaching this
  chapter. The pipeline tests age and presence only, so a married 17-year-old draws the allowance.
**Resolution:** encode §§70, 71 and 72. Add the marriage test when §65 is encoded.

### `nii-section-351-exemptions-not-encoded`
`liable_for_own_insurance_contributions` follows §342(א) and answers `holds` for a resident housewife. But
§351(ח), (ט) and (י) each say that she "לא תשלם דמי ביטוח", for accidents, disability and long-term care, and
§335(ט) leaves her out of old age and maternity. §351 also exempts people who live on income support alone
(ז) and, from most branches, people past retirement age who do not work (ג). Neither the module nor this
file said so. No merged file reads the rule.
**Resolution:** encode §351. Until then read the output as liability before the §351 exemptions.

### `average-wage-inputs-do-not-say-which-wage`
§348 and לוח י״א take an average wage and do not say which one. Contributions have had their own. ס״ח 3178,
§2, fixes "השכר הממוצע לעניין גביית דמי ביטוח" for 2025 at the wage of 31 December 2024. The Institute's
average-wage page prints 12,536 for contributions and 13,316 for benefits in January 2025.

Example: non-work income of 3,200 a month in 2025. §348(א1) ignores it up to 25% of the average wage. The
contributions wage gives a limit of 3,134, so the income counts. The benefits wage gives 3,329, so it
would not.
**Resolution:** name the wage for contributions in the inputs at the next encoder run.

### `nii-rounding-regulations-not-encoded`
§381 lets the Minister set the rounding of every sum the Institute pays or collects. The
[1985 rounding regulations](https://olaw.org.il/takanot/takanot-4888.pdf) (ק״ת 4888, pp. 330 and 331) do so.
Regulation 2 rounds "קיצבת ילדים בעד כל ילד" to whole shekels. Regulation 3 rounds a sum used to set a
benefit's rate. Regulation 5(ב) rounds contributions, and an employer's total deduction from its workers.
Regulation 1 drops a remainder under 50 agorot and counts one over 50 as a shekel. It does not say what to do
with exactly 50. No module has a rounding step.

Example: the §68(ג) supplement for 2026 is 70% of 162, or 113.4, which is paid as 113. The module gives 98,
and that is wrong for 2026. The cause is not the rounding, since 70% of 140 is exactly 98. It is the 140,
which is out of date (`nii-section-1-update-rule-not-encoded`). A contribution of 7,010 × 5.55% = 389.055 is
389. Later changes to the regulations were not
checked.
**Resolution:** ingest the regulations and add rounding per child, before the children are added up.

### `nii-temporary-rates-may-be-extended-to-2027`
The higher lower-band rates of 2025 and 2026 end in the module on 31 December 2026. ס״ח 3347, §7(ב), lets the
Finance Minister "להאריך, בצו, את תקופת הוראת השעה" for 2027 and for 2028, one year at a time. Under
§7(ג) the order must reach the Knesset committee at least two months before the year starts.

On 17 December 2026 the Finance Ministry published a
[draft order for 2027](https://www.tazkirim.gov.il/s/legislativeworkactivity/a13Wn00000FWoHCIA1/%D7%94%D7%A4%D7%A6%D7%94-%D7%9C%D7%94%D7%A2%D7%A8%D7%95%D7%AA-%D7%A6%D7%99%D7%91%D7%95%D7%A8?language=iw),
open for comments until 27 December. It needs a consultation with the Labour Minister and the approval of
the Knesset's Labour and Welfare Committee. The two-month limit had already passed. The ministry says that
this is because of the election and a time without a committee. On 25 December 2026 a web search and the
ministry's page showed no approval and no published order. We did not search קובץ התקנות itself. So the
lower-band rates for January 2027 are not settled.

Example: an assessed income of 7,000 in January 2027. The module gives 7,000 × 3.95% = 276.50. If the 2026
rates were extended it would be 388.50.
**Resolution:** use no 2027 contribution figure from here until this is settled. If the order is made, ingest it
and encode 2027 from it. On our reading it could still be made after
1 January. An order also sets the Treasury's share under §32(א) for 2027: 44.26%, because ס״ח 3384, §20(2),
p. 396, replaced the 47.74% printed in ס״ח 3347.

### `inputs-names-and-tests-that-mislead`
None of these gives a wrong figure when it is read as meant.
* **ITO §66, pension history.** `qualifying_separate_calculation_years_before_pension_started` must be from 1
  to 5. It means how many years before the pension the entitlement was, but it reads as a count. A spouse
  entitled for 8 years who enters 8 is refused.
* **ITO §121, income with its own rate.** `taxable_income` must leave out income such as an individual's
  dividend, which §125ב taxes at 25% "על אף האמור בסעיפים 121 ו־126". The input does not say so.
* **"Pension point".** Three names in the §33א and §66 modules use it for נקודת קיצבה. That is a child
  allowance point: §40(א) gives it "בשל כל אחד מילדיו".
* **NII §68, the amount.** `monthly_child_allowance_for_child` is the §68 sum before the §66 test. The test
  `third_child_when_parent_is_not_entitled` gives 188 for a parent who gets nothing.
* **NII §68, the tests.** Two tests have a fourth child in a count of three. Two have a child born before
  June 2003 in January 2024, when that child is at least 20.
**Resolution:** clearer names, input notes and tests at the next encoder run of each module.

## How the content was produced, and what is provisional about that

### `bootstrap-encoder-ref` — the encoder is a local build, not a released one
Every atomic module here was produced by `axiom-encode encode <citation> --backend codex
--apply`, but not by a released axiom-encode. The pinned ref hard-requires a **signed corpus
release** for the jurisdiction it is encoding, and no `il-rulespec-*` release existed when the
first twelve modules were encoded. The only refs that can encode without one predate the
current engine CLI. (Signed releases have existed since 2026-09-07; see
`no-signed-corpus-release`.) The base is ref `55beb160`, the last ref that reads roots from
`AXIOM_RULESPEC_REPO_ROOTS`, plus fixes made in this pilot, each carrying a deliberately
four-part version so it can never be read as an upstream three-part release.

**Not one build: four.** Modules were applied as the fixes landed, so the eighteen manifests
record `0.2.1197` / `55beb160` (3 modules), `0.2.1197.3` / `6e8cfabb` (1), `0.2.1197.4` /
`dc7baa16` (5) and `0.2.1197.5` / `c08cb0c0` (9 — ITO §121 and NII §67, re-encoded in review
round 2, ITO §66, and the six National Insurance contribution modules: לוח י׳, לוח י״א, §334,
§337, §342 and §348). Any statement that "the encoder" here is a single version is wrong;
the manifest is the authority, and it records the exact commit sha as well as the version.

Three consequences, all harness-only and all disclosed:
* A shim translates `AXIOM_RULESPEC_REPO_ROOTS` into the engine's `--rulespec-root` flags and
  stages the generated artifact at its canonical path before compiling — which is what
  axiom-encode 0.2.1695 does in-process.
* `axiom-encode validate` and `proof-validate` cannot run as shipped; see
  `validators-not-run-as-shipped`.
* This build resolves the imports of a copied module against `rulespec-il/statutes/…`, but the
  modules live under `rulespec-il/il/statutes/…`. So when an existing Israel module that imports
  another is re-encoded, the encoder is told that EVERY one of its imports "does not resolve in
  the clean repo context", and is instructed to drop the import and defer. It reached NII §342
  twice. Round 2 deferred §342(ג)(1) on it; the third round's findings file says the report was
  false. Round 5 was told it again, about round 3's §334 import. So the deferral reasons the
  applied §342 gives for (ב), (ג)(1) and (ו), "fails clean-context resolution", rest partly on
  this false report; its other reasons (Schedule A1 Part D) are real. axiom-encode main (read at
  `e5a35516`) resolves a copied module's imports through `harness/evals.py`
  `_candidate_import_rule_files` (line 8337), which calls `_resolve_rulespec_target_file`
  (line 8351; defined at `harness/validator_pipeline.py:33868`). That reads its roots from
  `_candidate_rulespec_repo_roots` (`:33936`, `:33950`) → `repo_routing.py`
  `candidate_jurisdiction_content_dirs` (line 656), which returns `base / prefix` (line 674):
  `rulespec-il/il/`.
**Resolution:** re-encode every citation at the pinned ref against the release named in
`.axiom/toolchain.toml`, and diff the output against what is here.

### `manifests-locally-signed` — the apply manifests carry a throwaway signature
Apply manifests are HMAC-SHA256 signed under key id `axiom-encode-apply-v1`. The key used here
was generated locally for this pilot, is not committed, and is known to no shared keyring. The
manifests are therefore honest records of what ran — run id, model, encoder commit, prompt
digest, applied-file digests, and the chain of superseded runs — but their signatures verify
against nothing anyone else holds. Since 2026-10-11 the generated-content guard is on
(`run-generated-guard: true`, #12). On an ordinary content pull request it checks only the modules that the
pull request changes, so the existing ones stay as they are. When a pull request changes a pinned dependency
or the shared workflow ref, it audits every manifest before and after, and fails only on new issues.
**Resolution:** the re-encode at the pinned ref produces manifests signed with the real key.

### `encoder-hebrew-fixes-pending-upstream` — five encoder fixes live only in this bootstrap
Each was found by a module that came out wrong, and each is a defect in code that had only
ever seen Latin-script statutes. They must be ported to axiom-encode main:

| commit | subject |
|---|---|
| `195b0f9d` | Ground the numerals Hebrew statutes print with a maqaf or a fraction slash |
| `b7500e26` | Read Hebrew numerals, and stop escaping the alphabet a statute is written in |
| `6e8cfabb` | Read a fraction slash the way the page it came from set it |
| `dc7baa16` | Count a Hebrew teen as one number, not as the ten inside it |
| `c08cb0c0` | Stop an encoding from landing in escapes the model chose to write |

What they do, concretely: detach the maqaf (U+05BE) so `מ־84,120` parses as 84120 rather than
120; read the Hebrew ordinals and cardinals a statute spells as words (`שתי`, `שלושה`,
`הילד הרביעי`) so the grounding gate can find a number the provision never prints as a digit;
read `21⁄2` — the flattening of a printed 2½, integer part glued to the numerator across the
Unicode fraction slash — as 2.5 rather than as 10.5; stop `yaml.safe_dump(...,
allow_unicode=False)` from turning every summary and proof excerpt into `\uXXXX`; and undo the
same escaping where the MODEL chose it, which the fourth fix did not reach because `--apply`
copies the model's bytes verbatim.

The fifth is the one worth reading before the next non-Latin jurisdiction. Three rounds on NII
§68 established that the escaping is not a property of one model — gpt-5.6-terra copied an
escaped target on ITO §121, and gpt-6-astra escaped §68 from scratch with no escaped target to
copy — so no findings file fixes it and the fix has to be in the apply path. It rewrites
`\uXXXX` escapes of non-ASCII characters back to the characters, before the copy, so the
generated file, the manifest's `generated_output_sha256` and the installed file all carry the
same bytes; it refuses to rewrite unless both forms parse and parse to the same value; and it
leaves escapes of ASCII characters alone.

All five are no-ops for a Latin-script module, so nothing already upstream changes.
`eeef33be` is the version bump that unblocks `--apply` after the first of them.
**Resolution:** open the five as PRs against axiom-encode main with their unit tests.

### `encoder-model-mix` — two models, recorded per citation
Most citations were encoded by `gpt-5.6-terra`; the harder ones needed `gpt-6-astra`, and the
apply manifest for each says which. The model is part of the provenance, not an implementation
detail, which is why the manifest carries it. Three places where the difference was decisive:

* **ITO §66.** terra returned `module.status: entity_not_supported` with `rules: []` — the
  claim that the section needs marriage and child-parent relations the entity surface does not
  have. astra encoded the same provision as thirty-six rules that compile and pass CI.
* **ITO §121ב.** Two terra rounds against the same findings file reproduced the same defect:
  proof excerpts containing `...`, which is a substring of nothing. astra fixed both on the
  first round.
* **NII §66.** Two terra rounds produced the right atom shape with no `excerpt` key at all.
  astra quoted both limbs.

The reverse also happened, which is why the split is not "astra for everything": on NII §68
astra restructured the module well and escaped seventy-seven lines of Hebrew, and terra wrote
it readably. Neither model is reliably better at serialising a non-Latin script; both had to be
told, in a findings file, what was wrong.

### `repair-rounds-are-findings-files-not-edits`
No rule in an encoder-generated module was edited by hand. One module's quotes were: commit `4bb1177`
restored the spacing of thirteen proof excerpts in ITO §66 with a script, so that file no longer matches
its apply manifest (#20). Where a generated module was wrong, the defect
was written up as a findings file under `ops/il-lane/encoder-regen-v2/review/` in the lane
repository and handed back to the encoder with `--allow-context`, which places it in the
workspace as `context/external/<name>`. Two things learned doing that, recorded because they
will recur:
* When the existing target in the workspace is itself a thin encoding, the model anchors on it
  and reproduces it. Deleting the target before a re-encode is what makes a genuine re-encode
  happen.
* A findings file has to be in place BEFORE the round starts; appending to it while a round is
  running changes nothing for that round.

### `parameter-only-modules-carry-no-companion-cases`
ITO §33א, NII §1 and לוח י׳ (`schedule-j/sign-1`) have empty companion files.
That is not an omission: the encoder empties them. `_try_repair_generated_parameter_only_companion_tests_for_apply` in `axiom_encode.cli`
deletes the cases of any module whose rules are ALL `kind: parameter` and whose cases assert
only those parameters, on the view that a case restating a constant proves nothing the module
does not already say. Findings files cannot change it — the repair is deterministic and runs on
every apply.

The consequence, stated plainly: **the 504 ILS credit point and the 150 / 188 / 140 child-
allowance base amounts are not exercised by a companion case in their own modules.** Some are exercised
where they are read. The composed pipeline's fixtures assert the 150 and 188 through
`statutory_nominal_monthly_child_allowance_ils`, and §68's own cases use the 140. No case exercises the 504:
the pipeline takes the current value of a credit point as an input. CI checks every proof atom on these
parameters against the corpus body. The rates of לוח י׳ are exercised only where §337
reads two of them, the employee's totals. The [official cases](official-cases.md) also check the two totals of
the deduction from the wage, for 2025 and 2026. Nothing here checks the rates for the self-employed or for
people who do not work.
**Resolution:** upstream, decide whether a parameter module should keep a value case; this
pilot does not work around the repair.

## Source and provenance

### `source-tier` — the provision source of record is a secondary consolidation
The Knesset national legislation database serves consolidated text through a
client-rendered application, and `KNS_DocumentIsraelLaw` returns empty over
OData for both pilot instruments. The corpus ingest therefore captured ספר החוקים
הפתוח (he.wikisource) — the consolidation the Knesset database itself links to as
"לחוק המלא". Tier `consolidation-knesset-linked`, which is **secondary**.
**Resolution:** capture the Knesset "נוסח מלא" PDFs through a real browser, re-ingest, and
re-encode.

### `no-signed-corpus-release` — CLOSED
The first encoder runs read the provisions from an ingest branch (`axiom-corpus`,
`ingest/il-taxben-pilot`), before any Israel release was signed. Since #4 (2026-09-07)
`.axiom/toolchain.toml` binds the repository to a signed release. CI checks every proof excerpt against it.

### `no-source-sha256-pins` — the modules pin a citation path, not a digest
Each module declares `source_verification.corpus_citation_path` and no `source_sha256`. That
is what the encoder writes when it resolves a citation out of a corpus checkout rather than
out of a signed release, as this local build did. `axiom-encode
check-source-staleness`, the only command that reads a pin, therefore has nothing to check
here.
**Resolution:** the pins arrive when the modules are re-encoded against the signed release.

### `validators-not-run-as-shipped` — CLOSED
`axiom-encode validate` and `proof-validate` need a toolchain file and a signed release, so at first only
substitutes were run, from the lane repository. Since #4 the shared workflow runs both as shipped. On main
at `046ccdc` it checked the proofs of all 19 module files and ran the 106 companion cases, and all passed.

Passing says that a module matches its own quotes and tests. It does not say that the module matches the
law: the wrong answers at the top of this file all pass.

A comment in `known-validation-gaps.yaml` still says that `validate` cannot run here. That file's digest is
pinned in `.axiom/toolchain.toml`, so the comment can change only together with that pin.

### `effective-from-is-not-commencement`
Most module versions carry `effective_from: 0001-01-01`. That is the encoder saying the
captured consolidation states no commencement date for the provision — the consolidations
carry amendment *lists* but no commencement clauses. It is **not** a claim that the rule has
been in force since the year 1. It IS, however, a rule that will answer a request for any
earlier year with the current text, which is why review round 1 rejected it for ITO §121.

Three modules are dated properly, from the gazette rather than from the consolidation:
* **ITO §121** — every version `2026-01-01`. The bands are the text as replaced by ITO
  amendment 288: ס״ח 3511 of י״ג בניסן התשפ״ו, פרק ג׳ "ריווח מדרגות מס הכנסה", §5, whose §6
  reads `תחילתו של פרק זה ביום י״ב בטבת התשפ״ו (1 בינואר 2026) והוא יחול על הכנסה שהופקה או
  נצמחה ביום האמור או לאחריו`. The act is captured
  (`amend-2026-economic-efficiency-law-sefer-hachukim-3511.pdf`, sha256 `4196057a…`) and
  listed in `docs/sources-and-provenance.md`. A request for 2025 now finds no version in
  force rather than being answered with the 2026 schedule, which is the correct behaviour:
  no module encodes the pre-288 amounts.
* **the composed pipeline** — every version `2026-01-01`, because it imports §121 and so
  cannot answer an earlier period however its own rules are dated.
* **ITO §120ב** — `2025-01-01`, because §120ב(ה)(1) names the tax years it suspends
  indexation for.

The main rules of NII §§334 and 337 also start on `2026-01-01`, the first year §334 updates its amount.

Corpus release `il-rulespec-2026-12-25` gives 30 rows a start date (`effective_date`), the first day from
which the row's whole wording applies: 29 rows of the four laws, and §121 as it stood in 2025. The modules here
were encoded before that and do not use the dates.

These start dates are known and not yet encoded. A direct request for an earlier period gets a wrong
answer. None reaches the composed pipeline, which starts in 2026.

| Rule | Starts | Source | Example of a wrong answer |
|---|---|---|---|
| ITO §66(ג)(4)(א) and (5), child points | 1 January 2024 | ס״ח 3184, §§1 and 3; ס״ח 3048, §§2 and 3 | Father of a child born in 2023: 2.5 points, where the law gave 1.5. Father of a child aged 8 in 2021: 1 point, where the law gave none |
| ITO §121ב(א), 640,000 and 3% | 1 January 2017 | ס״ח 2592, §§87(5), 89 and 164 | 2016, all of an income of 1,000,000 from work: 10,800. The words replaced were 800,000 and 2%, which give 4,000. We did not look up the indexed threshold for 2016 |
| ITO §121ב(א1), the 2% tax | 1 January 2025 | ס״ח 3342, §3 | See `section-121b-a1-capital-charge-not-dated-from-2025` |
| ITO §121ב(ה), the home-sale amount of 5,385,285 | 1 January 2025 | ס״ח 3342, §§1 and 3 | None: no output reads it |
| NII §1(2), child allowance amounts | 2015 for 150 and 188 | ס״ח 2405, §56(1), set 140 for every child in 2013. The Institute's annual report dates 150 and 188 from May 2015 | March 2014, two children: 150 + 188 = 338, where the law gave 140 + 140 = 280 |
| NII §66, the high-income exclusion | 1 January 2014 | ס״ח 2405, §58(ב) | December 2013, parent with additional tax: not entitled, where the law had no exclusion |

The contribution rates have their own entry, `nii-schedule-j-rates-have-wrong-start-dates`.

`tests/test_fixture_periods_are_in_force.py` is the standing guard: no companion case, in any
module, may be dated before the commencement of a rule it asserts — including rules in other
modules it imports.
**Resolution:** take commencement from the gazette act for every remaining amendment and
version those modules the same way.

### `corpus-holds-one-expression-per-provision`
The Israel ingest holds a single expression of each provision, except ITO §121: the Income Tax Ordinance as of
2026-06-08 and the National Insurance Law as of 2026-06-15, each the law's latest publication date in the
Knesset's open data. **This pilot therefore speaks for the current text and cannot
speak for an earlier year.** The consequence that matters is ITO §121: the bands encoded here
— 84,120 / 120,720 / 228,000 / 301,200 / 560,280 — are the current expression, which ITO
amendment 288 produced with effect from 1 January 2026. Read precisely, because the looser
statement was in this file until review round 2: ס״ח 3511 פרק ג׳ §5 replaces FOUR figures —
§121(א)(1)'s amount with 301,200, §121(א)(2) with `מ־301,201 ... עד 560,280 ... 35%`,
§121(ב)(1)(ג)'s upper edge with 228,000, and §121(ב)(1)(ד) with `מ־228,001 ... עד 301,200 ...
31%`. It does NOT touch 84,120, 120,720 or the 10/14/20/47% rates, which are older text this
act left alone. What dates the whole module to 2026-01-01 is that it encodes one
expression and §6 commences the act that produced it — not that every figure in it is
amendment 288's work. The 2025 schedule (193,800 / 269,280 in the middle bands)
is a different text. The corpus holds it from release `il-rulespec-2026-12-25` on, at its own path,
`il/statute/income-tax-ordinance-as-of-2025-12-31`, but no module encodes it. Its line for the 35% band is a
misprint, and the release has no source for the top of that band in 2025. So no fixture in this repository
computes a 2025 liability, and the OECD TaxBEN Israel 2025 table is not a like-for-like comparison for the
middle of the schedule. Since review round 1 the §121 module *says* so: its versions commence
2026-01-01 and an earlier request finds no version in force. See
`effective-from-is-not-commencement`.
The composed pipeline's own description still says that the 2025 schedule is not in the corpus. A module's
text changes only in an encoder run, so that sentence waits for the next one.
**Resolution:** add a source for the top of the 35% band in 2025 and encode §121 for that year. Ingest the
other earlier expressions and encode the years separately.

### `amendment-288-indexation-baseline-not-encoded`
The same act read for its commencement, ס״ח 3511 פרק ג׳, carries a §7 that this pilot has not
acted on: `לעניין תיאום הסכומים הנקובים בפרק זה לפי סעיף 120ב(ה) לפקודת מס הכנסה (בפרק זה –
הסכומים), יראו אותם כאילו היו הסכומים המתואמים ליום כ' בטבת התשפ״ד (1 בינואר 2024)` — for
indexation under §120ב(ה), the new §121 amounts are treated as if adjusted to 1 January 2024.
ITO §120ב IS encoded here (the §120ב(ה)(1) freeze), so this is a transitional rule about a
provision in this repository, bearing on exactly the figures in this repository. It is
neither encoded nor previously recorded; round 2 read the act's §6 and stopped there.
**Resolution:** encode it with §120ב's indexation whenever that is encoded; until then any
indexed §121 figure derived from this repository is missing its statutory baseline.

## Divergences from references

### `child-allowance-surtax-exclusion-vs-oecd` — `unexplained`, and it matters
The captured consolidated text of NII §66 (amendment תשע״ג־3) reads, in full:

> הורה מבוטח זכאי לקצבת ילדים חודשית לפי פרק זה בעד כל ילד, למעט הורה מבוטח שיש לו הכנסה החייבת במס נוסף כמשמעותה בסעיף 121ב לפקודת מס הכנסה.

— an insured parent is entitled for each child, **except** an insured parent with income
liable to the ITO §121ב additional tax.

The OECD TaxBEN Israel description says of the same benefit: "It is not means-tested and not
taxable" (§4.1.4).

These cannot both describe the same operative rule. The start date is now known: ס״ח 2405 (5 August 2013),
§56(2), added the exclusion, and §58(ב) starts it "ביום כ״ט בטבת התשע״ד (1 בינואר 2014)". We found no later
act that suspends it, but we did not search all of them. Whether the Institute applies it is not known.
Its annual report for 2024 says that the allowance is paid to all families with children under 18, and
names no exception. `unexplained`.

The pilot **encodes what the captured statutory text says**, and the composed pipeline's
high-earner fixture turns on it. That fixture demonstrates the encoded provision, not a
verified description of what the National Insurance Institute pays. Do not present it as the
latter.
**Resolution:** ask the Institute, or find a publication of its own, on how it applies תשע״ג־3.

### `additional-tax-threshold-is-the-statute-s-nominal-figure`
ITO §121ב prints 640,000 ILS, and that is what this repository encodes and what the composed
pipeline applies. The current-year threshold is higher — the Ordinance index-links it under a
mechanism this repository does not implement — so a household between the nominal and the
indexed threshold is shown as liable here when it would not be in the year. The hand-authored
predecessor of this pilot supplied 721,560 for 2025, inferring it from the OECD TaxBEN
schedule's 50% top band read as 47% plus this section's 3%. That inference is **not** made
here: the encoder's module has no threshold input, so the pipeline applies the printed figure
and claims nothing about the indexed one.

Since 2026-12-23 official figures measure the gap. Tax Authority directive 5/2025 prints a
2025 threshold of 721,560 and three worked examples. For a total income of 1,100,000 it prints
11,353 of additional tax; the module gives 15,000. For 2026 the April 2026 government wage sheet
prints 18,680 of tax before credits on pay of 60,130 a month, which is 721,560 a year; the
modules give 18,884.2. The composed pipeline also reads this threshold for the NII §66
exclusion, so it refuses child allowance between 640,000 and 721,560. See
[official cases](official-cases.md).

The law itself orders the indexing: §120א counts "הכנסה החייבת במס נוסף, כמשמעותה בסעיף 121ב" among the
amounts that §120ב adjusts. So this is a wrong answer for every income above 640,000, and not a narrower
claim. The pipeline's own fixture shows its size. A mother of two earns 60,000 a month, 720,000 a year.
The fixture expects 43,419.30 net. With the threshold at 721,560 no additional tax is due and the
allowance is paid, so the result is 44,011.30, which is 592 a month more.

Three statements in the summary inside the pipeline file are out of date. It calls the 640,000 the safer
figure. It says that no il-rulespec release exists. And it says that nobody can tell whether the high-income
exclusion ever came into force; ס״ח 2405 starts it on 1 January 2014. They can change only when that file is
assembled again.
**Resolution:** capture a Tax Authority עדכון סכומים notice and encode the current threshold
as a policy amount.

### `section-121b-a1-capital-charge-not-dated-from-2025`

ITO §121ב(א1) — the 2% additional tax on capital-source income above the threshold — was
inserted by amendment 276 (ס״ח 3342, 26.12.2024), whose §3 commences the act on 1 January 2025
and applies (א1) "על הכנסה שהופקה או התקבלה ביום התחילה ואילך". The encoded module dates every
rule, the (א1) rules included, `effective_from: '0001-01-01'`, so a request for a pre-2025
period receives the capital charge, and its companion cases assert that charge in a 2024 period.
This was review finding 1 of round 2 (gate 20260906-170741-pr-e770f34c).

Three supervised repair rounds were run with a findings file quoting the commencement clause and
naming the four rules and the two versions `total_additional_tax` needs (runs 04d8aae9 on
gpt-5.6-terra, blocked at apply by a mis-cited test path; 44629d85 and 39815ea5 on gpt-6-astra,
the last applied cleanly). None changed a single `effective_from`; the last also moved every
fixture to a 2024 period. The applied output of that round was declined (reverted to the
committed encoding) because it did not fix the finding and changed nothing else for the better.
Under the encoding regime the module is not edited by hand, so the defect stands here, recorded.

Scope of the harm: the composed pipeline is the only consumer of this module in the repository
and its own versions start at `2026-01-01`, so no request the pipeline can answer reaches the
undated rules before 2025. A direct call to the §121ב module for a 2024 period will.

**Resolution:** the pinned-ref re-encode (Path R) after the corpus release, with this entry as
its findings file; if that encoder also declines to date the rules, the encoder's handling of
amendment commencement is the defect to file against axiom-encode, not this module.

### `section-66-proof-excerpts-quote-the-earlier-corpus-render`
Two excerpts of 310 in this repository are still not word for word. Both are in §66, at lines 144 and 283,
and lack the space before the fraction: "ל־1⁄2" where the released text has "ל־ 1⁄2", and "ו־1⁄2" where it has
"ו־ 1⁄2". CI accepts them, so a green run does not show that every excerpt is verbatim. The value, one half, is
right. The other thirteen were restored from the provision's own text on 2026-09-10 by commit `4bb1177`. The
module's bytes no longer match its apply manifest (#20). What follows is the record from before that commit.

The corpus adapter's rendering of a mixed number changed on the ingest branch (axiom-corpus
#646, commit 3c41ce39): OpenLaw's superscript-over-subscript typesetting had been flattened
into a glued digit run ("21⁄2"), and now keeps the boundary ("2 1⁄2"). The installed §66
module (run 565292ca) quotes fifteen proof excerpts in the old spelling — the credit-point
ladders of §66(ג)(4)(א) and §66(ג)(5) — so those atoms no longer resolve against the corrected
corpus body. The values were never wrong (two and a half, three and a half, four and a half);
the excerpts are.

Two supervised re-encode rounds against the corrected corpus were run with the module's full
original findings plus an addendum instructing the encoder to reproduce the installed module
and change only the excerpts (`ops/il-lane/encoder-regen-v2/review/ito-section-66-findings-r3.md`).
Run fb46174e (gpt-6-astra) was blocked at apply and had dropped fifteen rules including both
ladders; run 4f363fd3 (gpt-6-astra) applied cleanly and had dropped the same rules again (21
rules against the installed 36, five parameters renamed with underscore prefixes, the twelve
`*_credit_points_*` rules the composed pipeline consumes by name gone). That output was declined
and reverted. Under the encoding regime the excerpts are not edited by hand.

Scope of the harm: none at run time — the module's rules and companion cases are unchanged
and pass; only proof resolution against the corrected corpus fails for those fifteen atoms.

**Resolution:** the pinned-ref re-encode (Path R) against the published corpus release, which
regenerates every module and quotes the corpus as released; if the pinned encoder also fails to
reproduce the ladders, the defect is the encoder's reproduction of a 36-rule module and is
filed against axiom-encode.

### `nii-section-1-update-rule-not-encoded`
NII §1 prints the child-allowance basic amounts as 150, 188 and 140. Its update paragraph (3) raises
them each 1 January from 2015 by the rise in the price index, except on 1 January 2025. The module
encodes the three printed amounts and not the update, so §68 gives 150 and 188. The National
Insurance Institute prints 169, 214 and 158 for 2025
([rates for January 2025](https://www.btl.gov.il/Publications/benefits_update/Documents/shiur25.pdf),
p. 2) and 173, 219 and 162 for 2026
([update for January 2026](https://www.btl.gov.il/Publications/benefits_update/Documents/hozerkizba2026.pdf),
p. 2).

The law's update gives every one of those figures, if each year's amount is rounded to a whole
shekel before the next rise. The table shows our calculation. The index is the general consumer
price index of the Central Bureau of Statistics, taken from the
[Bank of Israel](https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/PRI/1.0/CP?startPeriod=2013-11-01&endPeriod=2025-12-31&format=csv)
on 2026-12-23. The rise is from one November to the next. A fall leaves the amounts alone.

| Year | Rise in the index | From 150 | From 188 | From 140 |
|---|---|---|---|---|
| 2015 to 2017 | none (it fell) | 150 | 188 | 140 |
| 2018 | 0.30% | 150 | 189 | 140 |
| 2019 | 1.20% | 152 | 191 | 142 |
| 2020 | 0.30% | 152 | 192 | 142 |
| 2021 | none (it fell) | 152 | 192 | 142 |
| 2022 | 2.40% | 156 | 197 | 145 |
| 2023 | 5.28% | 164 | 207 | 153 |
| 2024 | 3.34% | 169 | 214 | 158 |
| 2025 | not applied | 169 | 214 | 158 |
| 2026 | 2.36% | 173 | 219 | 162 |

The Institute prints the first two series for the years to 2024 in its
[annual report for 2024](https://www.btl.gov.il/Publications/Skira_shnatit/2024/Documents/chap-3-05-children.pdf)
(chapter 3, children, table 1). They are the same in every year it lists. It prints the third only
for 2025 and 2026. Without the yearly rounding the 2025 amounts would be 170, 213 and 159, so the
rounding matters. §1 does not state it, but the 1985 rounding regulations do: regulation 3 rounds a sum
used to set a benefit's rate to whole shekels. That it covers the basic amount each year is our reading.
See `nii-rounding-regulations-not-encoded`.

The table uses the full rise. A rise first rounded to one decimal gives the same amounts in every
year, so these amounts do not show which one the Institute uses. Other amounts fit one decimal better:
see `nii-section-334-ceiling-differs-from-the-published-figure`. `tests/test_official_cases.py` repeats
the calculation both ways.
**Resolution:** ingest the Institute's rate table for each year as an `il/policy` scope and encode
the amounts from there, or re-encode §1 with update paragraph (3), its yearly index values and
its rounding. Then §68 and the composed pipeline can read the result.

### `nii-68c-increment-not-reconcilable-with-the-published-figure` — CLOSED
Closed 2026-12-23. NII §68(ג) sets the income-support addition at 70% of the §1(2)(ג) basic amount.
§1(2)(ג) prints 140, so the statute, taken alone, gives 98. The National Insurance Institute prints
an addition of 111 for 2025 and 113 for 2026. This entry used to say that no official source gave
the updated basic amount. Two do, on the pages cited in
`nii-section-1-update-rule-not-encoded`: 158 for 2025 and 162 for 2026. 70% of 158 is 110.6 and 70%
of 162 is 113.4, which round to the printed 111 and 113.

The encoded rule still gives 98, because it reads the 140. That is wrong for 2025 and 2026. It is the gap in
`nii-section-1-update-rule-not-encoded`, and its resolution covers this one.

The OECD TaxBEN Israel description gives the special basic amount as 153 ("0.7*153 or ILS 107").
That is not the Institute's 158 for 2025. The yearly update gives 153 for 2023, so the OECD figure
may be two years old. It is used nowhere here.

## Amounts supplied rather than encoded

The Ordinance and the National Insurance Law state several amounts as NOMINAL figures under an
indexation mechanism this repository does not implement. Every nominal figure IS encoded, with
a proof. No module holds a **current-year** figure: no Tax Authority עדכון סכומים notice and no
National Insurance Institute rate table has been ingested into the corpus. The
[official cases](official-cases.md) hold some printed ones, for comparison only. The composed
pipeline therefore takes the current values as inputs, and every fixture states where its number
came from. None is law as stated here.

| Input | Statute's nominal figure, encoded | Supplied value in the fixtures | Where it came from |
|---|---|---|---|
| `credit_point_value_for_tax_year_ils` | ITO §33א: 504 ILS (`tax_credit_point_base_amount`) | 2,904 | OECD TaxBEN Israel 2025 — a reference, not a source of law. The Tax Authority's guide to the 2025 return prints the same 2,904, and the Authority's payroll booklet for 2026 prints 242 a month, which is 2,904 a year by our calculation |
| `current_basic_amount_first_and_fifth_plus_ils` | NII §1(2)(א): 150 ILS (`child_allowance_first_and_fifth_onward_base_amount`) | 173 | the National Insurance Institute's published rate table, effective 01.01.2026, read during this pilot. The Institute's benefits update for January 2026 (p. 26) prints the same amounts |
| `current_basic_amount_second_third_fourth_ils` | NII §1(2)(ב): 188 ILS (`child_allowance_second_third_and_fourth_base_amount`) | 219 | the same two sources |

The composed pipeline reports `statutory_nominal_monthly_child_allowance_ils` alongside
`monthly_child_allowance_ils` precisely so the distance between the statute's printed figure
and the amount actually paid is visible in every fixture rather than quietly closed.

### `credit-point-current-value-not-captured`
ITO §33א states the credit point as 504 ILS a year, index-linked under §120א. The current
value is not in the statute and no Tax Authority notice of it is in the corpus. The official cases
hold the printed value for 2025: 2,904, in the Tax Authority's guide to the 2025 return. For 2026 the
Authority's payroll booklet (updated for April 2026, p. 12) prints 242 a month, and the cases supply
242 × 12 = 2,904. This entry used to say that gov.il refuses a plain HTTP
client. On 2026-12-23 it served its PDF files to one. Its page addresses return only a script.
**Resolution:** ingest a Tax Authority publication of the amount as an `il/policy` scope, and encode
it.

### `indexation-mechanism-not-encoded`
ITO §120ב(א) is the annual indexation itself — "ב־1 בינואר של כל שנת מס יתואמו תקרות ההכנסה,
סכומי נקודת זיכוי ונקודת קיצבה" — and it is NOT encoded. The module carries only the §120ב(ה)(1)
judgment that indexation is suspended for tax years 2025 to 2027, which is the part that
matters for reading a frozen nominal amount. §120ב(ב) (the cost-of-living-agreement
adjustment), §120ב(ד) (the Minister's rounding rules) and §120ב(ה)(2) (the 2028 catch-up) are
not encoded either. Nothing in this repository computes an indexed amount from a nominal one,
which is why every current-year amount above is supplied rather than derived.

Two limits follow. §120ב(ה)(2) adjusts the frozen amounts again on 1 January 2028, but the versions of
§121 and of the composed pipeline have no end date, so by our reading a request for 2028 is answered with
the 2026 amounts and no warning. And the module does not hold the years 2025 to 2027: see
`ito-section-120b-freeze-years-are-an-input`.
**Resolution:** encode §120ב(א)–(ד) and drive it from a captured index series.

## Narrowings inside the encoded sections

### `ito-section-66-what-is-and-is-not-executable`
§66 is the largest module in the pilot and the one that took the most rounds. What it
executes: the §66(א)(1) separate-calculation judgment for a non-registered spouse, including
the pension limb and its five-preceding-years alternative and the §66(ד)(1)(א)–(ג) conditions
on a shared income source; the §66(ג)(1) composition of §34's and §36's credit points into the
separate calculation; and both child credit-point ladders, §66(ג)(4)(א) for the woman and
§66(ג)(5) for the man, as a named parameter per printed figure plus an age-band selector.

What it defers, each with a reason written into the module rather than into this file:
§66(א)(2) allocation of non-personal-exertion income between spouses; §66(א)(3) attribution of
a child's income to the registered spouse; §66(ב) separately calculated property income;
§66(ג)(1)'s remaining deductions and reliefs (§§35, 45A, 47, 47A, 121A, 10, 11); §66(ג)(2)'s
favoured-individual half point, which needs §37; §66(ג)(3)'s child allowance points (נקודות קיצבה) for the
registered spouse, which need §40(א); and §66(ג)(4)'s half point under §36א. The module says that §36א's
mechanics are unavailable. That is out of date: `section-36a` is encoded, and the composed pipeline
reads it. The value, 1/2, is right.

What it lacks and does not say: see `ito-section-66-registered-spouse-route-not-encoded` and
`ito-section-41-part-year-marriage-not-encoded`.

### `ito-section-66-birth-and-maturity-year-come-from-section-40`
§66(ג)(4)(א) defines ”שנת לידה“ and ”שנת בגרות“ by reference to §40(ב)(3), which this pilot
does not encode. Birth year and maturity year are therefore child-level Boolean facts
(`child_is_in_birth_year`, `child_is_in_maturity_year`, `child_is_before_maturity_year`)
rather than being derived from a date of birth. The module says so in a `deferred_outputs`
entry and does not invent an age from which to infer a maturity year.

In the composed pipeline these facts can contradict the child's age, and nothing checks them. Age 0 with
the birth-year fact false gives 4.5 points, where §40(ב)(3) makes it 2.5. Age 18 with the maturity-year fact
false gives a mother 0, where the law gives 1/2.

### `ito-section-66-c-4-a1-election-not-applied`
§66(ג)(4)(א1) lets the mother elect to take one of a child's birth-year credit points in the
following tax year instead. The module encodes the deferrable point as a parameter and names
its own woman's selector `woman_child_credit_points_before_birth_year_election` to say plainly
that the election has not been applied; applying it needs the same mother and child connected
across two tax years, which this pilot's entity surface cannot express. The composed pipeline
allots the birth-year points in the birth year.

### `ito-section-40-not-encoded`
§40(א) (נקודות קיצבה for children, paid by the National Insurance Institute under §109 of the
1968 Law) and §40(ב) (the single-parent credit-point schedule) are not encoded. A single-parent
household therefore cannot be computed by this pilot, and the OECD TaxBEN "single parent tax
credit" of one additional point is outside its scope.

### `ito-section-121-reduced-rates-apply-to-income-not-to-a-person` — CLOSED
Was: §121(ב)(1) applies the reduced rates to "הכנסה חייבת בשנת המס מיגיעה אישית" — to income of
that character — and §121(ב)(2) withdraws them from income for which acceptable books were not
kept. Both are properties of INCOME, and the hand-authored predecessor of this pilot collapsed
them into one person-level switch, so a taxpayer with both personal-exertion and other income
was taxed wholly on one schedule.

Closed by the encoder. `il/statutes/income-tax-ordinance/section-121.yaml` derives
`reduced_rate_taxable_income` — the part of taxable income the reduced rates reach — from the
personal-exertion amount, extended to all income where the individual has reached sixty, less
the part of each requiring books that were not kept, and applies the general schedule to the
whole while crediting back the reduced-rate part. Its own fixtures exercise mixed income and
the books exception on each side. The composed pipeline supplies an employee's whole wage as
personal-exertion income, so no fixture there exercises the split, but the module does.

### `ito-section-121b-subsections-b-to-e-not-encoded`
Only §121ב(א) and §121ב(א1) are encoded, plus the §121ב(ה) definitional split that separates
capital-source income from §2(1)/(2) and personal-exertion income.

Review round 1 found the composition classifying an employment wage under §121ב(ה)'s
paragraph (2) — personal-exertion income that is NOT §2(1)/(2) income — while setting the
paragraph (1) category to zero. A salary is `השתכרות או ריווח מעבודה`, ITO §2(2)(א), so it is
paragraph (1) income. The two assignments are now the other way round. §121ב subtracts both
categories identically, so no computed figure changed; the classification did. ITO §2 is
cited for that definition and is not itself encoded — see
`data/coverage/tax-benefit-source-map.json`, `applied_without_a_module`. §121ב(ב) (no §91(ד)
advances on income bearing the additional tax), §121ב(ג) (notwithstanding any enactment) and
§121ב(ד) (the §8(ג) spreading rule) are not. The 5,385,285 ILS residential-dwelling threshold
IS encoded as a parameter, but nothing consumes it: the module's `deferred_outputs` record
that the §9(ג2) exemption interaction it belongs to is out of reach.

### `nii-section-1-paragraphs-1-and-3`
Only paragraph (2) of the הסכום הבסיסי definition is encoded — the one that governs the child
allowance. Paragraphs (1) and (3), covering maternity, work-injury, disability and residual
benefits, are not, nor is the update mechanism that follows them.

### `nii-section-68-repealed-and-unencoded-subsections`
§68(א), §68(ב) and §68(ג) are encoded. §68(ב)(1) and §68(ד)–(יא) are empty or repealed in the
captured expression and are not encoded.

### `nii-section-67-relations-are-facts`
§67 decides which parent a child is counted with. The encoding takes the household shape as
Boolean facts about one child and one "current" insured parent
(`child_has_two_parents`, `current_insured_parent_is_father`, `child_is_with_mother_alone`,
`child_has_natural_and_other_parent`, `child_is_with_current_insured_parent`,
`child_other_parent_is_insured` and `insured_parents_counting_child_in_same_period`) rather
than as relations between entities, because this pilot declares no Child entity. The last two
arrived in review round 2; the module now carries 3 rules, 7 local inputs and 13 cases. No input says
whether the current parent is the only one: see `nii-section-67-counts-a-lone-parent-s-child-with-nobody`.
The section is encoded and tested in its own module; the composed pipeline does not apply it
(below).

### `nii-section-67a-is-audited-not-enforced`
§67(א) — `לא יבוא ילד, בפרק זמן אחד, במנין ילדים של יותר מהורה מבוטח אחד` — is encoded as
`child_counting_complies_with_single_parent_limit`, which reads
`insured_parents_counting_child_in_same_period <= maximum_insured_parents_counting_same_child`.
The count on the left is **supplied by the caller**. So the rule checks the caller's own
number against the constant 1; it does not constrain `child_counted_with_insured_parent`,
which can return `holds` in the same period in which the limit judgment returns `not_holds`.
§67(א) is therefore audited, not enforced, and a caller that supplies `1` gets a tautology
back. Enforcing it needs a Child entity that both parents' modules can see.
**Resolution:** encode §67 against a Child entity once the pilot declares one; until then a
consumer must not read `child_counted_with_insured_parent` as satisfying §67(א).

### `nii-section-67a-proof-atom-has-no-excerpt`
The single proof atom on `child_counting_complies_with_single_parent_limit` carries a
`corpus_citation_path` and no `excerpt`, so nothing in the module ties that rule's formula to
statutory text even though `module.proof_validation.required` is true. Round 2's encoder run
moved the §67(א) excerpt onto the `maximum_insured_parents_counting_same_child` parameter and
did not leave one behind on the judgment. Two supervised repair rounds were spent on this
module (the per-module budget), so this is recorded rather than patched — hand-editing an
encoder module is not available.
**Resolution:** a third supervised round on §67 whenever the module is next re-encoded.

### `composition-has-no-machine-readable-assembled-marker`
`il/statutes/composed/worker-with-children-monthly-net-pipeline.yaml` is the one assembled
file here, and nothing in it says so in a form a machine reads. `module.kind: composition` —
the marker axiom-encode writes into compositions it generates itself — is rejected by the
engine on this surface: *"atomic RuleSpec module ... must not declare module.kind;
`composition` is accepted only by the composed-program surface"*. Tried in review round 2 and
reverted. The only signal is therefore the absence of an apply manifest, which is what
`axiom-encode guard-generated` reports for this file and its companion, and that report is
correct rather than a nuisance to be silenced.
**Resolution:** upstream — either accept `module.kind` on the atomic surface or give
compositions a manifest of their own kind.

### `credit-conditions-are-inputs-not-derived`
ITO §34 ("יחיד שהיה תושב ישראל בשנת המס"), §36 ("יחיד תושב ישראל") and §36א ("אשה") each state
a condition that enters as a Boolean input rather than being derived. Residence in particular
is not modelled: the Ordinance's §1 residence definition is not encoded. §36א states no
residence requirement and the encoding does not add one.

Three sections change who gets the points of §§34 and 36, and no module has them. §3א(ו) applies the Ordinance to
an Israeli citizen, as §3א(א) defines one, who lives or works in the Area, "כאילו היה תושב ישראל". It needs no
order, and a literal "not resident" for such a person loses the points. §48 lets the Minister apply
them, by order, to all or some residents of the Area who are not Israeli citizens "כאילו היו תושבי ישראל". An
editor's note in the consolidated text mentions such an order from 1995. A note is not law, and we have not
read the order, so what it gives, to whom, and whether it is in force are all unverified. §48 also lets an
order apply §§34, 36 and 37 "כולן או מקצתן" and "בשינויים המחוייבים". So the points depend on its terms: a man
covered by an order in force that applies both §34 and §36 to him unchanged has the 2.25 points of those two
sections, and under one that applies §34 alone he has its 2. A literal "not resident" gives him none of them. §48א lets the Minister cut or remove credits for a foreign worker,
"אף אם רואים אותו כתושב". We did not read the 2014 regulations under §48א.

**The composed pipeline cannot give the points of an order that applies only one of the two sections.** Its one
input `taxpayer_is_israeli_resident` feeds the rules of both §34 and §36, so the two sections together give a man
either no points or 2.25.
Under an order that applies §34 alone, neither answer gives his 2. Nor can that input express a cut in the points
of either section, which §48 ("בשינויים המחוייבים") and §48א leave room for. The two modules are separate, and each
can be asked on its own whether its points are due.
**Resolution:** find the order and the regulations, then ingest and encode what is in force. Then derive, through
the encoder, who gets the points of each section and how many, and have the composition read one answer for each.
Until then the pipeline can be right about these two sections only for a person who has the points of both in full,
or of neither.

### `composed-capstone-bounds`
The composed pipeline is bounded to: at most two children; one earner; separate calculation
(חישוב נפרד) assumed elected, which is what makes §66(ג)(4)–(5) apply. The per-child age-band
selection is written twice — `child_1_credit_points` and `child_2_credit_points` — for two
reasons: the pilot declares no Child entity and uses no relation aggregation, and §66's own
per-child selector reads a parameter table that the engine can key only once per person per
period (`evaluate_parameter`: "parameter `{name}` is indexed; query it through a derived
rule"). Every point VALUE in those two rules is imported from the §66 module; none is retyped.
The correct shape is a Child entity with `sum(children.credit_points)`, which is out of scope
here.

Annual tax is divided by twelve for presentation. That is NOT a model of the monthly
ניכוי במקור deduction rules, which are not encoded.

### `composed-capstone-does-not-apply-nii-67-or-68b-c`
The pipeline wires NII §66 (entitlement), §65(א)'s definition of ”ילד“, and the §68(א)/§1(2)
birth-order structure. It does NOT apply §67 — it assumes every counted child falls in the
modelled parent's count — and it does not apply §68(ב) (pre-June-2003 multipliers) or §68(ג)
(the income-support increment); no fixture is on income support or has a child born before
June 2003. §67 and §68 are encoded and tested in their own modules.

**This gives a wrong answer for some couples with one earner.** Three rules apply, and each asks something
different:
* Counting, §67(ב): a child who lives with both parents counts with "האב המבוטח".
* Entitlement, §66: an insured parent whose income is liable to the additional tax has no right to the
  allowance.
* Payment, §69(א): "קצבת ילדים תשולם לאם", unless the child is with the father alone and he is entitled.

Example: the mother is the only earner, at 74,000 a month in 2026. The father has no income. Both live in
Israel with their children of 2 and 8, and both are insured for this chapter. The children count with the
father, and no income of his is liable to the additional tax. So the words of the law give the allowance, and
it is paid to the mother: 173 + 219 = 392 a month at the 2026 amounts the fixtures supply. The pipeline tests
the income of the parent it models, the mother, and gives 0. If the father is the only earner, both give 0.

This follows the words of the law only. Whether the Institute applies the exclusion at all, and to which
parent, is not known: see `child-allowance-surtax-exclusion-vs-oecd`.

The pipeline also adds the allowance to the net pay of a father it models, though §69(א) pays it to the mother
of a child who lives with both. If the right to the allowance and its amount are correct, this moves money between
the parents and leaves the household's total unchanged. The pipeline can also get the right itself wrong, as in the
example above, and then the total is wrong too. That can happen when the father is the earner: at 60,000 a month,
720,000 a year, he is below the indexed threshold of 721,560 and the two children of the example bring 392 a month.
The pipeline starts the additional tax at 640,000, so it charges 2,400 for the year and gives no allowance: see
`additional-tax-threshold-is-the-statute-s-nominal-figure`.

Running the pipeline once for each parent would count the allowance twice if both runs pass the §66 test: both
parents are insured, as §65 defines it, and neither has income liable to the additional tax. In the example with
the mother as the only earner, only the father's run passes, so it would be counted once. Two runs are outside the pipeline's bound of one earner in any case.
**Resolution:** correct §67 first, then have the composition ask for the counting parent's income and pay
the parent §69 names.

### `nii-section-65-child-definition-partial`
Review round 1 found the capstone counting every supplied child for the monthly allowance
regardless of age, so a 19-year-old drew 219 ILS a month that NII §65(א) does not allow. The
pipeline now derives `child_N_is_a_child_under_section_65` from the child's age and presence,
against the section's own words — `ובלבד שהילד נמצא בישראל ולא מלאו לו 18 שנים` — and reads
the §68(א)/§1(2) birth-order amounts against `children_in_parent_child_count` rather than
against `number_of_children`. That keeps the monthly allowance count separate from the annual
ITO §66(ג) credit-point ladder, which has its own age bands and asks nothing about presence.

What is still partial:
* **§65 is not encoded as a module.** It is the definition section for the whole
  child-allowance chapter, and no `il/statutes/national-insurance-law-1995/section-65.yaml`
  exists. The condition is applied inside the composition, with a verbatim proof atom against
  the provision, because the pilot declares no Child entity and the test has to be asked once
  per child — the same constraint that makes `child_N_credit_points` repeat the §66(ג) ladder.
* **the definition's other limb is not modelled.** §65(א) also admits a child the insured
  maintains without being its parent, on conditions set in regulations that are not in the
  corpus.
* **§65(ב) is not modelled.** A child out of Israel for up to three months is still treated as
  in Israel, and the Institute may extend that. `child_N_is_present_in_israel` is supplied as
  a conclusion for the month; the three-month arithmetic is not computed.
* **the age input does not name a day.** The allowance reads `child_N_age_at_month_years`, a second age
  beside the tax-year age `child_N_age_years`. It does not say on which day of the month. Under §72(א) the
  allowance runs to the end of the month in which the child turns 18: see
  `nii-child-allowance-months-and-neighbouring-rules-not-encoded`.
**Resolution:** encode §65 through the encoder and give the composition a Child entity, so the
definition is imported per child instead of repeated.

### `schedule-j-2025-2026-deduction-heading-still-says-60-percent-of-the-average-wage` — `divergent`
In the corpus text of לוח י׳, the temporary 2025–2026 table heads the upper employee-deduction column
(טור ד׳) "על חלק השכר העולה על 60% מהשכר הממוצע". Every other column of that table (all six טור ג׳
columns and טור ד׳'s lower column), and every column of the permanent table, reads "מדרגת הגבייה
המופחתת כהגדרתה בסעיף 334(א)". The encoded `schedule-j/sign-1` carries the
heading as `temporary_employee_deduction_upper_band_average_wage_share` (0.60, from 2025-01-01).
Read literally, that heading would levy nothing on the part of the wage between the bracket (7,703) and
60% of the average wage for contributions (13,769 from 01.01.2026 on the Institute's average-wage
page; × 0.6 = 8,261.40), and 7% above it. For a
₪15,000 wage that is ₪551.81 instead of ₪590.90. (This entry used to take the wage in the page's §1 row,
13,566. Contributions use the §2 row: 60% of its 2024 figure, 12,536, is the 7,522 of §334.)
Nothing in this repository reads that parameter, and the heading is probably not the law in
force, for two reasons. First, the official gazette:
ספר החוקים 3384 (27 March 2025), חוק להשגת יעדי התקציב וליישום המדיניות הכלכלית לשנת התקציב 2025 (תיקוני חקיקה), §19(6)
(National Insurance Law amendment no. 256), replaces
"60% מהשכר הממוצע" with "מדרגת הגבייה המופחתת כהגדרתה בסעיף 334(א)" "בלוח י׳, בכל מקום" (in לוח י׳,
everywhere), and §21 brings that chapter into force on 1 January 2026. The words the consolidation prints
in the other cells are exactly that replacement text. Second, the National Insurance Institute applies
the bracket to both bands (its employee-rates page: reduced rate up to 7,703, full rate above it). Both
sources outrank a secondary consolidation. One point is not settled: §20 of the same law amends the
temporary table's own text (in Amendment 252's §7) and does not repeat the replacement there. Whether
§19(6)'s "everywhere" reaches the temporary table is a question for the consolidation's maintainers.
The gazette was captured by the pilot (`ops/il-lane/sources/amend-278-282-budget-2025-law-sefer-hachukim-3384.pdf`,
fs.knesset.gov.il, sha256 `eba7e1fa…`). The Institute's two pages are captured beside it, each with a
provenance record: `btl-employee-contribution-rates.html` (sha256 `d4e5cbce…`) and
`btl-average-wage.html` (sha256 `781ee526…`). None of the three is carried in this repository.
**Resolution:** settle the reading with the Open Law Book's maintainers, correct the consolidation or the
encoding, and re-encode לוח י׳.

### `schedule-j-rows-do-not-sum-to-printed-totals` — explained by the gazette
Each column of לוח י׳ lists a rate per insurance branch and a printed total, ”סך הכל“. In the corpus text,
three columns' branch rows do not add up to that total:

| Column | Branch rows sum to | Printed total | In |
|---|---|---|---|
| טור ג׳, employee, above the bracket | 14.39 | 14.50 | both tables |
| the same, at the 2024–2027 work-injury rate | 14.49 | 14.60 | both tables |
| טור ד׳, deduction from the wage, above the bracket | 4.67 | 7.00 | both tables |
| טור ג׳, employee, up to the bracket | 4.16 | 3.85 | the permanent table (the 2025–2026 table's rows do sum, to 5.55) |
| the same, at the 2024–2027 work-injury rate | 4.26 | 3.95 | the permanent table |

The encoding mirrors the text, branch tables and totals as printed, so the encoded `schedule-j/sign-1`
breaks the identity exactly where the text does, and that is intended. Every other column sums
exactly. Nothing computed here reads a branch row: the pipeline reads only the totals, and those are
the rates the National Insurance Institute publishes for an employee (1.04% and 7% withheld; 5.55% and
14.6% in all). Checked by `ops/il-lane/contributions/pipeline/schedule_j_identity.py` over the encoded
module, and by summing the corpus text directly.

**Cause.** The totals are right and seven branch rates are not. Six of them are rates that
the acts printed for earlier periods. We read the acts on the page images of ספר החוקים:

| Column | Branch | Consolidation | Gazette | Source of the gazette's rate | Where the acts print the wrong rate |
|---|---|---|---|---|---|
| טור ג׳, employee, above the bracket, both tables | Unemployment | 0.33 | 0.37 | ס״ח 2382, p. 756 | 2014, ס״ח 2429, p. 266 |
| the same | Insolvency | 0.04 | 0.06 | the same | the same |
| the same | Long-term care | 0.28 | 0.33 | the same | the same |
| טור ד׳, deduction above the bracket, both tables | Old age and survivors | 1.52 | 3.85 | ס״ח 2023, p. 813 | only for another column: up to the bracket for an employee, same page |
| טור ג׳, employee, up to the bracket, permanent table | Maternity | 0.16 | 0.15 | ס״ח 2023, p. 813 | August 2009 to March 2011, ס״ח 2203, p. 259, and 2008, ס״ח 2023, p. 812 |
| the same | Children | 1.47 | 1.32 | the same | the same |
| the same | Old age and survivors | 1.67 | 1.52 | the same | the same |

With the gazette's rates every column adds up to its printed total. No act was found that brings the wrong
rates back. Every other rate in the two tables was compared with the acts, and none differs. Orders in
קובץ התקנות were not searched.

The National Insurance Institute's rates agree. Its
[employee-rates page](https://www.btl.gov.il/Insurance/Rates/Pages/%D7%9C%D7%A2%D7%95%D7%91%D7%93%D7%99%D7%9D%20%D7%A9%D7%9B%D7%99%D7%A8%D7%99%D7%9D.aspx)
prints a rate for each group of employees. For the groups used here it includes the health rate, 5.17.
Comparing groups that seem
to differ by one branch gives three of the gazette's rates above the bracket: 17.36 − 16.99 = 0.37 for
unemployment, 7.29 − 7.23 = 0.06 for insolvency and 7.62 − 7.29 = 0.33 for long-term care. The fourth comes by
subtraction, from the employee's own share for a person of 67 to 70 without a pension: 10.03, less health
(5.17), maternity (0.87) and long-term care (0.14), is 3.85. The page does not
say which branches a group pays for, so this supports the gazette's rates and does not prove them.

**What it touches.** The branch rates of `schedule-j/sign-1`. No merged file reads them. An encoding of §337
by branch, or of §351, would.
**Resolution:** give the gazette's rates to the encoder run of לוח י׳. From release `il-rulespec-2026-12-25` on, the corpus
marks the wrong lines (`source_defects`), but the encoder does not read such marks.

### `nii-section-342-e-names-an-old-column`
In the consolidation, §342(ה)(3) and (4) speak of deduction at the rate in "טור ה׳ בלוח י׳". That is the
Treasury's column. ס״ח 2023, §66(3), p. 809, changed both to "טור ד׳", the column of deductions from the
wage, from 1 January 2006. No later act listed for the section changes it back. The module for §342
defers §342(ה), which is about regulations for people with more than one employer, and computes nothing from it.
**Resolution:** use the gazette's column if they are encoded.

### `schedule-j-treasury-column-is-kept-as-printed`
טור ה׳ of לוח י׳ is headed "הקצבת אוצר המדינה לפי סעיף 32(ג1)" and prints no unit. §32(ג1)(1) says the
Treasury's monthly amounts "יחולקו בין ענפי הביטוח השונים כאמור בלוח י׳", so the column is how that
allocation is split among the branches, not a rate on anyone's income. The module defers the column as
rates and keeps the figures as the table prints them (`treasury_allocation_table_figures_by_branch`,
`treasury_allocation_table_total`: 0.09 … 0.25; 0.67), typed Decimal with no unit claimed. Nothing in
this repository reads them. The module's deferral reason says §32(ג1) "is not supplied"; that means it was
not in the encoder's context. §32 is in the corpus.
**Resolution:** encode §32(ג1) and express the column as the split it is.

### `nii-section-334-rate-of-rise-floor-is-an-interpretation`
§334(א) updates the 7,522 each 1 January "לפי שיעור עליית המדד" (2026–2028) and "לפי שיעור עליית השכר
הממוצע" (from 2029). The module wraps each ratio in `max(1, …)`, so the bracket never falls, and says so
in the rule's `source`: "rate of rise" is read as excluding a decrease. The text does not address a fall
in the index or the wage, so this is a disclosed reading, not a grounded figure. The module also switches
from the 7,522 base to the previous year's bracket on 2027-01-01. The text prints no such date; it
follows from 2026 being the first update under paragraph (1).
**Resolution:** check how the Institute treated the bracket in a year the index fell, and encode that.

### `nii-section-334-ceiling-differs-from-the-published-figure` — `unexplained`
§334(א)(1) raises the 7,522 "לפי שיעור עליית המדד". The module divides one index level by the other
and rounds nothing. With the levels the Bank of Israel publishes, 101.2104 for November 2024 and 103.6
for November 2025, it gives 7,699.59 for 2026. The National Insurance Institute prints 7,703. No
source we found accounts for the difference. `unexplained`.

A hypothesis, not a cause: the Institute may round the rise to one decimal before it uses it. It
prints the rise as 2.4%, and the levels give 2.361%. By our calculation 7,522 raised by 2.4% is
7,702.5, which rounds to 7,703. The same 2.4% takes the Institute's 2025 basic amounts of 10,139 and
10,268 to 10,382 and 10,514, the amounts it prints for 2026. The unrounded rise would give 10,378 and
10,510. The year before fits too: the Institute prints 9,930 for 2024, 10,268 for 2025 and a rise of
3.4%. 9,930 raised by 3.4% is 10,267.6, and by the full 3.4253% it is 10,270. The child allowance
amounts fit either rise. The text of §334 does not mention rounding.
**Resolution:** find the rule or practice that sets the published amount. If it is law, encode it. If
not, keep §334 as the text has it and encode the Institute's ceiling as a policy amount.

### `schedule-k-monthly-minimum-and-section-348-b`
Three loose ends. The first two are about the employee's minimum insurable income (לוח י״א פרט 1, "לחודש –
סכום השווה לשכר מינימום של החודש הראשון ברבעון").
* `schedule-k/sign-1#employee_monthly_minimum_insurable_income` returns the minimum wage for item 1 and
  0 for items 2 to 4. The text sets no monthly minimum for those items, which is not the same as a
  minimum of zero.
* `section-348` was encoded before לוח י״א gained that rule, and only its import hashes were repaired
  afterwards. Its deferral of §348(ב) still gives as its reason that the schedule "exports quarterly and
  annual minima, but no applicable monthly minimum". That reason is no longer true. Its deferrals of
  §348(ד) and (ה), which need item 3's minimum, still are.
* The quarterly maximum and minimum of לוח י״א are declared with a monthly period. The figures are right for a
  quarter, but a caller who adds up twelve months counts each quarter three times.
**Resolution:** re-encode לוח י״א so the monthly minimum exists only for item 1, then re-encode §348
against it so §348(ב) is encoded for an employee.

### `nii-schedule-a1-part-d-not-encoded`
§342(ג)(2) stops the employee deduction for a woman at "the age set for her, by her birth month, in Part D of
Schedule A1" (לוח א׳1 חלק ד׳, ”גיל הזכאות לקצבת אזרח ותיק לנשים לפי חודש לידתן“, 65 for the oldest cohorts,
rising to 70 for every woman born in May 1950 or later). Part D is in the corpus (`schedule-a1/sign-4`) but is
not encoded. Three encoder attempts were blocked by the numeric-grounding check. The rows are ranges of birth
months named in Hebrew ("ספטמבר 1939 עד אפריל 1940"). A month number taken as input is a literal the text does
not print. Asked instead for a Hebrew month-name input and a direct if/else chain, the model twice built a numeric
cohort index, and this build's embedded-literal repair lifted the index values into parameters that cannot be
grounded either. Its absence is one reason the encoder deferred §342(ג)(1), the employee
deduction (`section-342/c/1#employee_wage_deduction`), in all four rounds that ran; the deduction's rates are
encoded in `schedule-j/sign-1`. The findings files are
`ops/il-lane/contributions/review/nii-schedule-a1-part-d-findings{,-r2,-r3}.md`.
**Resolution:** encode Part D with an encoder whose grounding accepts month ranges named in Hebrew, or whose
selector handling does not lift structural indexes into parameters.

### `no-contributions-so-net-is-not-take-home-pay`
The employee's National Insurance and health contributions are not encoded, so
`monthly_net_income_ils` is net of income tax and inclusive of child allowance ONLY. **It is
not take-home pay and must not be presented as such.**

Israel splits the employee's payroll deduction between two acts: the National Insurance Law's own
rate table (לוח י׳, `il/statute/national-insurance-law-1995/schedule-j/sign-1`) and the National
Health Insurance Law 1994 §14. The corpus has held both since release `il-rulespec-2026-09-29`. What is
missing is the encoding of §14 and of the deduction, not the current source text. January 2025 is
the exception: the Institute's circular prints a full health rate of 5.16% for that month, and no
provision text in the corpus gives it. Editorial notes do, and from release `il-rulespec-2026-12-25` on the
row's `effective_basis` does too. Encoding one without the
other would produce a figure that looks even more like take-home pay than a figure that deducts
neither, so this repository deducts neither and says so.
**Resolution:** encode the National Health Insurance Law 1994 §14 and NII §342(ג)(1), and wire
both into the pipeline in the same change. For January 2025 first ingest the provision that set
5.16%.

Also not encoded: the pension-contribution credit (§45א), מס הכנסה שלילי (EITC), ITO §40's
single-parent and נקודות קיצבה schedules, and every other instrument.

## Oracles

### `no-executable-oracle`
Nothing in this repository is machine-compared against an external model as it runs. Since
2026-12-23 a scorer compares the modules with figures that official sources state, including a
few recorded runs of the National Insurance Institute's public calculators; see
[official cases](official-cases.md).
`oracle-coverage-pending.yaml` lists 151 outputs as not yet classified, and claims no coverage. The
OECD TaxBEN Israel description is a narrative policy description read by a human; the TaxBEN
web calculator and the Tax Authority simulator (`secapp.taxes.gov.il/srsimulatorNZ`, linked
from the consolidated text of §121) are candidate oracles and are NOT wired. No fixture here
was produced by any of them.

A hand comparison against the TaxBEN description WAS done, and is reported in full in the pull
request. What it found:

* **Agrees**: the 84,120 and 120,720 bracket edges; the 560,280 edge at which 47% begins; the
  rates 10 / 14 / 20 / 31 / 35 / 47; the 2.25 basic credit points, which this encoding reaches
  as §34's two plus §36's quarter from two separate provisions; §36א's further half point for a
  woman; and every rung of both §66(ג) child ladders — 2.5 / 4.5 / 3.5 / 2.5 in the early
  years, then 2 for the mother against 1 for the father, and 0.5 against nothing in the
  maturity year.
* **Differs**: the 20%→31% and 31%→35% edges (TaxBEN 193,800 / 269,280, encoded 228,000 /
  301,200), because ITO amendment 288 widened those bands with effect from 1 January 2026 and
  this repository encodes only that expression; and the point at which the additional tax begins
  (TaxBEN's 50% band above 721,560, encoded from the 640,000 §121ב prints), because nothing
  here computes indexation.

The band edges differ because the years differ: see `corpus-holds-one-expression-per-provision`. The
additional-tax difference is a wrong answer in the encoding: see
`additional-tax-threshold-is-the-statute-s-nominal-figure`. The credit-point VALUE (2,904) is
absent from that comparison on purpose: it is supplied FROM TaxBEN, and a number taken from a
reference cannot then check the encoding.
