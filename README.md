# AI Product Research

Independent research by [Mudit Gurnani](https://www.linkedin.com/in/muditgurnani), exploring how AI works, where it falls short, and what makes it useful in everyday work.

[Read the website](https://research.muditgurnani.com/)

## Published articles

### When is AI escalation worth the cost? · Part 3

[Research code](research/escalation-costs/README.md) · [Read the article](https://research.muditgurnani.com/research/when-is-ai-escalation-worth-the-cost)

Source-based checks improved Luna’s answers, but only HiTab had lower model-use cost than Sol alone. The offline package reproduces reviewed outcomes and costs from derived data, without model calls or raw benchmark redistribution. December 4, 2026.

### When does an AI team beat one agent?

[Research code and offline reproduction](research/cooperbench-teamwork/README.md) · [Read the article](https://research.muditgurnani.com/research/when-does-an-ai-team-beat-one-agent)

37 feature pairs across 24 underlying tasks and 11 repositories; 327 observed results from 333 planned runs. The package reproduces the saved analysis, missing-outcome bounds and cost comparisons without model calls or regrading. Published November 21, 2026.

### When does asking AI to revise its answer help?

[Read the article](https://research.muditgurnani.com/research/when-does-asking-ai-to-revise-help) · [Research code and offline reproduction](research/luna-revision/README.md)

Article date: November 16, 2026. On 100 coding problems, one revision raised success from 59% to 69%. Planning gains were uncertain, and revisions sometimes broke correct answers. The package checks reported comparisons from saved task-level outcomes without making model calls or regrading answers.

### How AI negotiates Part 2

[Read the article](https://research.muditgurnani.com/research/how-ai-negotiates-part-2) · [Research code, derived outcomes and offline reproduction](research/negotiation-part-2/README.md)

Published November 4, 2026. The follow-up tests original and mirrored situations with both starting roles. See the study package for its methods and reproduction boundaries.

### When a test report is wrong, is a warning enough?

Across 720 coding-task outcomes, a fixed warning changed little compared with baseline. Automatic first verification helped most when the initial report falsely claimed success. The completed result is an amended completion after operational interruptions.

[Read the article](https://research.muditgurnani.com/research/when-a-test-report-is-wrong) · [Research code](research/tool-error-recovery/README.md)

Published November 1, 2026. The source archive preserves the research implementation; it is not a self-contained results-reproduction package. The article supplies aggregate chart data and explains the limits.

### How AI negotiates

We tested four buyer strategies against three seller strategies in 180 synthetic scenarios. Instruction effects were modest, and a buyer lead remained worth testing again.

[Read the article](https://research.muditgurnani.com/research/how-ai-negotiates) · [Code, all 2,160 derived outcomes, scenarios and offline reproduction](research/negotiation/README.md)

Published October 29, 2026. The package reproduces the numerical comparisons and all failure-sensitivity intervals without making model calls. Results remain post-interim amended and exploratory.

### Which financial AI answers should we review? Part 2

[Read the article](https://research.muditgurnani.com/research/which-financial-ai-answers-should-we-review-part-2) · [Research code](research/financial-answer-review-part-2/README.md)

Published October 21, 2026. The code package reproduces the saved-answer diagnostic and displayed summaries. It does not rerun model collection or the original bootstrap analysis.


Coming from an article? Its study folder is the starting point for the methods, evidence and reproduction instructions.

### Which financial AI answers should we review? Part 1

We compared model confidence with rule-based verification on 1,127 financial answers at four review budgets. With the revised calculation-warning rule used in the article, verification selected more answer-key mismatches at each budget. This adjustment was made after inspecting earlier results.

[Read the article](https://research.muditgurnani.com/research/which-financial-ai-answers-should-we-review) · [Research code](research/financial-answer-review/checker-sensitivity/README.md)

Synthetic tests run publicly with no API calls. Empirical replay requires the exact archived inputs and model responses, which are not distributed. The original analysis remains preserved separately; the published article includes the later checker-sensitivity analysis.

### How to avoid false confidence in AI evaluations

A higher evaluation score is not always a reason to switch. We used simulations to examine how related questions, repeated checks and missing outcomes affect that decision.

[Read the article](https://research.muditgurnani.com/research/how-to-avoid-false-confidence-in-ai-evaluations) · [Code, frozen results and reproduction](research/evaluation-reliability/README.md)

This is a known-truth simulation of established statistical methods, not a comparison of real AI models. The package includes 15 scenarios, 2,000 simulated evaluations per scenario, six approaches and offline verification. The [separately frozen sensitivity study](research/evaluation-reliability-sensitivity/README.md) supplies the published follow-up checks.

### When is more reasoning worth it?

We compared three models at three reasoning settings on 134 analytical questions.
The [study code, derived results and methods](research/reasoning-costs/README.md)
reproduce the accuracy tables, cost comparisons and sensitivity checks offline.
Read the [published article](https://research.muditgurnani.com/research/when-is-more-reasoning-worth-it).

### How AI reviewers use test evidence

We gave three AI reviewers the same proposed software fixes under five evidence scenarios. Test reports reduced faulty approvals on matched tasks, while reviewers differed in which benchmark-passing fixes they accepted. Changing a report's stated source did not produce a consistent follow-up increase in approval.

[Read the article](https://research.muditgurnani.com/research/how-ai-reviewers-use-test-evidence) · [Study code, data and methods](research/ai-reviewers-test-evidence/README.md)

The study contains 60 tasks and 1,692 usable reviews. Its offline supplement reproduces the numerical results from saved classifications, not the original model experiment or independent software verification.

## Repository

| Folder | Contents |
| --- | --- |
| [research/negotiation/](research/negotiation/README.md) | Negotiation game, scenarios, derived outcomes, analysis and offline reproduction |
| [site/](site/README.md) | Website source, published articles, and web assets |
| [research/negotiation-part-2/](research/negotiation-part-2/README.md) | Follow-up negotiation study, derived outcomes and offline reproduction |
| [research/financial-answer-review-part-2/](research/financial-answer-review-part-2/README.md) | Cross-model saved results, diagnostic and displayed summaries |
| [research/tool-error-recovery/](research/tool-error-recovery/README.md) | Source archive and limitations for the test-report study |
| [research/financial-answer-review/article-analysis/](research/financial-answer-review/article-analysis/README.md) | Financial review policies: code, tests, aggregate results and empirical replay boundaries |
| [research/evaluation-reliability/](research/evaluation-reliability/README.md) | Evaluation decision simulation: code, tests, frozen outcomes and reproducibility |
| [research/reasoning-costs/](research/reasoning-costs/README.md) | Analytical reasoning study: question-level outcomes, costs and offline reproduction |
| [research/ai-reviewers-test-evidence/](research/ai-reviewers-test-evidence/README.md) | Reviewer study: methods, derived observations, analysis, and figures |
| [research/archive/](research/archive/README.md) | Historical exploratory work — not evidence for the current published articles |

Each new study gets its own folder. Private execution logs, credentials, cached repositories and unfinished experiments are not part of this repository. Earlier website versions remain recoverable in Git history.

## Reproduce the published numbers

Clone the repository and run these commands from its root. All three use the Python standard library, with no model calls, API keys or paid services:

```sh
python3 research/ai-reviewers-test-evidence/reproduce.py
python3 research/reasoning-costs/reproduce.py
python3 -B research/evaluation-reliability/reproduce.py
```

The reviewer and reasoning packages require Python 3.10 or later. The evaluation-reliability package was run with Python 3.14.3 and requires macOS, Linux or WSL; see its [environment and verification notes](research/evaluation-reliability/README.md#reproduce-the-published-results). Do not run verification with Python's `-O` option, which disables assertions.

**What these commands establish:** the saved records reproduce the published numerical results. For the two model studies, they do not rerun the original models or independently regrade raw answers. The simulation package also verifies its implementation and offers a separate full replay. Each study documents what is included and what cannot be reproduced from the public release.

Generated output is kept separate from frozen evidence. Start with the [research index](research/README.md) for the file guide and reproduction boundaries of each study.

For website setup, see [site/README.md](site/README.md).

## Questions, corrections and reuse

Please [open an issue](https://github.com/gurnanumudit/ai-product-research/issues) with the article or study name, the claim or file in question, and any steps needed to reproduce the issue. Include your Python version and command output for a failed check; remove credentials and private information first.

When referencing this work, link to the relevant article and credit Mudit Gurnani. For a reproducible analysis, also record the repository commit you used. Corrections should preserve the original evidence and explain any change to published numbers; do not silently overwrite frozen results.

## License and attribution

Original software is covered by the [MIT license](LICENSE). Third-party materials retain their own rights and attribution. See the provenance notes for [evaluation reliability](research/evaluation-reliability/PROVENANCE.md), [reasoning costs](research/reasoning-costs/PROVENANCE.md), and [AI reviewers](research/ai-reviewers-test-evidence/PROVENANCE.md) before reusing study materials.
