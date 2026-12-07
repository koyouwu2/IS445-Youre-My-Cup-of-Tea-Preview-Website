"""Wonyoung Kim's comparison heatmaps, adapted for the shared app with AI assistance.
Original chart encodings, accessibility modes, and technical comments retained.
"""
import pandas as pd
import streamlit as st
import altair as alt

def render_comparison(df, ranked_ids, top_ranked_ids=()):
    st.markdown('<div class="section-rule"><span>03 / Compare</span><span>Tea characteristics</span></div>', unsafe_allow_html=True)
    st.header("Get to know your matches")
    st.write("Teas with similar match scores may still have different characteristics. Compare two to four teas side by side to see differences in body, estimated caffeine, and catalog flavor descriptions.")
    st.caption("Choose 2–4 teas below, or bring your matches from the ranking chart into the comparison.")
    st.caption("Ordered shades encode body and estimated caffeine. Checkmarks indicate a listed flavor; dashes mean it is not listed, not that it is absent. This chart uses the catalog's original flavor terms, unlike the atlas's normalized groups.")
    # AI-assisted feedback revision: give a clear fallback when no bars are selected.
    id_to_name = df.drop_duplicates("id").set_index("id")["name_en"].to_dict()
    chosen_ids = list(dict.fromkeys(i for i in ranked_ids if i in id_to_name))[:4]
    fallback_ids = list(dict.fromkeys(i for i in top_ranked_ids if i in id_to_name))[:4]
    if chosen_ids:
        st.caption(f"{len(chosen_ids)} ranking tea(s) ready to compare. Select at least two for the heatmaps.")
        import_ids = chosen_ids
        button_label = "Use selected ranking teas"
    else:
        import_ids = fallback_ids
        button_label = "Use top ranking teas"
        if fallback_ids:
            st.caption("No ranking bars selected yet. Use your top matches, or Shift-click multiple bars above.")
        else:
            st.caption("Choose preferences in Match to get ranked teas, or select teas directly below.")
    if st.button(button_label, key="compare_from_rank", disabled=not import_ids):
        st.session_state["compare_teas"] = list(dict.fromkeys(id_to_name[i] for i in import_ids))
    selected_teas = st.multiselect("Select teas to compare", options=df['name_en'].unique().tolist(), max_selections=4, key="compare_teas")


    # Provide accessible viewing options
    ## References: https://docs.streamlit.io/develop/api-reference/layout/st.expander & https://docs.streamlit.io/develop/api-reference/widgets/st.radio
    ## With assistance from ChatGPT
    with st.expander("Accessibility Settings"):
        view_mode = st.radio("Select a viewing mode", options=['Standard', 'High Contrast', 'Text-only'], index=0, horizontal=True)

        # Allow users to increase chart text sizes
        ## Reference: https://docs.streamlit.io/develop/api-reference/widgets/st.checkbox
        ## With assistance from ChatGPT
        large_text = st.checkbox("Larger Text", value=False)


    # Filter the dataset based on the user's tea selections and retain relevant English name, primary flavor, body level, and caffeien level columns
    ##References: https://pandas.pydata.org/docs/reference/api/pandas.Series.isin.html
    ##With assistance from ChatGPT
    comparison_df = df[df['name_en'].isin(selected_teas)][['name_en', 'flavor_primary', 'body', 'caffeine_level']]


    # Require at least two teas for comparison
    ##References: https://docs.streamlit.io/develop/api-reference/status/st.info
    ##With assistance from ChatGPT
    if len(selected_teas) < 2:
        st.info("Select at least two teas to compare their characteristics.")
    else:
        # Define color schemes based on the selected viewing mode
        ## With assistance from ChatGPT
        if view_mode == 'High Contrast':
            body_colors = ['#FFFFFF', '#D4D4D4', '#999999', '#555555', '#000000']
            caffeine_colors = ['#FFFFFF', '#999999', '#000000']
            flavor_colors = ['#FFFFFF', '#000000']
            cell_border = '#000000'
        else:
            body_colors = ['#DADAEB', '#BCBDDC', '#9E9AC8', '#756BB1', '#54278F']
            caffeine_colors = ['#FDAE6B', '#FD8D3C', '#D94801']
            flavor_colors = ['#F0F0F0', '#4F7950']
            cell_border = '#FFFFFF'

        # Define font sizes based on the user's accessibility preference
        ## With assistance from ChatGPT
        if large_text:
            axis_font_size = 16
            legend_font_size = 16
            title_font_size = 19
            cell_font_size = 18
            symbol_font_size = 20
        else:
            axis_font_size = 13
            legend_font_size = 13
            title_font_size = 14
            cell_font_size = 14
            symbol_font_size = 16

        # Define the ordinal order of tea body levels
        body_order = ['light', 'light-medium', 'medium', 'medium-full', 'full']

        # Extract tea names and body levels for the body heatmap
        body_df = comparison_df[['name_en', 'body']].copy()

        # Create a heatmap to compare tea body levels
        # References: https://altair-viz.github.io/user_guide/marks/rect.html & https://docs.streamlit.io/develop/api-reference/charts/st.altair_chart
        # With assistance from ChatGPT
        body_heatmap = alt.Chart(body_df).mark_rect(stroke=cell_border, strokeWidth=1).encode(
            x=alt.X('name_en:N', title=None, sort=selected_teas,  axis=alt.Axis(orient='top',labelAngle=0, labelAlign='center', labelLimit=0, labelFontSize= axis_font_size, labelFontWeight='bold', labelOverlap=False, labelPadding=25, labelBaseline='bottom', labelExpr="split(replace(datum.label, ' (', '|('), '|')")), #Referred to: # https://altair-viz.github.io/user_guide/generated/core/altair.Axis.html
