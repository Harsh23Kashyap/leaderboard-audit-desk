# Delivery record

[Live audit desk](https://harsh23kashyap.github.io/leaderboard-audit-desk/) · [Public repository](https://github.com/Harsh23Kashyap/leaderboard-audit-desk)

## Published implementation and validation

The measured implementation was published at `11633660d24f6e9307880f0d653f0c24287c7e66`. [Validation and Pages deployment run 46088329586](https://github.com/Harsh23Kashyap/leaderboard-audit-desk/actions/runs/46088329586) passed. Its checks install pinned dependencies, run all 15 tests, recount public numerical results and 1,000 paired bootstrap draws, build the site, verify the authored browser example and publish only the explicit website assets.

The stronger raw-source check was run locally and is recorded separately: 160,820 scalar source scores, all selected-set digests and 72 aggregate curves. Public CI correctly reports that excluded upstream files are unavailable. It does not silently claim that the local raw-source calculation ran in the hosted build.

Ten hosted assets returned HTTP 200 and matched their local SHA-256 hashes: HTML, both modules, aggregate and on-demand topic JSON, favicon, both font binaries and both exported figures. Those assets total 1,266,813 uncompressed bytes, including optional topic data and exported figures; this is not an initial-page transfer measurement. The live page loaded the correct primary result, exposure-only setting, all 30 topic buttons and the authored reveal/reset application through native browser interactions.

The subsequent delivery-documentation commit records these observations without changing the measured application assets. Its own Actions run remains separately visible in repository history; the original performance report belongs to the implementation identified above.

## Actual browser QA

A private development matrix checked 120 saved policy/feature/budget states, all 30 case selections and all 12 authored application settings. Separate direct controls and failure/recovery paths were exercised through CUA.

A second native IAB spot-check passed at actual 1440, 768 and 390 pixel widths. Document width equaled each viewport. At 390 pixels and 200% text with all six disclosures open, document width remained 390. Source, Save, Download and Cancel stayed inside the phone viewport. Source editing used the actual 13,880-character page stylesheet, Shift+Tab reached Back, and cancellation preserved working application controls. Text and viewport defaults were restored.

Axe-core 4.10.3 reported zero violations on the main page, enlarged phone, visible editing toolbar and source editor. Some SVG/overlap contrast cases could not be resolved automatically and were checked by calculation. The corrected gray legend is 4.73:1, body text 10.89:1, muted text 5.60:1 and source-editor gutter/tab colors at least 7.13:1 on their actual backgrounds. These checks do not substitute for spoken assistive-technology testing.

## Official PageSpeed Insights

The report was observed through the official website on November 28, 2026 at 06:02:17 IST (00:32:17 UTC), using Lighthouse 13.6.0. Both views reported no real-user data. These are one-off lab measurements, not field Core Web Vitals or a guarantee for every device/network.

| Measure | Mobile | Desktop |
| --- | ---: | ---: |
| Performance | 100 | 100 |
| Accessibility | 100 | 100 |
| Best practices | 100 | 100 |
| SEO | 100 | 100 |
| First contentful paint, displayed | 0.9 s | 0.3 s |
| Largest contentful paint, displayed | 0.9 s | 0.3 s |
| Total blocking time | 0 ms | 0 ms |
| Cumulative layout shift | 0.013 | 0 |
| Speed index, displayed | 1.0 s | 0.3 s |

[Mobile report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-leaderboard-audit-desk/2ukpf414s70j64swza02mq?form_factor=mobile) · [Desktop report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-leaderboard-audit-desk/2ukpf414s70j64swza02mq?form_factor=desktop)

The mobile run emulated a Moto G Power with slow 4G; desktop used its custom throttling profile. The service reports HeadlessChromium 157.0.8103.38 as its remote measurement engine. Local interactive QA used CUA-controlled browsers. Cache-lifetime advice remains under the free host's response-header policy; it did not reduce these scores.

## Remaining scope

Spoken VoiceOver traversal, print output and a real OS-level reduced-motion preference run were not performed. Reduced-motion guards and keyboard-triggered motion suppression were reviewed and the keyboard replay path was exercised. Accessibility/performance scores cover automatic checks only. The science remains limited to this fixed collection and cohort, and its primary target remains missed.

Only the 72 reviewed allowlist paths are public. Raw upstream files, private browser evidence, paper copies, resumes, application records, portfolio tracking and outreach drafts remain excluded. No professor email or other outbound correspondence was sent by this project.
