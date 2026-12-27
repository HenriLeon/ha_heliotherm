"""Build a standalone preview and the Lovelace card with schedule controls."""
import csv
import json
from pathlib import Path
import runpy
from menu_index import load_routes

ROOT = Path(__file__).resolve().parents[1]
term = runpy.run_path(str(ROOT / "custom_components/ha_heliotherm/native_terms.py"))["term"]


def catalogue(rows=None):
    if rows is None:
        with (ROOT / "docs/PARAMETERS.csv").open(encoding="utf-8-sig") as f:
            return catalogue(csv.DictReader(f))
    result = []
    index = load_routes()
    for row in rows:
        kind, number = row["address"].split()
        sp = int(number) if kind == "SP" else None
        path, page = index.pop(kind + number)
        specialist = bool(page and (49 <= page <= 58 or page == 60
                          or any(part in path[0] for part in
                                 ("Parameter", "Ausheizen", "FW System", "Param. Solar"))
                          or sp in (78, 207, 230)))
        fallback = row["controller_name"]
        result.append(dict(
            code=kind + number,
            names=[term(kind, int(number), row["description_en"], row["description_de"], lang)
                   for lang in ("de", "en")],
            path=path, page=page, raw=fallback, specialist=specialist,
            restricted=not specialist and row["future_access_proposed"] in ("restricted", "technician")
            and sp not in (13, 49, 50, 51, 69, 71, 72, 76, 80, 81, 82, 83, 85,
                           200, 202, 203, 249, 250),
            exposed=row["entity_availability"] != "not_exposed",
            review=row["translation_source"] == "controller_label"))
    if index or len(result) != 575 or len({r["code"] for r in result}) != len(result):
        raise ValueError("Check catalogue coverage")
    return result


if __name__ == "__main__":
    entries = catalogue()
    js = Path(__file__).with_name("menu-card.js").read_text(encoding="utf-8")
    data = json.dumps(entries, ensure_ascii=False).replace("<", "\\u003c")
    weekly = Path(__file__).with_name("weekly-view.js").read_text(encoding="utf-8")
    script = weekly + "\n" + js.replace("/*CATALOGUE*/[]", data)
    assert script != js
    dest = ROOT / "dist/menu"
    dest.mkdir(exist_ok=True, parents=True)
    (dest / "menu-card.js").write_text(script, encoding="utf-8")
    html = ('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">'
            '<title>HaHeliotherm · 575</title><body style="margin:0;background:#eff4f7">'
            '<heliotherm-menu></heliotherm-menu><script type=module>' + script + '</script>')
    (dest / "index.html").write_text(html, encoding="utf-8")
    with (dest / "menu.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(["Code", "Menü", "Menu", "Deutsch", "English", "Regler",
                         "7709620-05", "Menu level", "HA entity", "Review translation"])
        for e in entries:
            writer.writerow([e["code"], *e["path"], *e["names"], e["raw"],
                             e["page"] or "Provisional", "Fachmann" if e["specialist"] else
                             ("Standard" if e["page"] else "Unknown"), e["exposed"], e["review"]])
    print(len(entries), sum(e["exposed"] for e in entries), sum(bool(e["page"]) for e in entries))
