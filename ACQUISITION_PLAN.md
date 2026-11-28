# Acquisition boundary

Recorded before retrieval-system scores or audit outcomes are computed. Only public source files are fetched; no APIs for new model judgments, credentials, corpus text or paid services are used.

The primary source is Narabzad/llm-relevance-judgement-comparison at revision `6e526a0e6bac061bfdd7ebfeb2d7f6ef8ec0c4e3`. The checked tree has no declared license. The paper explicitly releases the judgments for research comparisons. This study analyzes those author-released files locally and publishes only independently written code, source URL/hash metadata and derived numerical scores/aggregates. It does not call upstream files open licensed or redistribute them. The root agent approved this restricted boundary before acquisition of the run cohort.

Acquire the human DL19 qrels, GPT-4o Umbrela DL19 qrels, released Llama Umbrela DL19 records, and the Llama binary DL19 qrels for a fixed sensitivity. The first three small files have already been inspected for format/duplicate metadata, with no retrieval-system comparison computed. Preserve every original byte. Duplicate conflicts are not silently resolved into a canonical Llama qrel.

There are 37 released `runs/dl19/input.*` files in the pinned tree. Rank their full paths by SHA-256 of `clarke-runs-v1:` plus the path; take the first 10. These total 96,127,163 source bytes. The first five in that hash order are exposure systems; the remaining five are held-out evaluation systems. No system score, model family inference or quality ranking determines the cohort.

Acquire all 13 DL19 `Compatibility/Output/*.compatibility` files plus `runs/dl19.ndcg_cut10` for a clearly labelled saved-score replay of the paper's table. This is not a claim of independently regenerating all original metrics. Do not download the corpus, query/document text, source archives, all other years or other raw assessment methods.

The complete numeric-file acquisition cap is **128 MiB**, with each expected blob size verified against the pinned tree before reading. Read at most expected size plus one byte and reject extra or truncated bodies. Verify the Git blob SHA-1 and record SHA-256 before analysis. Existing valid files are reused; they are never silently replaced with a different revision. A maximum of three concurrent transfers is sufficient. Source code is read for provenance only and is not imported, executed or redistributed.

The two selected papers and small source inventory files are separate reading artifacts and remain local. The acquisition manifest records exact requested paths, expected/actual bytes and hashes without embedding raw qrels or retrieval records.
