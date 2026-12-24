# Encoding gaps

What this pilot does not do, could not verify from primary law, or verified against
something weaker — as far as its own review rounds have found. This is a record of
known gaps, not a proof that no others exist; review round 2 added four entries below
that two earlier rounds had missed. A divergence from a reference is first recorded here as
`unexplained` with both numbers, and the entry names a cause once one is established. For the
official published cases, the [scoreboard](official-cases-scoreboard.md) gives both numbers for
every miss. No issue is ever filed against an external reference.

## How the content was produced, and what is provisional about that

### `bootstrap-encoder-ref` — the encoder is a local build, not a released one
Every atomic module here was produced by `axiom-encode encode <citation> --backend codex
--apply`, but not by a released axiom-encode. The pinned ref hard-requires a **signed corpus
release** for the jurisdiction it is encoding, and no `il-rulespec-*` release exists. The only
refs that can encode without one predate the current engine CLI. The base is ref `55beb160`, the
last ref that reads roots from `AXIOM_RULESPEC_REPO_ROOTS`, plus fixes made in this pilot,
each carrying a deliberately four-part version so it can never be read as an upstream
three-part release.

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
**Resolution:** re-encode every citation at the pinned ref after the release
`il-rulespec-2026-09-06` is cut, signed and registered, and diff the output against what is
here.

### `manifests-locally-signed` — the apply manifests carry a throwaway signature
Apply manifests are HMAC-SHA256 signed under key id `axiom-encode-apply-v1`. The key used here
was generated locally for this pilot, is not committed, and is known to no shared keyring. The
manifests are therefore honest records of what ran — run id, model, encoder commit, prompt
digest, applied-file digests, and the chain of superseded runs — but their signatures verify
against nothing anyone else holds. This is exactly why
`.github/workflows/repository-checks.yml` keeps `run-generated-guard: false`, and why the
workflow says so in a comment rather than leaving it unexplained.
**Resolution:** the Path R re-encode at the pinned ref produces manifests signed with the real
key, and turns the guard on in that same PR.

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
No YAML in `il/statutes/` was edited by hand. Where a generated module was wrong, the defect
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
ITO §33א and NII §1 have empty companion files. That is not an omission: the encoder empties
them. `_try_repair_generated_parameter_only_companion_tests_for_apply` in `axiom_encode.cli`
deletes the cases of any module whose rules are ALL `kind: parameter` and whose cases assert
only those parameters, on the view that a case restating a constant proves nothing the module
does not already say. Findings files cannot change it — the repair is deterministic and runs on
every apply.

The consequence, stated plainly: **the 504 ILS credit point and the 150 / 188 / 140 child-
allowance base amounts are not exercised by a companion case in their own modules.** They are
exercised where they are consumed: the composed pipeline's fixtures assert the §1 base amounts
through `statutory_nominal_monthly_child_allowance_ils`, and every proof atom on those
parameters is checked verbatim against the corpus body.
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

### `no-signed-corpus-release` — the pilot is anchored to an ingest branch
Every proof excerpt here resolves against the Israel corpus ingest
(`axiom-corpus`, branch `ingest/il-taxben-pilot`), which is the source of record for provision
text: the encoder read the provisions from it, and the excerpts are verbatim NFC substrings of
its bodies. What does not exist is a **signed, immutable release**. Until
`il-rulespec-2026-09-06` is cut, signed and registered, an excerpt is checked against a branch
that can still be edited.
**Resolution:** cut and sign the release, bind `.axiom/toolchain.toml` to it in a dedicated
PR, and re-run the shipped validators.

### `no-source-sha256-pins` — the modules pin a citation path, not a digest
Each module declares `source_verification.corpus_citation_path` and no `source_sha256`. That
is what the encoder writes when it resolves a citation out of a corpus checkout rather than
out of a signed release: there is no release digest to pin to. `axiom-encode
check-source-staleness`, the only command that reads a pin, therefore has nothing to check
here.
**Resolution:** the pins arrive with the release, in the toolchain PR.

### `validators-not-run-as-shipped` — `validate` and `proof-validate` are gated
Both require `.axiom/toolchain.toml` and a signed corpus release, neither of which can
honestly exist yet. What WAS run, with the commands, is in the pull request body and
reproduced by `ops/il-lane/encoder-regen-v2/checks/`:
* the encoder's own `axiom-encode test` over every companion file, against an engine build
  carrying the ILS currency seed;
* `axiom_encode.harness.proof_validator.validate_rulespec_proofs` with
  `require_policy_proofs=True`, from the PINNED validator ref, invoked directly with the
  corpus ingest bodies as `source_texts` — the same validator CI will run, differing only in
  where the provision text comes from;
* `find_missing_money_proof_atoms` from the same ref.
Every module was additionally gated by the encoder before it was written: `--apply` installs a
file only after the full ValidatorPipeline — compile plus CI plus proof validation — passes on
it inside a policy overlay, and a module that fails is refused with
`apply=blocked_validation:<the failing check>`. Several run logs show `ci=no` on the raw
generation followed by `outcome=apply_applied`: that is the encoder's own deterministic repair
pass fixing the generation and the repaired file then passing the overlay gate. Each repair is
named in the run log (`apply=auto_repaired_<name>:<rules>`).
**Resolution:** run all three as shipped after the toolchain PR.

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
  the pre-288 amounts are not in this repository's corpus.
* **the composed pipeline** — every version `2026-01-01`, because it imports §121 and so
  cannot answer an earlier period however its own rules are dated.
* **ITO §120ב** — `2025-01-01`, because §120ב(ה)(1) names the tax years it suspends
  indexation for.

`tests/test_fixture_periods_are_in_force.py` is the standing guard: no companion case, in any
module, may be dated before the commencement of a rule it asserts — including rules in other
modules it imports.
**Resolution:** take commencement from the gazette act for every remaining amendment and
version those modules the same way.

### `corpus-holds-one-expression-per-provision`
The Israel ingest holds a single expression of each provision: the Income Tax Ordinance as of
2026-06-08 and the National Insurance Law as of 2026-06-15, each the consolidation's own
"נוסח עדכני נכון ליום" date. **This pilot therefore speaks for the current text and cannot
speak for an earlier year.** The consequence that matters is ITO §121: the bands encoded here
— 84,120 / 120,720 / 228,000 / 301,200 / 560,280 — are the current expression, which ITO
amendment 288 produced with effect from 1 January 2026. Read precisely, because the looser
statement was in this file until review round 2: ס״ח 3511 פרק ג׳ §5 replaces FOUR figures —
§121(א)(1)'s amount with 301,200, §121(א)(2) with `מ־301,201 ... עד 560,280 ... 35%`,
§121(ב)(1)(ג)'s upper edge with 228,000, and §121(ב)(1)(ד) with `מ־228,001 ... עד 301,200 ...
31%`. It does NOT touch 84,120, 120,720 or the 10/14/20/47% rates, which are older text this
act left alone. What dates the whole module to 2026-01-01 is that the corpus holds one
expression and §6 commences the act that produced it — not that every figure in it is
amendment 288's work. The 2025 schedule (193,800 / 269,280 in the middle bands)
is a different text and is not in the corpus, so no fixture in this repository computes a 2025
liability, and the OECD TaxBEN Israel 2025 table is not a like-for-like comparison for the
middle of the schedule. Since review round 1 the §121 module *says* so: its versions commence
2026-01-01 and an earlier request finds no version in force. See
`effective-from-is-not-commencement`.
**Resolution:** ingest the earlier expressions and encode the years separately.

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

These cannot both describe the same operative rule. Nothing in the captured material resolves
it: whether the exclusion was ever brought into force, suspended, or is administered
differently cannot be determined from the snapshots, and the pilot does not have the amending
act's commencement clause. `unexplained`.

The pilot **encodes what the captured statutory text says**, and the composed pipeline's
high-earner fixture turns on it. That fixture demonstrates the encoded provision, not a
verified description of what the National Insurance Institute pays. Do not present it as the
latter.
**Resolution:** obtain the commencement and implementation history of תשע״ג־3 from the gazette
and from an Institute publication.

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
rounding matters. The rounding is inferred from the printed amounts; §1 does not state it.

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

The encoded rule still gives 98, because it reads the 140. That is the gap in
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
| `credit_point_value_for_tax_year_ils` | ITO §33א: 504 ILS (`tax_credit_point_amount`) | 2,904 | OECD TaxBEN Israel 2025 — a reference, not a source of law. The Tax Authority's guide to the 2025 return prints the same 2,904, and the Authority's payroll booklet for 2026 prints 242 a month, which is 2,904 a year by our calculation |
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
**Resolution:** encode §120ב(א)–(ד) and drive it from a captured index series.

## Narrowings inside the encoded sections

### `ito-section-66-what-is-and-is-not-executable`
§66 is the largest module in the pilot and the one that took the most rounds. What it
executes: the §66(א)(1) separate-calculation judgment for a non-registered spouse, including
the pension limb and its five-preceding-years alternative and the §66(א)(1)(א)–(ג) conditions
on a shared income source; the §66(ג)(1) composition of §34's and §36's credit points into the
separate calculation; and both child credit-point ladders, §66(ג)(4)(א) for the woman and
§66(ג)(5) for the man, as a named parameter per printed figure plus an age-band selector.

What it defers, each with a reason written into the module rather than into this file:
§66(א)(2) allocation of non-personal-exertion income between spouses; §66(א)(3) attribution of
a child's income to the registered spouse; §66(ב) separately calculated property income;
§66(ג)(1)'s remaining deductions and reliefs (§§35, 45A, 47, 47A, 121A, 10, 11); §66(ג)(2)'s
favoured-individual half point, which needs §37; §66(ג)(3)'s registered-spouse pension points,
which need §40(א); and §66(ג)(4)'s reference into §36א's own mechanics.

### `ito-section-66-birth-and-maturity-year-come-from-section-40`
§66(ג)(4)(א) defines ”שנת לידה“ and ”שנת בגרות“ by reference to §40(ב)(3), which this pilot
does not encode. Birth year and maturity year are therefore child-level Boolean facts
(`child_is_in_birth_year`, `child_is_in_maturity_year`, `child_is_before_maturity_year`)
rather than being derived from a date of birth. The module says so in a `deferred_outputs`
entry and does not invent an age from which to infer a maturity year.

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
arrived in review round 2; the module now carries 3 rules, 7 local inputs and 8 cases. The
section is encoded and tested in its own module; the composed pipeline does not apply it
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
* **age is supplied annually and read monthly.** `child_N_age_years` is one number for the
  case, so a child that turns 18 mid-year changes state at the start of the modelled month
  rather than on its birthday.
**Resolution:** encode §65 through the encoder and give the composition a Child entity, so the
definition is imported per child instead of repeated.

### `schedule-j-2025-2026-deduction-heading-still-says-60-percent-of-the-average-wage` — `divergent`
In the corpus text of לוח י׳, the temporary 2025–2026 table heads the upper employee-deduction column
(טור ד׳) "על חלק השכר העולה על 60% מהשכר הממוצע". Every other column of that table (all six טור ג׳
columns and טור ד׳'s lower column), and every column of the permanent table, reads "מדרגת הגבייה
המופחתת כהגדרתה בסעיף 334(א)". The encoded `schedule-j/sign-1` carries the
heading as `temporary_employee_deduction_upper_band_average_wage_share` (0.60, from 2025-01-01).
Read literally, that heading would levy nothing on the part of the wage between the bracket (7,703) and
60% of the §1 average wage for contributions (13,566 from 01.01.2026 on the Institute's average-wage
page; × 0.6 = 8,139.60), and 7% above it. For a
₪15,000 wage that is ₪560.34 instead of ₪590.90.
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

### `schedule-j-rows-do-not-sum-to-printed-totals` — `unexplained`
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
**Resolution:** compare the consolidation's table with the gazette text of לוח י׳ and its amendments,
and correct whichever is wrong.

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
Two loose ends around the employee's minimum insurable income (לוח י״א פרט 1, "לחודש – סכום השווה לשכר
מינימום של החודש הראשון ברבעון").
* `schedule-k/sign-1#employee_monthly_minimum_insurable_income` returns the minimum wage for item 1 and
  0 for items 2 to 4. The text sets no monthly minimum for those items, which is not the same as a
  minimum of zero.
* `section-348` was encoded before לוח י״א gained that rule, and only its import hashes were repaired
  afterwards. Its deferral of §348(ב) still gives as its reason that the schedule "exports quarterly and
  annual minima, but no applicable monthly minimum". That reason is no longer true. Its deferrals of
  §348(ד) and (ה), which need item 3's minimum, still are.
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
Health Insurance Law 1994 §14. The pinned release `il-rulespec-2026-09-29` holds both. What is
missing is the encoding of §14 and of the deduction, not the current source text. January 2025 is
the exception: the Institute's circular prints a full health rate of 5.16% for that month, and the
release has it only in an editorial note. Encoding one without the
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
`oracle-coverage-pending.yaml` declares a ceiling of 0 rather than overstating coverage. The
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
  the corpus holds only that expression; and the point at which the additional tax begins
  (TaxBEN's 50% band above 721,560, encoded from the 640,000 §121ב prints), because nothing
  here computes indexation.

Every difference is a fact about the statute or about what the corpus holds, not a defect in
either the description or the encoding — see `corpus-holds-one-expression-per-provision` and
`additional-tax-threshold-is-the-statute-s-nominal-figure`. The credit-point VALUE (2,904) is
absent from that comparison on purpose: it is supplied FROM TaxBEN, and a number taken from a
reference cannot then check the encoding.
