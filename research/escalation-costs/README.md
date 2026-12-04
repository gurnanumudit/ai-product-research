# When is AI escalation worth the cost?

A portable, offline reproduction of the numerical comparisons used in the accompanying escalation article. It recomputes policy results from 272 sanitized per-question records across DSBench, DataBench and HiTab. It does not generate answers, rerun models, grade text or infer missing judgments.

## Run

Python 3.11 or newer; standard library only. The checked exhibit was generated with Python 3.11.15.

```sh
cd research/escalation-costs
python3 reproduce.py
python3 -m unittest discover -s tests -v
```

The first command writes `artifacts/exhibits.json`, including 18 primary policy comparisons, full assigned-frame results, DataBench scoring sensitivity, cost components and 10,000 count-matched random draws per policy/scoring regime. Default seed: `310560`. No network, API keys or original benchmark checkout is needed. A quick exploratory run can use `--draws 100`; it will not reproduce the checked 10,000-draw exhibit. Use `--output` to save a separate result.

## What is implemented

`metrics.py` implements fixed answer selection, correct/wrong/nonanswer/malformed/unknown partitions, detection recall and precision, false flags, actual wrong-answer rescues, delivery rescues, regressions and unknown transitions. It adds the required role costs for each policy and generates random routing masks without consulting correctness. `reproduce.py` verifies the observation checksum and computes the exhibits. The tests use invented edge cases and accepted cohort checks; aggregates are not substituted for row-level calculations.

The exported observations contain accepted numerical judgments and the already-frozen routing masks. This reproduces the **numerical analysis**, not the original source-verification model calls or collection infrastructure. It cannot independently audit the answer keys from these sanitized data.

The policies are:

- **Luna:** keep the original Luna answer.
- **Rule 1:** escalate on delivery/execution problems or unresolved controller rejection, reaching eight dispatched model calls, or an earlier failed/timed-out tool. Required missing operational evidence stays unknown.
- **Narrow:** Rule 1, plus a verifier finding a contradiction on either source agreement or answer support, or being unable to verify answer support.
- **Broad:** narrow, plus uncertainty about source agreement—the task interpretation and proposed method derived from the source.
- **Ask Luna:** Rule 1, plus an isolated Luna request to escalate its answer.
- **Sol:** use the saved Sol answer for every question, with Sol-only costs.

The source-checking policies first construct a source-only task/method contract, then check the candidate against it. Source agreement and answer support are separate axes. Once a route is true, the policy selects Sol even when Sol is worse or unknown; there is no oracle choice. Narrow and broad both pay for the source contract and verifier on every included row, not just flagged rows.

See [WORKFLOW.md](WORKFLOW.md) for the role sequence, exact prompt excerpts and original implementation hashes. `routing.py` demonstrates the pure predicates with invented schema-boundary tests; it is separate from the numerical replay using frozen masks.

## Keep the denominators visible

| Dataset | Assigned | Main cost/routing comparison | Scoring qualification |
|---|---:|---:|---|
| DSBench | 132 | 128 operationally complete checker records | Outcome unknowns remain inside the 128 |
| DataBench | 90 | 87 operationally complete checker records | Native scoring primary; strict typed sensitivity separate |
| HiTab | 50 | All 50 | 41 source-qualified; nine unresolved always unknown |

All assigned rows remain in `all_assigned`; operationally incomplete rows are never silently dropped there. The main DSBench/DataBench comparison puts every policy on the same completed cohort, avoiding comparison against a larger standalone-solver sample. Operational completion does not imply the answer can be graded.

HiTab costs and route counts include all 50. Its headline score is a fixed-key match count among 41 qualified questions, with nine unresolved questions explicitly retained as unknown. Do not report its all-50 costs as costs for 41 questions. HiTab's `wrong` state means a **fixed-key nonmatch**, not a proven reasoning error: Luna's 11 nonmatches comprised six sign-only cases, four clear quantity errors and one likely scope error. Sol's seven remaining nonmatches were sign-only in the source audit. This package preserves the fixed judgments; it does not award post-hoc correctness.

## Cost interpretation

All amounts are integer USD nanos: divide by 1,000,000,000 for dollars. Solver costs are historical attribution; checker costs are conservative valuations of the recorded calls. Actual provider invoices and credit deductions are unknown. These are overlapping hypothetical policy allocations, not additive physical bills and not a controlled price comparison across providers, times or cache states.

| Policy | Included roles |
|---|---|
| Luna | Luna |
| Rule 1 / random | Luna + selected Sol |
| Narrow / broad | Luna + source contract + verifier + selected Sol |
| Ask Luna | Luna + self-request + selected Sol |
| Sol | Sol only |

An unknown route or required cost makes that row's policy cost unknown. A cohort total is null when any row cost is unknown. `identified_row_cost_nano` and `components_identified_rows_nano` sum only rows whose entire policy cost is identified; they are not a claim that partial liabilities are zero. Cost per confirmed correct answer uses the same cohort and is null when the total is unknown. Neither selected-Sol costs alone nor fewer Sol calls establish savings: checking has a cost too.

## Random comparison

For each target policy, keep all mandatory Rule 1 flags and randomly select enough additional questions to match its total escalation count. Use only operationally eligible route records, **without filtering by key availability or correctness**. HiTab's unresolved questions remain in that pool. Each target starts the same seeded generator, with 10,000 draws.

This is count-matched, not dollar-matched. Random does not pay for the verifier. `q025` and `q975` describe the fixed-sample randomization distribution, not a population confidence interval or a fresh validation result. Full-frame DSBench/DataBench random costs are unknown because excluded operational rows have unknown routes; the generated correct-count distributions still retain those rows as unknown.

## Data and provenance

`data/observations.json` exports synthetic row labels, operational/source qualification flags, accepted numerical judgment states, format-validity flags, four route masks and five role costs. It excludes original question identifiers and text, answer text, reference values, source documents, source-access traces, provider/call identities, credentials and local paths. It includes both DataBench scoring regimes without mixing them.

`data/manifest.json` pins the export; `provenance` inside the observations pins the accepted summaries, reporting acceptances and available reports. These hashes document lineage, not public access to the private source archives. The package's privacy-preserving export limits independent regrading.

The three source summary SHA-256 values are:

- DSBench: `25386052ff1915af239cf389dd35880e7c0afc674723e471837d3dd25574e5a4`
- DataBench: `50bac83d0eec25a75b43fd0086f1a1abca2c17f85130a3c9e1b7342b21393508`
- HiTab: `875b26777406087d1616c9e4087a0859ef9600ee9eebacb205b4fb6f4d083bd9`

## Benchmark source versions

Canonical research provenance records these versions; the package does not download or redistribute them.

- DSBench: [data-analysis source](https://github.com/LiqiangJing/DSBench/tree/ba786096137a5108af11c016ad3f09cdb97beefd/data_analysis), revision `ba786096137a5108af11c016ad3f09cdb97beefd`; processed Hugging Face snapshot revision `1196d6553ec200e1262841efc89cda5954ffe89f`. Underlying ModelOff/Eloquens material retains its separate rights.
- DataBench: [cardiffnlp/databench](https://huggingface.co/datasets/cardiffnlp/databench/tree/e75d53add267d2f9cfa32efd65ad77f0807adfad), revision `e75d53add267d2f9cfa32efd65ad77f0807adfad`. Dataset-card license: MIT; underlying tables retain separate rights.
- HiTab: [Microsoft HiTab](https://github.com/microsoft/HiTab/tree/d179602662b490249baf068a76fbe4137029126e), revision `d179602662b490249baf068a76fbe4137029126e`; C-UDA 1.0 computational-use terms. No raw HiTab data are redistributed here.

## Limits

These are exposed development/transfer comparisons. DSBench and DataBench apply the latest strategy retrospectively to saved answers; HiTab's questions and Luna diagnostics were also previously exposed. Dataset selection, related contexts, source interfaces, scoring conventions, time, provider, cache and package differences limit comparisons. Small wrong-answer counts and same-sample strategy development do not validate a general detector. The latest Rule 1 results should not be confused with the earlier DSBench detector that caught only 3 of 33 errors.

The analysis can show where a strategy selected useful escalations, where Sol rescued answers, and whether the full valued policy was cheaper on these fixed cohorts. It does not establish universal savings, independent validation or deployment readiness.

## License

The reproduction code and documentation are MIT licensed; see `LICENSE`. Numerical observations are a sanitized derived research export. No original benchmark question, source table, answer text or answer key is redistributed. Original benchmark licenses and third-party rights are unchanged.
