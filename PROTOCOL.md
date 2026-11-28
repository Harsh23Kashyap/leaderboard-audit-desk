# Can a second judge make a human review budget more useful?

Recorded 28 November 2026, after source reading and format/duplicate inspection but before any retrieval-system score or audit-policy outcome is computed. The protocol, source selection and implementation will be hash-frozen before scoring. No policy fitting or parameter search is planned.

## Question and scope

The baseline replays the human-versus-model evaluation setting in Arabzadeh and Clarke's *Benchmarking LLM-based Relevance Judgment Methods* and the circularity concern in Clarke and Dietz's *LLM-based Relevance Assessment Still Can't Replace Human Relevance Assessment*. The extension is a retrospective human-audit planner: select a fixed number of query–document pairs using model disagreement and retrieval exposure, reveal their already recorded human grades, and replace only those GPT-4o grades.

The hypothesis is that **disagreement weighted by top-rank exposure reduces held-out-system score error more than disagreement alone at the same human-pair review budget**. Human values are unavailable to selection. The study does not generate new judgments, claim new human labor occurred, train a retrieval model, replicate the original TREC 2024 circularity experiment or prove a universal model bias. Human labels are the specified reference, not an assertion of infallible truth.

## Sources and pre-score observations

The full 12-page arXiv:2504.12558v1 paper was read through EOF (818 extracted lines). The full 5-page EVIA2025 circularity paper was read through EOF (389 extracted lines), including references and figure labels/captions. No separate visual inspection of every figure is claimed. The selected repository README, Compatibility README/metric/wrapper, and Umbrela writer were read through EOF. No unlicensed source code was executed or copied.

The source repository is pinned at `6e526a0e6bac061bfdd7ebfeb2d7f6ef8ec0c4e3`. Human and GPT-4o Umbrela DL19 qrels each contain 9,260 unique pairs across 43 topics. The released Llama Umbrela file contains 38,720 records for those 9,260 pairs; 8,245 pairs have conflicting grades. The checked writer opens its destination in append mode. This is consistent with how repeated runs could accumulate, but does not establish the provenance or independence of each repetition. Paper/model naming is retained as released; no exact Llama parameter count is invented.

The primary auxiliary feature is the **arithmetic mean of all valid released Llama records for a pair**. It is an explicitly derived priority feature, not a newly fabricated or uniquely canonical relevance judgment. GPT-4o remains the unique base qrel being corrected. First-record, last-record and uniquely keyed Llama-binary variants are prespecified sensitivities. The binary feature compares `1[A>0]` with the released 0/1 binary value, rather than subtracting grades on incompatible scales; none can replace a failed primary. No best-grade or outcome-dependent duplicate resolution is permitted.

The repository has no declared license. Upstream numeric files remain local. Published code, hashes and derived aggregates follow ACQUISITION_PLAN.md; no raw qrels/runs, source text/code, paper or application material is republished.

## Fixed cohort and held-out scope

Select 10 DL19 run paths by the hash rule in ACQUISITION_PLAN.md. First five are exposure systems; last five are held-out systems. Audit priority uses only the exposure systems' ranks. It cannot read a held-out system's rank or score. All 10 are retained in descriptive views, and the primary result uses only the five held-out systems.

Sort the 43 source topic IDs by SHA-256 of `clarke-topics-v1:` plus topic ID. The first 13 form a diagnostic set; the remaining 30 are the primary held-out topics. No hyperparameter is selected on either set. The diagnostic split supports checking the implementation before the primary result; it must not be used for retuning. Results from all 43 are secondary. The model scores and exposure ranks for an audit topic are legitimate audit inputs; its human grade values are not.

Use the common keyed pair universe of human qrels, unique GPT-4o qrels and valid Llama observations. Duplicate identical human/GPT rows collapse; conflicting human/GPT labels are a hard stop, not arbitrarily selected. A malformed or out-of-range model row is rejected and reported. The specified graded scale is integer 0–3; auxiliary means may be fractional. Preserve source counts, discarded rows, pair/topic overlap and all repetition counts.

The source run's declared integer rank orders a query's unique documents. Reject duplicate ranks/documents and non-finite scores. Record whether ranks start at0 or1; normalize positions without changing their ordering. Ranking scores are not used to invent a different tie order. Saved-paper-score replay is separate from this declared-rank convention and must disclose any difference from trec_eval's source score/tie behavior.

Each topic's human IDCG@10 over the common qrel universe must be positive for an nDCG comparison. A zero-IDCG topic is reported undefined and excluded identically for every policy; no score is filled with100%. Require at least 20 defined held-out topics and all five evaluation systems, otherwise the primary outcome is inconclusive. Missing run-topic cells are unresolved, not silently dropped to improve a result. If any base or repaired judge IDCG required by the study is zero on this fixed eligible human-reference topic set, retain the cell as undefined, record the policy/topic, and make the primary result inconclusive. Do not discard a topic after seeing a correction or use a policy-specific denominator-defined subset. The same fixed eligible topics and all five held-out systems remain required throughout.

## Audit policies and exact budget

Let A(q,d) be the released unique GPT-4o grade and B(q,d) the primary released-record mean. For each common pair define D(q,d)=|A−B|. Define E(q,d) as the average across the five exposure systems of `1[rank<=10] / log2(rank+1)`, using one-based positions. A pair absent from a top 10 has zero exposure for that system. There is no human-grade term in D, E or a tie-break.

Compare five policies:

1. No audit: retain A.
2. Disagreement only: descending D.
3. Exposure only: descending E.
4. Proposed impact-weighted disagreement: descending D×E.
5. Random: 50 fixed hash-order streams, seeds 0–49, for a descriptive baseline envelope.

Every non-random tie uses SHA-256 of `clarke-audit-v1:` plus topic ID and document ID. A random stream orders the same keys with its seed namespace. No source-order tie preference is used. All policies receive identical candidate pairs and already released judge information. Each nonzero budget audits `ceil(b * N_q)` pairs per topic, capped at N_q. A zero budget audits zero. **Primary b=0.05**. Secondary b∈{0,0.01,0.02,0.10,0.20}. These fractions count document-pair reviews, not tokens, model calls, unique documents across topics or new human workers.

Only after a policy returns its exact selected keys does a separate replay oracle reveal those keys' recorded human grades. Replace A by the revealed human grade for those keys and leave every other A grade unchanged. The oracle rejects unknown/repeated keys and any request over the budget. It logs allowed keys/counts. Implementation tests must show that changing hidden human values cannot change selection. Human availability defines the retrospective candidate pool; this is not a prospective claim that the same grades would already be available in a new collection.

## Metrics and primary decision

Use nDCG@10 with **linear grade gain**, `grade / log2(rank+1)`, normalized by the best 10 grades in that judge's entire common qrel pool for the topic. Missing/unjudged returned documents have gain 0; judged grade0 is distinct metadata. Linear gain is explicit and must not be silently replaced by exponential gain. For a repaired judge, compute its own updated IDCG; do not leave the old denominator in place. The human reference uses the fixed human common-pool IDCG. The run output itself is never reranked by this audit experiment.

For each policy, average defined topic scores for each of the five held-out systems. The primary loss is the mean across those systems of the absolute difference between repaired-judge mean score and human-reference mean score. This is **system-score MAE**, not answer accuracy. Report original/repaired leaderboards, Kendall tau-b, discordant/tied system pairs and per-topic score errors as secondary descriptions. Recount both all 10 and exposure-only cohorts separately, without substituting them for held-out results.

The primary extension passes only if its MAE is at least 10% lower than disagreement-only at the same 5% audit budget **and** the upper end of the 95% paired topic-bootstrap interval for `(proposed MAE − disagreement MAE)` is below 0. If baseline MAE is below 0.001, the reduction question is uninformative. Any missing required result prevents a pass. A failed or inconclusive result remains on the website.

Use 1,000 whole-topic bootstrap draws with replacement, fixed seed2718, over the same defined held-out topics for both policies; recompute per-system means and then MAE in each draw. The five system outputs for one topic stay together. Do not count topic–system cells as independent samples or infer representativeness beyond this fixed source/cohort. Confidence intervals for undefined correlations remain undefined, with counts shown.

The 50 random streams are a baseline distribution, not 50 independent human experiments. Report their mean/10th–90th percentiles, and the first stream's exact reproducible curve if a single comparison is needed. The primary comparator is the deterministic disagreement-only policy, not the most favorable random draw. Budget curves, first/last/binary auxiliary variants, diagnostic topics and all-topic views are secondary and cannot select a replacement winner.

## Baseline replay, validation and application

Recompute Kendall tau-b from all 13 released DL19 compatibility-score files and the released human nDCG@10 score file. Compare with the paper's Table 3 to its printed precision, disclosing the joined run count, averaging rule and missing cells. This is a saved-score replay only. The new audit experiment independently recomputes all nDCG scores from actual qrels and actual run rankings.

Meaningful tests cover qrel repetitions/conflicts, scale and missing-value contracts, rank normalization, linear nDCG/updated IDCG, ties, exact budget, unchanged nonselected labels, deterministic selection and a malicious-hidden-label noninterference fixture. A separate checker uses independent scalar arithmetic to recount scores, budgets, bootstrap differences and the primary verdict. An independent established evaluator will cross-check nDCG on synthetic distinct-score representations of the declared order; this verifies the metric arithmetic without asserting the source file's tie convention matches that evaluator.

The website, Ranking Scoreboard / Audit Desk, will show actual held-out-system rank movement, error/budget curves, query-level aggregate audit ledgers and the repeated-record source boundary. It will replay saved audit outcomes rather than call an LLM or pretend to hire a human. A separate authored mini-example explains which pair gets reviewed and why. It will include charts, finite user-triggered SVG motion, numeric tables, explicit negative/undefined states, current UI/edit utilities and full CUA/accessibility/performance checks. Root reviews an explicit public allowlist before any repository/Pages publication. No email is sent automatically.
