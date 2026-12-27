"""Writes the 30 .setting files (run: python3 build.py)."""

import os

import effects_a as a
import effects_b as b
import effects_c as c
import fxlib
from fxlib import E

a.E = E  # effects_a uses expressions directly

EFFECTS = [
    ("Frontline", a.frontline), ("Archive Slide", a.archive_slide), ("Ensemble", a.ensemble),
    ("Diner Marquee", a.diner_marquee), ("Red Rain", a.red_rain), ("Dust Away", a.dust_away),
    ("Cutout Gazette", a.cutout_gazette), ("Front Page", a.front_page), ("Violet Pulse", a.violet_pulse),
    ("Pencil Gallery", a.pencil_gallery), ("Big Word", b.big_word), ("Chalk Script", b.chalk_script),
    ("Painted Flag", b.painted_flag), ("Poster Hero", b.poster_hero), ("Night Terror", b.night_terror),
    ("Static Dossier", b.static_dossier), ("Amber Dusk", b.amber_dusk), ("Signal Break", b.signal_break),
    ("Cracked Pane", b.cracked_pane), ("Scarlet Reel", b.scarlet_reel), ("Afterimage", c.afterimage),
    ("Skyline Within", c.skyline_within), ("Red Corner", c.red_corner), ("Tall Order", c.tall_order),
    ("Crimson House", c.crimson_house), ("Field Notes", c.field_notes), ("Cross Strike", c.cross_strike),
    ("Walk-On Title", c.walk_on), ("Side Banner", c.side_banner), ("Cast Shadows", c.cast_shadows),
]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Fusion Settings")


def title(i):
    return "KHA MFX %02d - %s" % (i, EFFECTS[i - 1][0])


def node_name(i):
    return "".join(ch if ch.isalnum() else "_" for ch in title(i))


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, (label, recipe) in enumerate(EFFECTS, 1):
        text = fxlib.build(node_name(i), recipe)
        with open(os.path.join(OUT, title(i) + ".setting"), "w", encoding="utf-8") as fh:
            fh.write(text)
    print("wrote", len(EFFECTS), "effects to", OUT)


if __name__ == "__main__":
    main()
