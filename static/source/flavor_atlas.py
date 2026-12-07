"""AI-assisted FP3.1 module. See notebook and AI_DISCLOSURE.md."""

from pathlib import Path
import json
import math
import pandas as pd


ROOT = Path(__file__).resolve().parent


# Website color palette

PAPER = '#EAE5D6'
INK = '#302B23'
MUTED = '#6B6252'
LINE = '#C9C1AE'
SECONDARY = '#D8D2BF'


# Flavor family colors
# Project-specific categories, not an official sensory taxonomy.

COLORS = {
    'Floral': '#A65B78',
    'Fruity': '#C77A46',
    'Sweet': '#BF9338',
    'Nutty & grain': '#997443',
    'Roasted & smoky': '#835F53',
    'Earthy & woody': '#726B58',
    'Vegetal & herbal': '#63834E',
    'Mineral & savory': '#4B828A',
    'Taste & mouthfeel': '#8073A4',
    'Other descriptors': '#9A9283'
}


# 1. Load and clean the dataset

def load_data(path=ROOT / 'chinese-tea-dataset.json'):

    df = pd.DataFrame(
        json.loads(
            Path(path).read_text(encoding='utf-8')
        )['teas']
    )

    assert df.id.notna().all() and df.id.is_unique

    mapping = json.loads(
        (ROOT / 'flavor_mapping.json').read_text(
            encoding='utf-8'
        )
    )

    long = (
        df[['id', 'name_en', 'category', 'flavor_primary']]
        .assign(
            raw_note=lambda x: x.flavor_primary.str.split(',')
        )
        .explode('raw_note')
    )

    long['raw_note'] = (
        long.raw_note.str.strip().str.lower()
    )

    long = (
        long.dropna(subset=['raw_note'])
        .query("raw_note != ''")
        .drop_duplicates(['id', 'raw_note'])
    )

    missing = set(long.raw_note) - set(mapping)

    if missing:
        raise ValueError(
            f'Unmapped terms: {sorted(missing)}'
        )

    long['note'] = long.raw_note.map(
        lambda x: mapping[x]['note']
    )

    long['family'] = long.raw_note.map(
        lambda x: mapping[x]['family']
    )

    normalized = long.drop_duplicates(
        ['id', 'note']
    ).copy()

    return df, long, normalized


# 2. Find matching teas

def matching_teas(df, normalized, keys):

    """
    Return matching tea records and selected flavor notes.
    Multiple selections use OR logic.
    Empty selection returns all teas.
    """

    keys = set(keys)

    families = {
        k[7:] for k in keys
        if k.startswith('family:')
    }

    notes = {
        k[5:] for k in keys
        if k.startswith('note:')
    }

    expanded = notes | set(
        normalized.loc[
            normalized.family.isin(families),
            'note'
        ]
    )

    chosen = normalized[
        normalized.note.isin(expanded)
    ]

    result = (
        df.copy()
        if not keys
        else df[df.id.isin(chosen.id)].copy()
    )

    return result, sorted(expanded)


# 3. Prepare data for the flavor atlas

def atlas_data(df, notes):

    """
    Bubble area represents the number of distinct tea IDs,
    not flavor intensity or flavor associations.
    """

    n = df.id.nunique()

    families = (
        notes.groupby('family')
        .id.nunique()
        .reindex(list(COLORS))
        .dropna()
        .rename('tea_count')
        .reset_index()
    )

    families['percent'] = (
        100 * families.tea_count / n
    ).round(1)

    # 3–4–3 bubble arrangement

    positions = [
        (0.5, 0),
        (1.5, 0),
        (2.5, 0),

        (0, 1),
        (1, 1),
        (2, 1),
        (3, 1),

        (0.5, 2),
        (1.5, 2),
        (2.5, 2)
    ]

    families['col'] = [
        positions[i][0]
        for i in range(len(families))
    ]

    families['row'] = [
        positions[i][1]
        for i in range(len(families))
    ]

    # Wrap longer flavor names into two lines

    families['label'] = (
        families.family
        .str.replace(' & ', ' &\n', regex=False)
        .str.replace(
            'Other descriptors',
            'Other\ndescriptors',
            regex=False
        )
    )

    detail = (
        notes.groupby(['family', 'note'])
        .id.nunique()
        .rename('tea_count')
        .reset_index()
    )

    detail['percent'] = (
        100 * detail.tea_count / n
    ).round(1)

    return families, detail


# 4. Convert DataFrame to Vega-Lite records

def records(frame):

    return json.loads(
        frame.to_json(orient='records')
    )


# 5. Interactive bubble chart

def family_spec(families, active=None):

    """
    Create an interactive bubble chart using Vega-Lite.
    Circle area represents the number of distinct teas.
    """

    # Chart coordinates

    base = {
        'x': {
            'field': 'col',
            'type': 'quantitative',
            'scale': {
                'domain': [-0.55, 3.55],
                'nice': False,
                'zero': False
            },
            'axis': None
        },

        'y': {
            'field': 'row',
            'type': 'quantitative',
            'scale': {
                'domain': [2.95, -0.35],
                'nice': False,
                'zero': False
            },
            'axis': None
        }
    }

    # Hover information

    tips = [
        {
            'field': 'family',
            'title': 'Flavor family'
        },
        {
            'field': 'tea_count',
            'type': 'quantitative',
            'title': 'Distinct teas'
        },
        {
            'field': 'percent',
            'type': 'quantitative',
            'title': 'Catalog share (%)',
            'format': '.1f'
        }
    ]

    # Bubble layer

    circle = {
        'name': 'family_marks',

        'params': [
            {
                'name': 'family_pick',
                'select': {
                    'type': 'point',
                    'fields': ['family'],
                    'on': 'click',
                    'toggle': False,
                    'clear': 'dblclick'
                }
            }
        ],

        'mark': {
            'type': 'circle',
            'cursor': 'pointer',
            'opacity': 1,
            'strokeWidth': 2
        },

        'encoding': {
            **base,

            'size': {
                'field': 'tea_count',
                'type': 'quantitative',
                'scale': {
                    'domain': [
                        0,
                        int(families.tea_count.max())
                    ],
                    'range': [0, 3500]
                },
                'legend': None
            },

            'color': {
                'field': 'family',
                'type': 'nominal',
                'scale': {
                    'domain': list(COLORS),
                    'range': list(COLORS.values())
                },
                'legend': None
            },

            'stroke': {
                'condition': {
                    'param': 'family_pick',
                    'empty': False,
                    'value': INK
                },
                'value': PAPER
            },

            'tooltip': tips
        }
    }

    # Tea count layer

    count = {
        'mark': {
            'type': 'text',
            'dy': 81,
            'baseline': 'top',
            'fontSize': 12,
            'fontWeight': 'normal',
            'color': MUTED
        },

        'encoding': {
            **base,

            'text': {
                'field': 'tea_count',
                'type': 'quantitative'
            },

            'tooltip': tips
        }
    }

    # Keep the label-to-count gap consistent across one- and two-line labels.
    count_top = {
        **count,
        'transform': [{'filter': 'datum.row === 0'}],
        'mark': {**count['mark'], 'dy': 65}
    }

    count['transform'] = [{'filter': 'datum.row !== 0'}]


    # Flavor name layer

    labels = {
        'mark': {
            'type': 'text',
            'dy': 43,
            'baseline': 'top',
            'fontSize': 13,
            'lineBreak': '\n',
            'lineHeight': 16,
            'fontWeight': 500,
            'color': INK
        },

        'encoding': {
            **base,

            'text': {
                'field': 'label',
                'type': 'nominal'
            },

            'tooltip': tips
        }
    }

    # Combine the three layers

    return {
        '$schema': (
            'https://vega.github.io/schema/vega-lite/v5.json'
        ),

        'data': {
            'values': records(families)
        },

        'width': 560,
        'height': 480,

        # Transparent background matches the website

        'background': 'transparent',

        'layer': [
            circle,
            count,
            count_top,
            labels
        ],

        'config': {
            'view': {
                'stroke': None
            },
            'font': 'Arial'
        }
    }


# 6. Interactive drill-down chart

def detail_spec(detail, family, query=''):

    d = detail.loc[
        detail.family.eq(family)
        & detail.note.str.contains(
            query.strip(),
            case=False,
            regex=False
        )
    ].sort_values(
        ['tea_count', 'note'],
        ascending=[False, True]
    )

    return {
        '$schema': (
            'https://vega.github.io/schema/vega-lite/v5.json'
        ),

        'data': {
            'values': records(d)
        },

        'width': 390,

        'height': {
            'step': 29
        },

        # Transparent background matches the website

        'background': 'transparent',

        'params': [
            {
                'name': 'note_pick',

                'select': {
                    'type': 'point',
                    'fields': ['note'],
                    'on': 'click',
                    'toggle': 'event.shiftKey',
                    'clear': 'dblclick'
                }
            }
        ],

        'mark': {
            'type': 'bar',
            'cornerRadiusEnd': 1,
            'cursor': 'pointer'
        },

        'encoding': {

            'y': {
                'field': 'note',
                'type': 'nominal',
                'sort': d.note.tolist(),
                'title': None,

                'axis': {
                    'labelLimit': 180,
                    'labelFontSize': 12,
                    'ticks': False,
                    'domain': False,
                    'labelColor': INK
                }
            },

            'x': {
                'field': 'tea_count',
                'type': 'quantitative',
                'title': 'Distinct tea records',

                'scale': {
                    'zero': True
                },

                'axis': {
                    'tickMinStep': 1,
                    'gridColor': LINE,
                    'labelFontSize': 11,
                    'titleFontWeight': 'normal',
                    'labelColor': INK,
                    'titleColor': INK
                }
            },

            'color': {
                'condition': {
                    'param': 'note_pick',
                    'value': COLORS[family]
                },

                'value': SECONDARY
            },

            'tooltip': [
                {
                    'field': 'note',
                    'title': 'Note'
                },
                {
                    'field': 'tea_count',
                    'type': 'quantitative',
                    'title': 'Distinct teas'
                },
                {
                    'field': 'percent',
                    'type': 'quantitative',
                    'title': 'Catalog share (%)',
                    'format': '.1f'
                }
            ]
        },

        'config': {
            'view': {
                'stroke': None
            },

            'font': 'Arial',

            'axis': {
                'labelColor': INK,
                'titleColor': INK
            }
        }
    }


# 7. Get selected values from the chart

def selected_values(event, param, field):

    return [
        r[field]
        for r in event.selection.get(param, [])
        if isinstance(r, dict) and field in r
    ]