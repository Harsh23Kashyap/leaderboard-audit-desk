# Ranking Audit Desk

[Interactive review](https://harsh23kashyap.github.io/leaderboard-audit-desk/upgraded/)

A fixed-budget audit of model relevance judgments, with actual released TREC DL19 judgments and retrieval runs. The application asks which query–document pairs deserve a human second look, then replays only the selected pairs' existing human grades.

[Open the audit desk](https://harsh23kashyap.github.io/leaderboard-audit-desk/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md) · [Reading coverage](SOURCE_COVERAGE.md) · [Validation](VALIDATION.md) · [Delivery](DELIVERY.md)

The proposed disagreement × exposure rule missed its frozen target. At the nominal 5% review budget, its system-score error was 2.87 nDCG points, compared with 5.42 for disagreement alone. The paired interval includes zero, and the simpler exposure-only rule performed better at 1.29 points. The original model-based ordering was already perfect on this five-system cohort; the proposed audit introduced one rank disagreement. These are separate outcomes, and the page shows both.

## What is new here

The source paper benchmarks relevance-judgment methods. This independent extension allocates a fixed pair-review budget using two released model assessments and top-rank exposure from a disjoint set of retrieval systems. Human grades remain hidden from the selection function. Five other systems and 30 topics supply the primary evaluation. The page includes a budget replay, rank comparison, every held-out topic, version sensitivities and a separate authored four-pair application example.

This is retrospective analysis. No new model judgments, retrieval runs or human annotations were collected. It does not establish that this rule generalizes or that LLM judgments can replace human assessment.

## Evidence and scope

- Author repository pinned at `6e526a0e6bac061bfdd7ebfeb2d7f6ef8ec0c4e3`; 28 numeric files, 98,288,509 source bytes.
- 9,260 common pairs across 43 topics; ten retrieval runs chosen by a fixed hash rule, with five exposure systems and five held-out systems.
- 38,720 released graded Llama records contain conflicting grades for 8,245 unique pairs. The mean is an auxiliary priority feature, not a canonical replacement qrel. First, last and binary sensitivities remain visible.
- All 13 published method correlations match the paper's three-decimal table precision when replaying its stored average-score rows over 37 joined systems. This saved-score replay does not regenerate the original model calls or complete evaluation pipeline.
- A separate local checker recounted 160,820 scalar source scores, all selected-set digests, 72 aggregate curves and 1,000 paired bootstrap draws.

Read [POST_SCORE_FIXES.md](POST_SCORE_FIXES.md) for the repeated CSV-header parser correction and the separate published-average diagnostic. Original frozen code and both source-replay variants are preserved.

## Run the public checks

Python 3.11 and Node 22 are sufficient for the public package.


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python src/validate_results.py
.venv/bin/python scripts/build_site.py
.venv/bin/python scripts/check_site.py
python3 -m http.server 8820 --directory website
```

Public checks recompute numerical summaries, budgets, bootstrap results and the authored application example. They cannot independently recalculate scores from excluded upstream judgments/runs. The saved local validation report records the stronger raw-source check actually performed; a fresh public check reports that those inputs are unavailable.

For a full local rerun, first review the upstream terms and obtain the pinned files using `scripts/acquire.py`. The source repository has no declared license; its availability is not permission to redistribute it. `src/study.py` verifies the frozen input hashes before scoring. A rerun writes research outputs, so preserve the original evidence in a separate checkout. `scripts/replay_published_averages.py` runs the separate source-faithful diagnostic. Optional standalone figures use `requirements-figures.txt` and `scripts/make_figures.py`.

## Files

| Path | Purpose |
| --- | --- |
| `PROTOCOL.md`, `AMENDMENTS.md`, hash ledgers | Decisions frozen before outcomes |
| `sources/*manifest.json`, `acquisition-selection.json` | Public source URLs, sizes, hashes and exact intake selection |
| `src/` | Independently authored selection, scoring and validation |
| `results/` | Derived numerical evidence; no raw upstream grades or document text |
| `derived/` | Aggregate source profile and hash-only topic witnesses |
| `website/` | Static application, local fonts and on-demand topic data |
| `provenance/frozen-code/` | Original code retained before the narrow parser correction |

The page tools can change the displayed text and styles locally. Download exports a static visual snapshot; it does not package the live modules and data. Font URLs remain relative to the repository assets. It is not a substitute for downloading the repository. No edits are uploaded.

Built by Harsh Kashyap. This study is independent of the paper's authors and their institutions. Original code and documentation are MIT licensed; fonts retain their OFL notices. See [THIRD_PARTY.md](THIRD_PARTY.md).
