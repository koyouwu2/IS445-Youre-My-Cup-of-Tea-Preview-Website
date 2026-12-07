"""IS 445 FP3.1 — You're My Cup of Tea Streamlit app.
Includes the flavor atlas, tea ranking and comparison heatmaps.
Integration draft; see AI_DISCLOSURE.md and INTEGRATION_NOTES.md.

Vega-Lite only (no Plotly).
AI-assisted build; see AI_DISCLOSURE.md.
"""

import json

import streamlit as st
import streamlit.components.v1 as components
from tea_match_ranker import rank_teas, ranking_spec
from tea_comparison import render_comparison
import os

from flavor_atlas import (
    ROOT,
    COLORS,
    load_data,
    atlas_data,
    family_spec,
    detail_spec,
    matching_teas,
    selected_values
)


# Website color palette

PAPER = "#EAE5D6"
INK = "#302B23"
MUTED = "#6B6252"
LINE = "#C9C1AE"
ACCENT = "#514A37"
SECONDARY = "#D8D2BF"


# Human-recorded audio component

spoken_bubbles = components.declare_component(
    "atlas_spoken_bubbles",
    path=str(ROOT / "spoken_bubbles")
)


# 1. Interactive spoken bubble chart

def spoken_family_picker(families):

    """
    Render the spoken bubble chart and return
    the currently selected flavor family.
    """

    spec = family_spec(families)

    spec["background"] = "transparent"

    # One parameter controls the highlighted bubble
    # and the corresponding detail panel.

    circle = spec["layer"][0]

    circle.pop("params", None)

    spec["params"] = [
        {
            "name": "activeFamily",
            "value": "Floral"
        }
    ]

    circle["encoding"]["stroke"] = {
        "condition": {
            "test": "datum.family === activeFamily",
            "value": INK
        },
        "value": PAPER
    }

    # Load human-recorded audio information.

    recordings = json.loads(
        (
            ROOT
            / "spoken_bubbles"
            / "recording_manifest.json"
        ).read_text(encoding="utf-8")
    )

    rows = []

    for r in families.itertuples(index=False):

        rec = recordings[r.family]

        if (
            rec["tea_count"],
            rec["percent"]
        ) != (
            int(r.tea_count),
            float(r.percent)
        ):

            st.warning(
                "Catalog counts no longer match the recorded narration. "
                "Re-record or refresh the manifest before publishing."
            )

        rows.append(
            {
                "family": r.family,
                "tea_count": int(r.tea_count),
                "percent": float(r.percent),
                "audio": rec["audio"]
            }
        )

    selected = spoken_bubbles(
        spec=spec,
        rows=rows,
        initial="Floral",
        default="Floral",
        key="atlas_spoken_family_picker"
    )

    return (
        selected
        if selected in families["family"].tolist()
        else "Floral"
    )


# 2. Render the interactive flavor atlas

def render_flavor_atlas(df, raw, notes):

    """
    Supporting Chart 1.

    Call before the ranking chart.
    Returns the current flavor selections.
    """


    families, detail = atlas_data(df, notes)


    # Section 01 — Explore

    st.markdown(
        '<div class="section-rule">'
        '<span>01 / Explore</span>'
        '<span>Flavor atlas</span>'
        '</div>',
        unsafe_allow_html=True
    )

    st.header("What's your type?")

    st.write(
        "Tea can taste floral, fruity, roasted, or even woody. "
        "Select a circle to explore a flavor family and discover "
        "how often its individual notes appear in the catalog. "
        "Larger circles represent flavors found in more teas, "
        "not stronger flavors."
    )

    st.caption(
        f"{len(df)} teas · {len(families)} flavor families. "
        "Circle area represents distinct tea records, "
        "not flavor intensity."
    )


    # Two-column visualization layout

    left, right = st.columns(
        [1.08, 1],
        gap="large"
    )


    # Left column — Interactive bubble chart

    with left:

        family = spoken_family_picker(families)


    # Right column — Flavor detail chart

    with right:

        info = families.loc[
            families["family"].eq(family)
        ].iloc[0]

        st.markdown(
            '<div class="detail-kicker">'
            'Inside the family'
            '</div>',
            unsafe_allow_html=True
        )

        st.subheader(family)


        # Selected flavor statistics

        st.markdown(
            f'<div class="stat-line">'
            f'<strong>{int(info.tea_count)}</strong>'
            f'<span>'
            f'of {len(df)} teas<br>'
            f'{info.percent:.1f}% of the catalog'
            f'</span>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "Select individual notes below "
            "to add them to your preferences."
        )


        # Search box removed.
        # Display all notes within the selected family.

        query = ""

        d = detail[
            detail["family"].eq(family)
            & detail["note"].str.contains(
                query.strip(),
                case=False,
                regex=False
            )
        ]


        # Interactive drill-down bar chart

        if d.empty:

            clicked_notes = []
            keyboard_notes = []

            st.info(
                "Nothing here matches that."
            )

        else:

            chart_spec = detail_spec(
                detail,
                family,
                query
            )

            chart_spec["background"] = "transparent"

            note_event = st.vega_lite_chart(
                spec=chart_spec,
                theme=None,
                key=f"atlas_notes_{family}_{query}",
                on_select="rerun",
                selection_mode="note_pick",
                use_container_width=True
            )

            clicked_notes = selected_values(
                note_event,
                "note_pick",
                "note"
            )


            # Keyboard-accessible note selection

            keyboard_notes = st.multiselect(
                "Select notes using the keyboard",
                d["note"].tolist(),
                key=f"atlas_notes_menu_{family}_{query}"
            )


        # Add the entire flavor family

        if st.button(
            "Add flavor family",
            key="atlas_add_family"
        ):

            st.session_state["atlas_preferences"] = sorted(
                set(
                    st.session_state.get(
                        "atlas_preferences",
                        []
                    )
                )
                | {f"family:{family}"}
            )


        # Combine chart and keyboard selections.

        chosen = sorted(
            set(clicked_notes + keyboard_notes)
        )


        # Add individual flavor notes

        if st.button(
            "Add selected notes",
            disabled=not chosen,
            key="atlas_add_notes"
        ):

            st.session_state["atlas_preferences"] = sorted(
                set(
                    st.session_state.get(
                        "atlas_preferences",
                        []
                    )
                )
                | {
                    f"note:{x}"
                    for x in chosen
                }
            )


    # Keep the shortlist inside Explore rather than creating another chapter.
    st.markdown('<div class="shortlist-rule"></div>', unsafe_allow_html=True)
    st.subheader("Your flavor shortlist")


    # Available flavor families and individual notes

    all_keys = [
        f"family:{x}"
        for x in families["family"]
    ] + [
        f"note:{x}"
        for x in sorted(detail["note"].unique())
    ]


    # Save preferences between Streamlit reruns.

    if "atlas_preferences" not in st.session_state:

        st.session_state["atlas_preferences"] = []


    # Clear all preferences

    if st.button(
        "Clear preferences",
        key="atlas_clear"
    ):

        st.session_state["atlas_preferences"] = []


    # User's selected preferences

    keys = st.multiselect(
        "Your selections",
        all_keys,
        format_func=lambda x: (
            f"{x.split(':', 1)[1]} "
            f"({x.split(':', 1)[0]})"
        ),
        key="atlas_preferences"
    )


    # Find teas matching the selected preferences.

    matched, selected_notes = matching_teas(
        df,
        notes,
        keys
    )


    # Save information for the team ranking chart.
    # These variables are not displayed to the public.

    st.session_state["selected_flavor_keys"] = keys

    st.session_state["selected_flavor_notes"] = (
        selected_notes
    )

    st.session_state["matching_tea_ids"] = (
        matched["id"].tolist()
    )


    # Display different messages depending on
    # whether preferences have been selected.

    if keys:

        shortlist_label = "teas match at least one preference"

        shortlist_detail = (
            f"out of {len(df)} catalog records"
        )

    else:

        shortlist_label = "teas to explore"

        shortlist_detail = (
            "Select a flavor to start your shortlist"
        )


    # Display matching tea statistics.

    st.markdown(
        f'<div class="stat-line">'
        f'<strong>{len(matched)}</strong>'
        f'<span>'
        f'{shortlist_label}<br>'
        f'{shortlist_detail}'
        f'</span>'
        f'</div>',
        unsafe_allow_html=True
    )


    # Explain how the shortlist works.

    st.write(
        "Your shortlist is a starting point for discovery. "
        "Each tea is included if it contains at least one of "
        "your selected flavor preferences. "
        "A match does not measure flavor strength "
        "or predict how much you will enjoy a tea."
    )


    # Display matching tea records.

    with st.expander("See which teas"):

        st.dataframe(
            matched[
                [
                    "name_en",
                    "category",
                    "body",
                    "caffeine_level"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )


    # Return the user's preferences for team integration.

    return {
        "selected_flavor_keys": keys,
        "selected_flavor_notes": selected_notes,
        "matching_tea_ids": matched["id"].tolist()
    }


def render_findings(df, families, detail):
    # Section 04 — Understand

    st.markdown(
        '<div class="section-rule">'
        '<span>04 / Understand</span>'
        '<span>Findings &amp; insights</span>'
        '</div>',
        unsafe_allow_html=True
    )

    st.subheader("What makes a tea your perfect match?")

    # Calculate flavor statistics dynamically.
    top = families.sort_values("tea_count", ascending=False).iloc[0]
    floral = families.loc[families["family"].eq("Floral")].iloc[0]
    mineral = families.loc[families["family"].eq("Mineral & savory")].iloc[0]

    # Connect the three visualizations in the project's final narrative.
    st.write(
        "Finding your favorite tea is about more than choosing a familiar flavor. "
        "Our catalog reveals a wide variety of characteristics, from delicate floral "
        "notes to rich, roasted flavors. "
        f"{top['family']} is the most common flavor family, appearing in "
        f"{top['percent']:.1f}% of the teas in this catalog. "
        f"Floral notes appear in {floral['percent']:.1f}%, while mineral and savory "
        f"notes are less common at {mineral['percent']:.1f}%."
    )

    st.write(
        "However, flavor is only one part of the experience. Body and estimated "
        "caffeine levels also play a role in finding a tea that suits your preferences. "
        "Our ranking visualization brings these characteristics together, helping "
        "you discover teas that align with what you enjoy."
    )

    st.write(
        "Even teas with similar match scores can have different characteristics. "
        "The side-by-side comparison allows you to look beyond the ranking and "
        "explore what makes each tea unique."
    )

    # Data methodology and limitations
    with st.expander("Behind the Data: Methodology & Limitations"):
        st.markdown(
            """
**Flavor Atlas:** We chose a bubble chart to make exploring tea flavors more intuitive and engaging. Larger bubbles represent flavor families found in more teas, and different colors help distinguish each group. The linked bar chart makes it easier to compare individual flavor notes. Since a tea can belong to more than one flavor family, the percentages do not add up to 100%.

**Tea Match Ranking:** We use a horizontal bar chart to show how well each tea matches your preferences. Flavor accounts for 60% of the match score, followed by body (25%) and estimated caffeine level (15%). If you leave a preference unspecified, the remaining weights are adjusted accordingly.

**Side-by-Side Comparison:** We chose heatmaps to make it easier to spot similarities and differences between teas. Different shades of color represent lighter or fuller bodies and lower or higher caffeine levels, while checkmarks and dashes show whether a particular flavor is listed.

**Data Limitations:** Our dataset comes from a single tea catalog, so it does not represent all Chinese teas. Flavor descriptions are subjective, the flavor groups were created for this project, and caffeine levels are estimated rather than directly measured. The match score is meant to help you discover teas you might enjoy, not to determine which tea is objectively better.
"""
        )

        # Retain the original flavor-note frequency table.
        st.caption("Flavor-note counts: distinct tea records, with seven word-form variants standardized.")
        st.dataframe(
            detail,
            hide_index=True,
            use_container_width=True
        )


# 3. Main Streamlit application

if __name__ == "__main__":

    st.set_page_config(
        page_title="You're My Cup of Tea",
        layout="wide"
    )


    # Load the external CSS stylesheet.

    st.markdown(
        "<style>"
        + (ROOT / "style.css").read_text(
            encoding="utf-8"
        )
        + "</style>",
        unsafe_allow_html=True
    )


    # Editorial masthead, centered title and author byline.
    st.markdown(
        '<div class="masthead"><span>IS 445 · Chinese tea catalog</span></div>'
        '<div class="hero-block">'
        '<h1 class="hero">You’re my <em>cup of tea.</em></h1>'
        '<p class="hero-subtitle">Find your perfect match.</p>'
        '<p class="byline">Wonyoung Kim · Manpreet Dhillon · Koyou Wu</p>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="section-rule"><span>Introduction</span></div>', unsafe_allow_html=True)
    st.write(
        "Some people enjoy delicate floral notes, while others prefer rich, roasted or earthy flavors. "
        "Explore the China Tea House catalog, refine your choices by body and estimated caffeine, "
        "and compare the teas that interest you."
    )

    # Render the flavor atlas and get its selected flavor notes.
    df, raw_notes, normalized = load_data()
    atlas_result = render_flavor_atlas(df, raw_notes, normalized)
    selected_flavor_notes = atlas_result["selected_flavor_notes"]


    st.markdown(
        '<div class="section-rule">'
        '<span>02 / Match</span>'
        '<span>Your tea ranking</span>'
        '</div>',
        unsafe_allow_html=True
    )

    st.header("Find your perfect match")
    st.write("Flavor is only one part of the tea-drinking experience. Body describes how light or full a tea may feel. Estimated caffeine offers another way to narrow your choices. Combine these preferences with the flavors you selected above to discover possible matches.")
    st.caption("The score reflects your preferences, not tea quality. Flavor contributes 60%, body 25%, and caffeine 15% when all three are specified. Unspecified preferences are excluded and the remaining weights are rescaled.")
    st.caption("Horizontal bars share a 0–100% scale for easy comparison. A darker bar highlights your selection. Click a bar; Shift-click to select multiple teas.")
    body_order = ["light", "light-medium", "medium", "medium-full", "full"]
    available_bodies = set(
        df["body"].dropna().astype(str).str.strip().str.casefold()
    )
    body_options = [body for body in body_order if body in available_bodies]

    left, right = st.columns(2)

    with left:
        preferred_body = st.selectbox(
            "Preferred tea body",
            ["Any"] + body_options,
            key="match_body"
        )

    with right:
        preferred_caffeine = st.selectbox(
            "Estimated caffeine level",
            ["Any", "low", "moderate", "high"],
            key="match_caffeine"
        )

    ranked = rank_teas(
        df,
        selected_flavor_notes=selected_flavor_notes,
        preferred_body=preferred_body,
        preferred_caffeine=preferred_caffeine,
        normalized=normalized
    )

    selected_ids = []
    if ranked.empty:
        st.info(
            "Choose a flavor, body, or estimated caffeine preference "
            "to see your matches."
        )
    else:
        event = st.vega_lite_chart(
            spec=ranking_spec(ranked),
            key="tea_match_rank_chart",
            on_select="rerun",
            selection_mode="tea_pick",
            theme=None,
            use_container_width=True
        )

        selected_ids = selected_values(event, "tea_pick", "id")
        selected_ids = [i for i in selected_ids if i in set(ranked["id"])]
        with st.expander("Ranking details (table)"):
            st.dataframe(ranked[["name_en", "body", "caffeine_level", "match_score"]].rename(columns={"match_score": "Match score (%)"}), hide_index=True, use_container_width=True)
    st.session_state["ranked_selected_tea_ids"] = selected_ids
    render_comparison(df, selected_ids)
    families, detail = atlas_data(df, normalized)
    render_findings(df, families, detail)
    st.write("Use the three views together: the atlas helps you discover flavor families, the ranking helps you narrow your choices, and the comparison lets you evaluate differences. A high match score is a starting point for exploration, not a guarantee of enjoyment.")
    st.markdown('<div class="section-rule"><span>References &amp; credits</span></div>', unsafe_allow_html=True)
    st.subheader("Sources & credits")
    st.markdown("**Dataset:** [China Tea House](https://chinatea.house/dataset/). All visualizations are original, AI-assisted work by the project team, using Vega-Lite directly or through Altair.")
    st.markdown("**Contributors:** Manpreet Dhillon — ranking concept and scoring method; Koyou Wu — interactive Flavor Atlas and original narration; Wonyoung Kim — comparison heatmaps and viewing options. Integration draft prepared with ChatGPT assistance.")
    repo = os.environ.get("PROJECT_REPO_URL", "").rstrip("/")
    source_files = [("Application", "app.py"), ("Flavor Atlas", "flavor_atlas.py"), ("Spoken interaction", "spoken_bubbles/index.html"), ("Ranking", "tea_match_ranker.py"), ("Comparison heatmaps", "tea_comparison.py"), ("AI disclosure", "AI_DISCLOSURE.md")]
    links = []
    for label, filename in source_files:
        url = f"{repo}/blob/main/{filename}" if repo else f"./app/static/source/{filename}"
        links.append(f"[{label}]({url})")
    st.markdown("**Source files:** " + " · ".join(links))
    with st.expander("Download source files and disclosure"):
        for label, filename in source_files:
            st.download_button(f"Download {label}", (ROOT / filename).read_bytes(), file_name=filename.split("/")[-1], key=f"source_{filename}", mime="text/plain")
    st.caption("Review the AI disclosure for the provisional ranking implementation and outstanding testing limitations.")
