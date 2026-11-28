# Validation

## Scientific checks actually run

All 15 Python tests pass. They cover exact integer budgets, hidden-label selection boundaries, oracle rejection of unknown/repeated/excess reveals, unchanged nonselected grades, updated ideal denominators, undefined scores, score aggregation order, rank parsing, conflicting repeated records and truncated bootstrap artifacts. Fifty authored metric fixtures also match the established pytrec_eval implementation when supplied distinct synthetic scores that preserve the declared order. This does not certify equality with the released runs' original score-tie convention.

The independent scalar checker imports neither the main metric implementation nor its selection routine. With the local upstream files available, it passed:

| Check | Count |
| --- | ---: |
| Independently recomputed scalar source scores | 160,820 |
| Aggregate curve summaries | 72 |
| Paired topic-bootstrap differences | 1,000 |
| Audit selected-set digests and budgets | All saved policies and streams |
| Authored browser-example settings independently checked in Python | 12 |

The original protocol/input/code hashes remain frozen. Narrow post-score source-parser changes are separately declared and retain the original bytes. See `POST_SCORE_FIXES.md`. The actual local validation record is `results/validation.json`.

The public package excludes raw upstream inputs. A public checkout can recount derived numerical curves and bootstrap evidence, exercise the selection/scoring fixtures and verify the authored browser example. It cannot reproduce the local raw-source validation without separately acquiring the pinned inputs. A fresh validation report distinguishes that absence.

## Browser and accessibility scope

The page was exercised through the CUA-controlled browser. The private same-origin development harness supplied exact 1440, 768 and 390 pixel layout surfaces; each was checked at 100% and 200% text. It dispatched native DOM events for 120 saved policy/feature/budget combinations, all matching the saved aggregate score, plus all 30 case selections and all 12 authored application settings. Separate direct browser interactions checked native radios, keyboard range changes, feature selection, reset, topic search, worsened-topic selection, empty/clear states, authored example reveal/reset and the finite replay.

Missing main evidence and missing topic evidence were tested separately. Each displayed an error and recovered through its own retry button after the corresponding local QA asset became available. No production source was renamed or changed to induce those failures.

Axe-core 4.10.3 reported zero violations after the legend contrast and topic-group semantics fixes. SVG backgrounds remained incomplete automated contrast checks; text colors were calculated directly against their actual backgrounds. Main text is 10.89:1, muted text 5.60:1, rust 5.84:1 and the corrected gray legend 4.73:1 against the page. Source-editor tab/gutter colors exceed 7.13:1 on their dark background. Named local chart/table regions scroll without widening the document.

The source editor reads the explicit `ui-page-styles` element. Shift+Tab reaches Back; Cmd+Enter applies styles; cancellation restores the prior styles/content and application event bindings. A downloaded 43,944-byte static HTML snapshot was observed on disk with the correct style ID and zero scripts, although the browser download-event listener timed out. Fonts remain relative assets, as the README explains. Save and later policy changes were also exercised.

At 390 pixels and 200% text, Source, Save, Download and Cancel fit inside the viewport after the first action row was allowed to wrap. The source Back control and 14-pixel toolbar icons remain visible. A separate native IAB spot-check also passed at actual 1440, 768 and 390 pixel widths, each matching document width. At 390 pixels with 200% text and all six disclosures open, the document remained 390 pixels wide. Native checks covered exposure-only at 20%, a first-record sensitivity, restore, the authored one-review reveal/reset, all four editor actions, the own-style source boundary, Shift+Tab to Back and cancellation followed by a working policy change. Text and viewport defaults were restored afterward.

Reduced-motion CSS and JavaScript guards are present and were reviewed. The available desktop preference was not set to reduced motion, so an OS-level reduced-motion run and spoken VoiceOver traversal remain manual gaps. The audit checks names, structure, keyboard operation, states and contrast; it is not a claim that all assistive technologies were tested.

## Delivery evidence

Local scientific and browser checks are complete within the scope above. The hosted validation/deployment passed, ten assets matched local hashes, and official PageSpeed Insights measured 100 in all four standard categories on both mobile and desktop. Exact implementation/run identifiers and metrics are recorded in `DELIVERY.md`. Those later lab scores do not constitute field-user performance data.
