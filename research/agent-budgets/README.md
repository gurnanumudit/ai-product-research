# Does giving an AI agent a budget make it more efficient?

Offline analysis for Mudit Gurnani’s budget study. This package reconstructs the results from saved grades and reported spend. It makes no model calls and never executes submitted code or SQL.

## Reproduce the tables

Use Python 3.12 in a clean environment. From this directory, run

```sh
python3 -m pip install -r requirements.txt
python3 reproduce.py
```

The script creates a new `results` directory in the current working directory. It stops if that directory already exists. To repeat the calculation, use another working directory and the absolute path to the script. Keep Python assertions enabled.

| Output | Contents |
| --- | --- |
| study.csv | Article results, cutoff outcomes, tool use, spend on failures, original intervals and decision criteria |
| cells.csv | Descriptive results and exploratory percentile intervals |
| omnibus.csv | 24 tests comparing all three policies |
| contrasts.csv | 72 paired comparisons, including differences across models and datasets |
| db_blocks_omnibus.csv and db_blocks_contrasts.csv | Sensitivity check resampling entire BIRD databases |

## What the rows represent

The 1,194 rows in observations.csv cover 99 BigCodeBench-Instruct coding tasks and 100 BIRD Mini-Dev database questions. Each task has one graded observation per model per condition. Luna and Sol used medium reasoning effort. The no-budget baseline came first. Its median reported spending set the dollar target separately for each model and dataset. The soft budget gave that target and advice to save early. The hard budget added a warning and blocked future calls at the limit. A call in progress could go over. Saved work still counted if it passed. The order of the two budget conditions was balanced across tasks.

The task index is local to each dataset and preserves pairing across policies and models. The database index groups related BIRD questions. Blank fields mean the measure does not apply. The passed, stopped and empty_query columns are binary. Spending is in billionths of a US dollar. Tools counts individual tool calls. The records exclude interrupted attempts and one unresolved coding task. They omit task content, submitted solutions, private logs and provider identifiers. This permits checking the arithmetic and inference from grades. Regrading or rerunning the original tasks would require additional materials.

## Reading the comparisons

Baseline, Guidance and Cutoff in the exploratory tables correspond to no budget, soft budget and hard budget. Cost per correct answer divides all matched spend, including failures, by the number of passes. Spend is provider-reported model usage. Actual billing and credit use remain unknown.

The original analysis used Wilson pass-rate intervals, paired bootstrap intervals for cost ratios and conservative completion-change bounds from 97.5% exact intervals on gains and losses. The lower completion bound had to be at least −5 percentage points and the upper cost-ratio bound below 1. The exploratory analysis uses 20,000 matched resamples and Holm adjustment in separate families of 24 and 72 tests. The script preserves task order, seeds and database grouping. Platform differences can affect the last decimal places.

The comparisons cover one target per model and dataset. Baseline order, changes during recovery, unpinned model versions and use of just eight databases limit interpretation. The soft prompt combined the budget with saving advice. The hard prompt also warned of the cutoff.
