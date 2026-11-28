# Reading and artifact coverage

Coverage was recorded before the study, with the post-score source-format investigation identified separately. Third-party text and code are not redistributed.

| Source | Actual coverage | Use and boundary |
| --- | --- | --- |
| [Benchmarking LLM-based Relevance Judgment Methods](https://arxiv.org/abs/2504.12558), v1 PDF | All 12 pages, 818 extracted lines through EOF, including captions, tables and references | Primary benchmark, methods, measures and artifact links. Not a claim of separately inspecting every figure visually. |
| [LLM-based Relevance Assessment Still Can't Replace Human Relevance Assessment](https://www.cs.unh.edu/~dietz/papers/clarke2025llmbased.pdf), EVIA 2025 | All 5 pages, 389 extracted lines through EOF | Circularity and human-reference motivation. The related arXiv abstract is not treated as the exact selected PDF. |
| [Author artifact repository](https://github.com/Narabzad/llm-relevance-judgement-comparison), revision `6e526a0e6bac061bfdd7ebfeb2d7f6ef8ec0c4e3` | Full tree inventory; selected files below read to EOF | Pinned numeric intake. Inventory does not mean every repository file was read. No declared license was found. |
| Repository README | 172 lines, 7,315 bytes | Artifact organization and paper links |
| `Compatibility/README.md` | 8 lines, 469 bytes | Metric-output conventions |
| `Compatibility/compatibility.py` | 138 lines, 4,449 bytes | Mathematical comparison and zero/tie interpretation; never imported or executed |
| `Compatibility/all.sh` | 64 lines, 2,049 bytes | Released metric pipeline structure; never executed |
| `Methods/Umbrela/run_umbrela.py` | 93 lines, 3,627 bytes | Append-mode output writer and relevance-grade format; never executed |
| `Compatibility/plot.py` | 2,686 bytes, through EOF, **after scoring** | Source of the stored-average versus rounded-topic-mean distinction; separate diagnostic only |
| Stored Umbrela paper correlation | 28 bytes, fully read, after scoring | Printed precision cross-check |
| [NIST trec_eval `m_ndcg_cut.c`](https://github.com/usnistgov/trec_eval/blob/master/m_ndcg_cut.c) | 4,732 bytes, through EOF | Confirms linear-grade gain. A separate source URL returned 404 and was not read. No NIST code copied. |
| 28 numeric files in acquisition manifest | All acquired bytes size/blob/SHA verified and parsed under strict contracts | 98,288,509 unique bytes; no document corpus, query text or model generation |
| [Current Waterloo contact profile](https://uwaterloo.ca/computer-science/contacts/charles-clarke) | Relevant profile read | Professor and official institutional email verified. No availability inferred. |
| [Personal homepage](https://plg.uwaterloo.ca/~claclark/) | Relevant page read | Old modification date means no current vacancy inference. No special applicant policy observed. |

The other archived leads, arXiv 2610.39231 and 2607.11362v1, were inspected at landing-page/abstract level. They concern different search problems and are not part of this implementation or a full-reading claim.

`sources/reading-manifest.json` records hashes for the selected local paper and code reads. `sources/acquisition-manifest.json` records every numeric source URL, size, Git blob hash and SHA-256. The 128 MiB intake cap covers that numeric acquisition, not separate paper reading or earlier format probes. Some numeric files were reused from local acquisition; the recorded new full-file bodies total 97,181,218 bytes.

Upstream PDFs, extracted text, READMEs, scripts, qrels and runs remain local and ignored. Public topic witnesses are domain-separated hashes and Q-codes; public scores and counts are derived numerical evidence. No external code was copied into the implementation.
