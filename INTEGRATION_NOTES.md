# Integration draft — team review required

Built from the two supplied `app.py` text files and earlier Flavor Atlas assets. This does not modify the shared GitHub repository. Review with Manpreet and Wonyoung before merging.

## Key changes

- Fixed invalid indentation in the combined app, moved source credits and atlas findings to the end of the page.
- Used one JSON dataset instead of maintaining separate CSV and JSON sources. Comparison uses trimmed/lowercased original flavor labels, while matching uses normalized notes.
- Kept the original comparison's three heatmaps and viewing options. Added an explicit button to populate the comparison from ranking selections; selects at most four teas, with manual editing available.
- Reconstructed the missing `tea_match_ranker.py` from the documented weights. Chose a top-15 chart and alphabetical ordering for tied scores. The original ranking module was not supplied; review these choices with Manpreet. If replacing the module, check the `rank_teas` signature, score field (`match_score`), `ranking_spec` and `tea_pick` selection contract used in `app.py`.
- Applied beige editorial theme, readable Georgia headings, consistent section markers and connecting narrative. No custom font file is included. Preserve licensed font settings separately if desired.
- Included static source snapshots and direct download controls; configure accessible GitHub links for the final version.

## Before merging

1. Compare this draft to the current shared repo; save a backup or create a review branch. Do not overwrite teammates' newer work or AI disclosures.
2. Review the reconstructed ranking module against the original and confirm how many teas to display.
3. Install requirements; start the app from this folder. Test the three views, change preferences, add and clear selected notes, select ranking bars, populate comparison, select two/four teas, test all accessibility modes and volume controls. Test narrow screens and keyboard/screen-reader behavior.
4. Verify titles, legends, chart encodings, data text, and narration. Confirm color contrast including high contrast mode.
5. Refresh source copies (`python refresh_source_links.py`) or configure actual repo URL. Test citation and data links without a login. Confirm final hosting and Canvas submission.

## Checks performed

`python -m py_compile` succeeded for application modules. Data checks: 136 unique teas; ten families; all ten category narration manifest counts and percentages match the computed results; eleven WAV files present. Score calculations checked against hand-computed cases. Streamlit and Altair are not installed and package installation failed, so browser rendering and interactions have not been tested. The original notebook is retained as an earlier atlas development record, not the final group FP2 dashboard.

## Editorial layout revision

The supplied screenshot was used for the centered title, byline, introduction, numbered chapters and compact source footer. The charts still use real catalog records and preserve their controls; the illustrative Tea A/B/C and Tea 1–5 entries are not included. The archive has files directly at its root to avoid the extra nested folder. The ranking reconstruction and runtime testing caveats remain.
