# Saved-score parser correction after the frozen run

The first frozen run completed the new audit calculations and wrote its primary, curve and bootstrap artifacts. Its final, separate replay of the paper's released compatibility-score CSVs then stopped because each concatenated run includes another exact CSV header row. The original reader attempted to convert the word `compatibility` to a float.

This correction skips only an exact repeated `runid,topic,<metric>` header. Other malformed rows still fail. It does not change an audit policy, input selection, label aggregation, budget, metric formula, bootstrap, target or saved audit result. No primary values were inspected before deciding this source-format fix. The paper-score replay is run separately after the fix; the original audit outcomes are retained.

The original study and independent-validator bytes are preserved under `provenance/frozen-code/src/` and still match their original entries in `code-before-score.sha256`. Original input/protocol/code hash ledgers are unchanged. A small shared freeze verifier accepts a changed file only when its preserved original matches the pre-score hash and its current corrected version matches `post-score-code.sha256`. The new regression test and verifier are also hashed in that post-score ledger.

The verifier wiring in the independent checker changed to recognize this explicit archive, with an explicit project import path for standalone CLI execution; its scalar score arithmetic did not change. Repeated headers remain a source-format observation, not a claim that the paper's research conclusions are invalid. The original failed run log stays local because its traceback includes workspace paths. Public validation distinguishes the successful final checks from that first parser failure.

## Published-average diagnostic

After the initial per-topic saved-score replay differed from the paper's printed precision, the released `Compatibility/plot.py` was read through EOF. It explicitly uses stored `average` rows. The frozen diagnostic instead recomputed means from rounded per-topic rows. A separate `replay_published_averages.py` preserves that original variant and adds the source-faithful stored-average comparison. All 13 DL19 methods match the paper's three-decimal table precision over 37 joined systems. This is a saved-score replay, not independent regeneration of all paper metrics or model judgments. Audit outcomes and the primary conclusion are unchanged.
