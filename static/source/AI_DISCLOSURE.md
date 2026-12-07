# AI use disclosure — ChatGPT (OpenAI)
Actual user requests: “ok, do not use Plotly , but use all the things you just mentioned” (formatting normalized); “oh, we need to add more interavtive feature, like sound, music or something like that”; “is there another better way to visualize the data? innchinese”; “ok great, add suitable sound to my part”. The user identified Supporting Chart 1 and requested the bubble chart with drill-down direction. AI helped implement data processing, bubble and detail charts, Streamlit controls, browser preview, original sound synthesis, Figma-importable design, and prose. Section-specific descriptions in the notebook summarize this assistance; they are not verbatim prompts. Previous provisional mapping is retained for team review. References below are relevant technical documentation, not a claim that every page was consulted during code generation.

- Dataset: https://chinatea.house/dataset/
- Pandas: https://pandas.pydata.org/docs/reference/
- Vega-Lite circle marks: https://vega.github.io/vega-lite/docs/point.html
- Vega-Lite selection: https://vega.github.io/vega-lite/docs/selection.html
- Streamlit chart: https://docs.streamlit.io/develop/api-reference/charts/st.vega_lite_chart
- Streamlit audio: https://docs.streamlit.io/develop/api-reference/media/st.audio
- Python wave: https://docs.python.org/3/library/wave.html
- Web Audio API: https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API
- Assignment: IS 445 FP3.1 instructions supplied by user.

Review code, grouping, visual accuracy, audio levels, accessibility, and integration before submission. No external music is used.

## Spoken-label accessibility update
Actual user prompt: “I want to add sound effect once I click on any bubbles:” (with screenshot), followed by “a sound that say the category name so that blind people can know”. AI assistance: created a local Streamlit component using the existing Vega-Lite bubble specification, generated English speech WAV files with eSpeak for each family name and its distinct tea count and percentage, connected speech to direct bubble/menu selection, and added a keyboard menu, live text status, replay, stop and volume controls. Audio is opt-in. No new visualization library or external voice recording is used. Relevant documentation: https://docs.streamlit.io/develop/concepts/custom-components/components-v1/intro ; https://docs.streamlit.io/develop/api-reference/custom-components/st.components.v1.declare_component ; https://developer.mozilla.org/en-US/docs/Web/API/HTMLMediaElement/play . Browser and screen-reader testing remains necessary.

## Human-recorded narration update
Actual user prompt: “ok, create the new one usung these files” (with ZIP containing 11 M4A recordings). AI assistance: mapped filenames to the ten existing flavor categories, converted the author's recordings to mono WAV and adjusted loudness, connected click/menu and instruction buttons to the local recordings, and updated preview and documentation. Voice recordings are user-supplied, not AI-generated. Earlier eSpeak narration has been replaced. References: https://ffmpeg.org/ffmpeg-filters.html#loudnorm ; https://developer.mozilla.org/en-US/docs/Web/API/HTMLMediaElement/play ; existing project dataset and computed family counts. References are supporting documentation.


### Layout repair — AI assistance
- Actual user prompt: “why is it all blank here” (with screenshot).
- AI assistance: changed custom component iframe sizing to measure a dedicated content wrapper, deduplicate height updates and avoid viewport-based growth. No data or audio changes.
- Reference: https://developer.mozilla.org/en-US/docs/Web/API/Element/getBoundingClientRect and https://developer.mozilla.org/en-US/docs/Web/API/ResizeObserver (reference documentation).

## Editorial design revision
- Actual user prompt: “install heydamir/unslop, help me fix the website design,”.
- AI assistance: reviewed the provided app code; redesigned typography, spacing, chart labels, voice controls, and preference display; removed the previously requested synthesized-sound section from the app. Existing human recordings, data and matching logic retained.
- Design reference: [Unslop by Damir Sokolovsky (@heydamir)](https://github.com/heydamir/unslop), CC BY 4.0. The source guide was read online; installation was blocked by network restrictions. No external skill scripts were executed.
- Testing: see README for environment limitations.

## AI Use — Main Ranking Visualization (Manpreet Dhillon)

**User prompt excerpt (from the supplied team disclosure):** “my role is to do the main visualization - interactive ranking chart part” for “You’re my cup of tea - Find your Perfect Match.”

**AI assistance:** ChatGPT helped draft ranking code and scoring approach. With all preferences selected, flavor contributes 60%, body 25%, and estimated caffeine 15%. Flavor credit is the fraction of selected notes listed for a tea; body and caffeine use exact matches. Unspecified preferences are excluded and remaining weights are rescaled. The score is a project-defined preference aid, not a quality rating. The supplied combined app imports a separate ranking module that was not included in the files used for this integration draft. The draft includes an explicitly identified AI-assisted reconstruction, not Manpreet's original module.

**References:** [China Tea House](https://chinatea.house/dataset/), [Streamlit chart API](https://docs.streamlit.io/develop/api-reference/charts/st.vega_lite_chart), [Vega-Lite selections](https://vega.github.io/vega-lite/docs/selection.html).

## AI Use — Supporting Chart 2: Side-by-Side Comparison Heatmap (Wonyoung Kim)

**User request summary (from the supplied team disclosure):** Develop a side-by-side comparison heatmap for body, estimated caffeine and primary flavors, with high-contrast, text-only and larger-text viewing options.

**AI assistance:** ChatGPT supported preprocessing, Altair heatmaps, independent color scales, conditional text, flavor presence indicators, accessibility controls and debugging. The original supplied comparison code includes specific AI acknowledgments and technical references. The integration draft refactors it into a function using the shared dataset and preserves the comparison controls and chart encodings.

**References:** [Pandas](https://pandas.pydata.org/docs/reference/), [Altair documentation](https://altair-viz.github.io/), [Streamlit Altair chart](https://docs.streamlit.io/develop/api-reference/charts/st.altair_chart).

## AI Use — Role 2 and Role 3 Integration Draft (Koyou Wu)

**Actual user prompt:** “do role 2 and 3 at the same time!”

**AI assistance:** ChatGPT merged the supplied combined atlas/ranking app and separate comparison app; repaired the indentation error; created a shared-data comparison function and explicit ranking-to-comparison handoff; reconstructed a provisional ranking module from the supplied scoring description; unified the editorial palette and section sequence; drafted explanatory text, references, README and review notes. Original human recordings and the atlas module were retained from the supplied prior project assets. The comparison heatmaps were adapted from Wonyoung's code rather than replaced. The draft uses Georgia as a fallback rather than distributing the Astralaga font whose licensing has not been confirmed.

**Verification:** Python syntax, data counts, audio file/manifest consistency, and ranking calculations were checked locally. Full Streamlit, Vega-Lite/Altair rendering, audio playback, accessibility, source links and deployment remain unverified because the necessary runtime packages could not be installed in the available environment. The team must review the reconstructed ranking implementation and merge this disclosure with its latest approved version before submission.

References in this document are supporting documentation, not a claim that every page was directly consulted for this integration.

## AI Use — Screenshot-based editorial refinement (Koyou Wu)

**Actual user prompt:** “based on this, give me all the file I need:” (with the layout reference screenshot).

**AI assistance:** Adapted the existing integration draft to the supplied layout, including centered typography, introduction, chapter dividers, shortlist placement and compact source credits. Retained the real dataset, original recordings and existing chart logic. The screenshot is a design reference, not a source of numeric data. The provisional ranking implementation still requires team review; browser rendering remains unverified.
