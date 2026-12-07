# You're My Cup of Tea — Find Your Perfect Match

**IS 445 — Data Visualization | Final Project Part 3.1 | Editorial integration review draft**

Wonyoung Kim (wk15) · Manpreet Dhillon (mdhil2) · Koyou Wu (koyouwu2)

## Overview

Explore Chinese tea flavors, find teas based on your personal preferences, and compare your options. The public-facing experience follows four stages: **Explore → Match → Compare → Understand**.

| Visualization | Contributor | Purpose |
| --- | --- | --- |
| Interactive Flavor Atlas | Koyou Wu | Explore ten flavor families, drill down to individual notes, and select preferences; optional original human-recorded narration. |
| Main Ranking Visualization | Manpreet Dhillon | Score teas using selected flavor notes, body and estimated caffeine. The draft ranking module is a reconstruction of the documented method, not the original module. |
| Side-by-Side Comparison Heatmaps | Wonyoung Kim | Compare body, estimated caffeine and listed flavor notes for up to four teas, with high-contrast, text-only and larger-text options. |

## Data and methodology

[China Tea House dataset](https://chinatea.house/dataset/) — 136 unique tea records. The atlas uses project-defined flavor groups and normalized notes. The comparison preserves the catalog's flavor descriptors (trimmed and lowercased). Groups overlap; percentages do not sum to 100%. The dataset is a catalog, not a representative sample of all Chinese teas. Flavor descriptions are qualitative, and caffeine levels are estimates, not measurements.

The preference score uses the documented 60% flavor, 25% body, and 15% caffeine weights, rescaled when preferences are unspecified. Scores are not quality ratings. Compare the draft scoring and ranking chart with Manpreet's original module before submission.

## Run locally

Extract the ZIP into a project folder. Open that folder in VS Code (the folder containing `app.py`, not its parent). Use Python 3.10+ in a terminal opened at this folder:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The initial ranking asks users to choose preferences, and comparison asks them to select at least two actual teas. The screenshot was a layout illustration; no sample scores or placeholder teas are used.

The atlas component loads Vega, Vega-Lite and Vega-Embed from a CDN, so browser internet access is needed. Audio is optional, local and human-recorded. No external music is used.

## Files

- `app.py` — public application, linked workflow and article content
- `flavor_atlas.py`, `flavor_mapping.json` — atlas data and visualization logic
- `spoken_bubbles/` — custom interaction and 11 original WAV recordings
- `tea_match_ranker.py` — provisional reconstruction, pending review by Manpreet
- `tea_comparison.py` — adapted comparison chart from Wonyoung's supplied app
- `style.css`, `.streamlit/config.toml` — unified editorial styling
- `chinese-tea-dataset.json` — shared data source
- `AI_DISCLOSURE.md` — development history and contributor acknowledgments (merge with current team version)
- `INTEGRATION_NOTES.md` — changes and release checklist
- `static/source/` — source snapshots for links on the website; refresh after edits using `python refresh_source_links.py`

## Source citations and deployment

For direct GitHub code links set `PROJECT_REPO_URL` to the actual accessible team repository URL (assumes branch `main` and files at the root). Otherwise the app offers local static source links and direct download buttons. Test all links as a signed-out visitor after deployment. Keep your existing team AI disclosure and append the integration update if it has newer entries than this draft.

The assignment specifies Hugging Face Spaces; confirm whether the instructor's prior permission to use Streamlit Community Cloud extends to this final project. Add the final deployed URL and the team's final FP2 notebook link once verified. No paid hosting is required for local testing.

## AI assistance and accessibility

See [AI_DISCLOSURE.md](AI_DISCLOSURE.md). Keyboard and audio options in the atlas and alternate comparison views are designed to improve access, not to claim verified accessibility compliance. Test browser behavior and assistive technologies before submission.
