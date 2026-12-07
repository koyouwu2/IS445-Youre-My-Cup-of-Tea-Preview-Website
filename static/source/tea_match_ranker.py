"""AI-assisted reconstruction for review, NOT Manpreet's original source file.
Uses the scoring method described in her supplied disclosure: 60/25/15;
active weights rescaled, selected normalized notes matched as a fraction.
"""
import json
import pandas as pd

def rank_teas(df, selected_flavor_notes, preferred_body="Any", preferred_caffeine="Any", normalized=None):
    wanted = {str(n).strip().casefold() for n in selected_flavor_notes if str(n).strip()}
    body = str(preferred_body).strip().casefold()
    caffeine = str(preferred_caffeine).strip().casefold()
    active = (0.60 if wanted else 0) + (0.25 if body != "any" else 0) + (0.15 if caffeine != "any" else 0)
    result = df.copy()
    if not active:
        return result.iloc[0:0].assign(match_score=pd.Series(dtype=float))
    score = pd.Series(0.0, index=result.index)
    if wanted:
        if normalized is None:
            raise ValueError("Normalized flavor data required")
        notes_by_id = normalized.groupby("id")["note"].agg(lambda s: {str(n).strip().casefold() for n in s})
        score += 0.60 * result["id"].map(lambda i: len(notes_by_id.get(i, set()) & wanted) / len(wanted))
    if body != "any":
        score += 0.25 * result["body"].astype(str).str.strip().str.casefold().eq(body)
    if caffeine != "any":
        score += 0.15 * result["caffeine_level"].astype(str).str.strip().str.casefold().eq(caffeine)
    result["match_score"] = (100 * score / active).round(1)
    return result.sort_values(["match_score", "name_en", "id"], ascending=[False, True, True]).reset_index(drop=True)

def ranking_spec(ranked, limit=15):
    rows = json.loads(ranked.head(limit).to_json(orient="records"))
    return {"$schema":"https://vega.github.io/schema/vega-lite/v5.json", "title":"Top tea matches (up to 15)", "description":"Click bars to select teas for comparison. Shift-click to add more.", "data":{"values":rows}, "width":"container", "height":{"step":30}, "background":"transparent", "params":[{"name":"tea_pick","select":{"type":"point","fields":["id"],"toggle":"event.shiftKey","clear":"dblclick"}}], "mark":{"type":"bar","cursor":"pointer","cornerRadiusEnd":2}, "encoding":{"y":{"field":"name_en","type":"nominal","sort":[r["name_en"] for r in rows],"title":None,"axis":{"labelLimit":240}}, "x":{"field":"match_score","type":"quantitative","title":"Preference match (%)","scale":{"domain":[0,100]}}, "color":{"condition":{"param":"tea_pick","empty":False,"value":"#514A37"},"value":"#789077"}, "tooltip":[{"field":"name_en","title":"Tea"},{"field":"match_score","type":"quantitative","title":"Match (%)","format":".1f"},{"field":"body","title":"Body"},{"field":"caffeine_level","title":"Estimated caffeine"},{"field":"flavor_primary","title":"Catalog flavors"}]}, "config":{"view":{"stroke":None},"axis":{"labelColor":"#302B23","titleColor":"#302B23","gridColor":"#C9C1AE"},"title":{"color":"#302B23"},"font":"Arial"}}
