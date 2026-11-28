# Source and license boundaries

Original implementation, authored application fixtures, diagrams, documentation and derived numerical analyses are released under MIT. Codex assisted the work. The shared local page editor was adapted from the owner's UI skill and previously validated portfolio implementation; it is not upstream benchmark code.

The author artifact repository, `Narabzad/llm-relevance-judgement-comparison` at `6e526a0e6bac061bfdd7ebfeb2d7f6ef8ec0c4e3`, has no declared license. Its qrels, runs, compatibility files, code, READMEs and paper text are **not** redistributed. Public availability is not described as an open license. Source URLs and cryptographic hashes identify the local inputs; independently authored code and derived numeric scores are public. A full fresh rerun requires the reader to assess and obtain those upstream inputs separately.

Archivo Black and IBM Plex Sans are self-hosted under the SIL Open Font License. The exact font files, source references and OFL notices are retained under `website/fonts/`. No other remote font, image, analytics or tracking service is required by the page. SVG illustrations and the simple control icon geometry are locally authored. Matplotlib generated the standalone scientific figure exports; its optional dependency is pinned separately.

Python runtime packages are installed through PyPI rather than vendored. The numerical stack is NumPy and SciPy; `pytrec-eval-terrier` is used only for independent metric fixtures. Package versions are pinned in `requirements.txt`, and evaluator package metadata is recorded under `sources/`.

Development accessibility scans use axe-core 4.10.3 locally. Its script and private QA harness/screenshots are excluded from publication. The npx ui-skills guidance, recovered Unslop skill, local UI/Clean Slop/Humanizer instructions and third-party paper text are not republished as project assets.
