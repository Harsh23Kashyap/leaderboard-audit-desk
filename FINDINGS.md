# Findings

## The frozen target was missed

At a nominal 5% budget per held-out topic, each audit policy reveals 348 of 6,745 existing human pair grades (5.1594% after integer rounding). The proposed priority is absolute disagreement between the unique GPT-4o grade and the mean of the released Llama records, multiplied by mean top-ten exposure across five separate systems.

The primary evaluation uses 30 held-out topics and five held-out systems. System-score error is the mean absolute difference between the human and judge mean nDCG@10 scores across those five systems. Gains are linear. Each repaired judge has its own recomputed ideal denominator.

| Policy | Human pair reveals | System-score error, nDCG points | Rank agreement, τb |
| --- | ---: | ---: | ---: |
| Original GPT-4o labels | 0 | 6.2054 | 1.0 |
| Disagreement only | 348 | 5.4178 | 1.0 |
| Exposure only | 348 | **1.2900** | 1.0 |
| Disagreement × exposure | 348 | 2.8691 | 0.8 |

The proposed-minus-disagreement error difference is −2.5487 points, a 47.0433% point reduction. Its 95% paired whole-topic bootstrap interval is **−5.7415 to +1.0776 points**, using 1,000 draws and seed 2718. The target required at least a 10% reduction and an interval entirely below zero. The interval crosses zero, so the result is recorded as **missed**. No topic-policy cell was undefined in this cohort.

Exposure alone is a stronger observed baseline. The proposed audit also exchanges one pair of systems in an ordering that was already correct. A lower score error therefore does not imply a better leaderboard or justify replacing human judgments.

## Source versions affect the priority

The released human and GPT-4o files each contain one grade per 9,260 pairs. The graded Llama file has 38,720 records for those same pairs, with conflicting grades for 8,245 pairs. Counts per pair are four for 7,583 pairs, five for 1,674 and six for three. The source writer appends to its output; that is a possible accumulation mechanism, not proven evidence of how these particular repetitions arose. They are not claimed to be independent repeated model samples.

The mean is an auxiliary selection feature only. It does not become a canonical relevance judgment. Fixed first-record, last-record and separate binary-release sensitivities produce proposed errors of 3.2809, 2.5256 and 4.1190 points, respectively. Each has τb = 1.0 on this cohort. These are secondary descriptive views and do not replace the prespecified mean-feature primary result.

## The source paper replay has a narrower meaning

All 13 methods match Table 3's printed three-decimal correlations over 37 joined systems when using the released stored `average` rows, as the authors' plotting code does. Umbrela replays to τb = 0.9203017924, printed as 0.920.

The frozen diagnostic initially averaged rounded per-topic score rows. That variant differs from the printed values by roughly 0.001–0.004; it remains in `paper-score-replay.json`. Reading the plotting code resolved the aggregation distinction. The separate `published-average-replay.json` preserves the source-faithful diagnostic. Neither diagnostic independently regenerates judgments or the complete paper pipeline.

## What the application demonstrates

The audit desk replays every saved policy and budget, shows the actual five-system rank movement, and exposes all 30 held-out topics, including worsened cases. An authored four-pair example demonstrates a practical review-allocation interface: choose a priority, spend one or two reviews and reveal only the selected example grades. Its labels and scores are explicitly separate from the released-data experiment.

This is a useful prototype for inspecting a review policy, not a deployed annotation platform or evidence that a particular policy is generally effective. A follow-up should test exposure-aware review on an independent human-judged collection and larger system cohorts, separating numerator effects, denominator effects and second-judge version reliability.

## Limits

The study covers one collection, a fixed ten-run cohort and a small five-system primary leaderboard. Exposure is computed from disjoint systems but shared topics. The hash split is deterministic, not a representative sampling guarantee. Human labels are existing recorded assessments, not an infallible source of truth. Recorded ranks are respected; equal-score ties may differ from trec_eval's own source-score ordering. There are 13 adjacent equal-score pairs within the retained top tens.

A single local run took 74.683 seconds under shared-machine conditions. That duration includes the study calculations and is not a serving or throughput benchmark. No paid API, new model inference, human review session or original retrieval index was used.
