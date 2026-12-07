"""Wonyoung Kim's comparison heatmaps, adapted for the shared app with AI assistance.
Original chart encodings, accessibility modes, and technical comments retained.
"""
import pandas as pd
import streamlit as st
import altair as alt

def render_comparison(df, ranked_ids):
    st.markdown('<div class="section-rule"><span>03 / Compare</span><span>Tea characteristics</span></div>', unsafe_allow_html=True)
    st.header("Get to know your matches")
    st.write("Teas with similar match scores may still have different characteristics. Compare two to four teas side by side to see differences in body, estimated caffeine, and catalog flavor descriptions.")
    st.caption("Select bars in the ranking and use the button below to bring those teas into the comparison, or choose any teas directly. Select up to four.")
    st.caption("Ordered shades encode body and estimated caffeine. Checkmarks indicate a listed flavor; dashes mean it is not listed, not that it is absent. This chart uses the catalog's original flavor terms, unlike the atlas's normalized groups.")
    # Users select up to 4 teas
    ##Reference: https://docs.streamlit.io/develop/api-reference/widgets/st.multiselect
    if st.button("Use selected ranking teas", disabled=not ranked_ids, key="compare_from_rank"):
        st.session_state["compare_teas"] = df.set_index("id").loc[list(dict.fromkeys(ranked_ids))[:4], "name_en"].tolist()
    selected_teas = st.multiselect("Select teas to compare", options=df['name_en'].tolist(), max_selections=4, key="compare_teas")   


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
            color=alt.Color('body:O', title='Body Level', sort=body_order, scale=alt.Scale(domain=body_order, range=body_colors)),
            tooltip=['name_en:N', 'body:O']
        )

        # Add text labels to display body levels directly on the heatmap
        # Reference: https://altair-viz.github.io/user_guide/marks/text.html
        # With assistance from ChatGPT
        body_text = body_heatmap.mark_text(fontSize= cell_font_size, fontWeight='bold').encode(
                text='body:O',
                color=alt.condition((alt.datum.body == 'medium-full') | (alt.datum.body == 'full'), alt.value('white'), alt.value('black'))
        )

        # Combine the heatmap and text labels
        # Reference: https://altair-viz.github.io/user_guide/compound_charts.html
        body_chart = (body_heatmap + body_text).properties(
            title=alt.TitleParams(text='Body Comparison', anchor='start', frame= 'group', dx=0, fontSize=title_font_size),
            height=80
        )


    #Caffeine Chart
        # Ordinal order of caffeine levels
        caffeine_order = ['low', 'moderate', 'high']

        # Extract tea names and caffeine levels for the caffeine heatmap
        caffeine_df = comparison_df[['name_en', 'caffeine_level']].copy()

        # Create a heatmap to compare estimated caffeine levels
        ## References: https://altair-viz.github.io/user_guide/marks/rect.html & https://altair-viz.github.io/user_guide/generated/core/altair.Scale.html
        ## With assistance from ChatGPT
        caffeine_heatmap = alt.Chart(caffeine_df).mark_rect(stroke=cell_border, strokeWidth=1).encode(
            x=alt.X('name_en:N', title=None, sort=selected_teas, axis=None),
            color=alt.Color('caffeine_level:O', title='Estimated Caffeine Level', sort=caffeine_order, scale=alt.Scale(domain=caffeine_order, range=caffeine_colors)),
            tooltip=['name_en:N', 'caffeine_level:O']
        )

        # Add text labels with conditional colors to improve contrast
        ## References: https://altair-viz.github.io/user_guide/marks/text.html & https://altair-viz.github.io/user_guide/encodings/conditional.html
        ## With assistance from ChatGPT
        caffeine_text = caffeine_heatmap.mark_text(fontSize=cell_font_size,fontWeight='bold').encode(
            text='caffeine_level:O',
            color=alt.condition(alt.datum.caffeine_level == 'high', alt.value('white'), alt.value('black'))
        )

        # Combine the caffeine heatmap and text labels
        ## Reference: https://altair-viz.github.io/user_guide/compound_charts.html
        ## With assistance from ChatGPT
        caffeine_chart = (caffeine_heatmap + caffeine_text).properties(
            title=alt.TitleParams(text='Estimated Caffeine Comparison', anchor='start', frame= 'group', dx=0, fontSize=title_font_size),
            height=80
        )


    # Flavor Chart

        # Extract tea names and primary flavor characteristics
        flavor_df = comparison_df[['name_en', 'flavor_primary']].copy()

        # Split multiple flavor notes into individual rows
        ## References: https://pandas.pydata.org/docs/reference/api/pandas.Series.str.split.html & https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.explode.html
        ## With assistance from ChatGPT
        flavor_df['flavor_primary'] = flavor_df['flavor_primary'].str.split(',')
        flavor_df = flavor_df.explode('flavor_primary', ignore_index=True)

        # Remove unnecessary whitespace from flavor names
        flavor_df['flavor_primary'] = flavor_df['flavor_primary'].str.strip().str.lower()

        # Create a binary matrix representing the presence of each flavor
        ## References: https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html
        ## https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.gt.html
        ## With assistance from ChatGPT
        flavor_matrix = pd.crosstab(flavor_df['flavor_primary'], flavor_df['name_en']).reindex(columns=selected_teas, fill_value=0).gt(0).astype(int)

        # Convert the flavor matrix from wide format to long format
        ## References: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.melt.html
        ## With assistance from ChatGPT
        flavor_long = flavor_matrix.reset_index().melt(
            id_vars='flavor_primary',
            var_name='name_en',
            value_name='presence'
        )

        # Create a heatmap to compare primary flavor characteristics
        ## References: https://altair-viz.github.io/user_guide/marks/rect.html & https://altair-viz.github.io/user_guide/generated/core/altair.Scale.html
        ## With assistance from ChatGPT
        flavor_heatmap = alt.Chart(flavor_long).mark_rect(stroke=cell_border, strokeWidth=1).encode(
            x=alt.X('name_en:N', title=None, sort=selected_teas, axis=None),
            y=alt.Y('flavor_primary:N', title='Primary Flavor'),
            color=alt.Color('presence:N', title='Flavor Presence', scale=alt.Scale(domain=[0, 1], range=flavor_colors), legend=alt.Legend(labelExpr="datum.value == 1 ? 'Listed' : 'Not listed'")),
            tooltip=['name_en:N', 'flavor_primary:N', 'presence:N']
        )

        # Add symbols to indicate whether each flavor is listed
        ## References: https://altair-viz.github.io/user_guide/marks/text.html & https://altair-viz.github.io/user_guide/encodings/conditional.html
        ## With assistance from ChatGPT
        flavor_text = flavor_heatmap.mark_text(fontSize=symbol_font_size, fontWeight='bold'
        ).encode(
            text=alt.condition(alt.datum.presence == 1, alt.value('✓'), alt.value('–')),
            color=alt.condition(alt.datum.presence == 1, alt.value('white'), alt.value('#666666'))
        )

        # Combine the flavor heatmap and text symbols
        # Adjust chart height dynamically based on the number of unique flavors
        ## References: https://altair-viz.github.io/user_guide/compound_charts.html & https://altair-viz.github.io/user_guide/generated/core/altair.TitleParams.html
        ## With assistance from ChatGPT
        flavor_chart = (flavor_heatmap + flavor_text).properties(
            title=alt.TitleParams(text='Primary Flavor Comparison', anchor='start', frame='group', dx=0, fontSize=title_font_size),
            height=alt.Step(35)
        )



    #Comparison Chart

        # Combine the three heatmaps into a single comparison chart
        ## References: https://altair-viz.github.io/user_guide/compound_charts.html & https://altair-viz.github.io/user_guide/scale_resolve.html
        ## With assistance from ChatGPT
        comparison_chart = alt.vconcat(body_chart, caffeine_chart, flavor_chart, spacing=10
        ).resolve_scale(
            x='shared',
            color='independent'
          ).configure_axis(labelFontSize=axis_font_size, titleFontSize=title_font_size, labelColor='#302B23', titleColor='#302B23'
        ).configure_legend(labelFontSize=legend_font_size, titleFontSize=title_font_size, labelColor='#302B23', titleColor='#302B23').configure(background='#EAE5D6').configure_title(color='#302B23').configure_view(stroke=None)


        # Display tea characteristics as text for accessible viewing
        ## References: https://docs.streamlit.io/develop/api-reference/text/st.markdown & https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iterrows.html
        ## With assistance from ChatGPT
        if view_mode == 'Text-only':
            for _, tea in comparison_df.iterrows():

                # Add spaces between individual flavor notes
                ## Reference: https://docs.python.org/3/library/stdtypes.html#str.join
                flavors = ', '.join(
                    flavor.strip() for flavor in tea['flavor_primary'].split(',')
                )

                # Adjust text sizes based on the accessibility preference
                if large_text:
                    st.markdown(f"## {tea['name_en']}")
                    st.markdown(f"""
                    <ul style="font-size: 22px;">
                        <li><b>Body Level:</b> {tea['body']}</li>
                        <li><b>Estimated Caffeine Level:</b> {tea['caffeine_level']}</li>
                        <li><b>Primary Flavors:</b> {flavors}</li>
                    </ul>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"### {tea['name_en']}")
                    st.markdown(f"- **Body Level:** {tea['body']}")
                    st.markdown(f"- **Estimated Caffeine Level:** {tea['caffeine_level']}")
                    st.markdown(f"- **Primary Flavors:** {flavors}")

                st.divider()
        else:
            st.altair_chart(comparison_chart, use_container_width=True, theme=None)
