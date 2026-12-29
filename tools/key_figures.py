"""Use source identities to select the overview illustrations, never ordinals."""
import json
from html import escape
from pathlib import Path
import re


def select(entries):
    sections = json.loads(Path(__file__).with_name("key_figures.json").read_text())
    seen = set()
    for section in sections:
        context = []
        for picture in section["pictures"]:
            key = picture["id"]
            if key in seen or not re.fullmatch("[a-z][a-z0-9-]*", key):
                raise ValueError(f"Invalid or repeated figure id {key}")
            seen.add(key)
            field = next(k for k in ("src", "anchor", "alt") if k in picture)
            matches = [e for e in entries if e["report"] == section["report"]
                       and e["views"][0][field] == picture[field]]
            if len(matches) != 1 or matches[0].get("key", key) != key:
                raise ValueError(f"{key} needs one unique source, found {len(matches)}")
            entry = matches[0]
            entry["key"] = key
            picture["stem"] = entry["views"][0]["stem"]
            context.extend([entry["before"], entry["after"]])
        if not any(section["quote"] in re.sub("<[^>]+>", "", part) for part in context):
            raise ValueError(f'Recheck the excerpt from Report {section["report"]}')
    return sections


def highlights(sections):
    # The first section introduces the vocabulary. The other five are the tour.
    cards = []
    for section in sections[1:]:
        pic = section["pictures"][0]
        cards.append(f"""<a href="#{pic['id']}"><img src="{pic['stem']}.png"
alt="{escape(pic['alt'])}"><strong>{escape(section['title'])}</strong></a>
<p>{escape(section['idea'])} <a href="../{section['report']}/">Report {section['report']}</a></p>""")
    return '<section class="keys"><h2>Key figures</h2><div>' + ''.join(
        f'<div>{card}</div>' for card in cards) + '</div></section>'
