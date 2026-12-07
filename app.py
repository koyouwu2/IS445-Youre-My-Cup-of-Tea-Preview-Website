"""IS 445 FP3.1 — You're My Cup of Tea Streamlit app.
Includes the flavor atlas, tea ranking and comparison heatmaps.
Integration draft; see AI_DISCLOSURE.md and INTEGRATION_NOTES.md.

Vega-Lite only (no Plotly).
AI-assisted build; see AI_DISCLOSURE.md.
"""

import json
import base64

import streamlit as st
import streamlit.components.v1 as components
from tea_match_ranker import rank_teas, ranking_spec, selected_values as ranking_selected_values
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
