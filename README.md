# davinci-resolve-effects-recreation

**KHA Movie FX**: 30 movie-title effects for DaVinci Resolve Studio, built as Fusion effects.

They are my own recreations of the looks in MotionVFX's "mRotoAI Movie" previews.
They are close, not identical, and use none of MotionVFX's files or artwork.
This project is not affiliated with MotionVFX.

## Requirements

- DaVinci Resolve Studio
- macOS (the effects use fonts that come with it; tested on an M4 Pro)
- Python 3, to build the effects

## Build and install

The repository holds the source only. Build the pack from the repository folder:

```bash
python3 -m venv build/.venv
build/.venv/bin/pip install pillow
python3 build/build.py
build/.venv/bin/python build/package.py
```

This makes `KHA Movie FX.drfx`. Double-click it, or copy it to
`~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates/`,
then restart Resolve.

## Use

1. Edit page > Effects Library > Fusion Effects > KHA Movie FX.
2. Drag an effect onto a video clip.
3. Change the words and colours in the Inspector.
4. For smooth playback set Playback > Render Cache > Smart.

A 5 second clip matches the previews. Longer clips keep the same intro and outro speed.
Shorter clips play them faster.

## Controls

| Section | What is in it |
|---|---|
| 01 Text | Every line of text |
| 02 Style | Text size and position, fonts, colours, film grain, per-effect options |
| 03 Animation | Animation Speed, Animate Out, Effect Mix |
| 04 Subject Cut-out | How the person is separated from the background |

## Getting a clean cut-out

Turn on **View Mask** to see what counts as the person (white).

| Problem | Fix |
|---|---|
| Background shows as part of the person | Raise **Mask Threshold** (flat dark walls need about 0.75) |
| Parts of the person are missing | Lower **Mask Threshold** |
| Something beside the person is picked up (a fence, a post) | **Trim Mask From Left / Right** |
| Hard or jagged edge | **Mask Softness**, **Mask Feather**, **Shrink / Grow** |

The default, AI Depth, separates by distance. It works best when the person is clearly
nearer than the background.

## The 30 effects

| No. | Name here | MotionVFX preview it follows | Note |
|---|---|---|---|
| 01 | Frontline | Zero Hour | |
| 02 | Archive Slide | Vintage Slide | |
| 03 | Ensemble | Urban Rush | Side panels repeat your clip; "Side Panels Show" can use lower tracks |
| 04 | Diner Marquee | Retro Charm | |
| 05 | Red Rain | Rainstorm | |
| 06 | Dust Away | Particle Disintegration | |
| 07 | Cutout Gazette | Newspaper Silhouette Tear | |
| 08 | Front Page | Newspaper | Tear shapes differ |
| 09 | Violet Pulse | Neon Glow | |
| 10 | Pencil Gallery | Mono Story | |
| 11 | Big Word | Letters Parade | |
| 12 | Chalk Script | Legend Intro | |
| 13 | Painted Flag | Historical Grit | Paint texture is blotchier |
| 14 | Poster Hero | Hero Pop | The test picture needed Trim Mask From Left 0.26 |
| 15 | Night Terror | Grim Echo | |
| 16 | Static Dossier | Grain Resolve | |
| 17 | Amber Dusk | Golden Hour | |
| 18 | Signal Break | Glitch Surge | Sky colour and lettering differ |
| 19 | Cracked Pane | Glass Refraction | |
| 20 | Scarlet Reel | Epic Entry | |
| 21 | Afterimage | Echo Clones | |
| 22 | Skyline Within | Dual-View | City is drawn, not photographed; "Inside The Figure" can use lower tracks |
| 23 | Red Corner | Crimson Thrill | Dark shots need Figure Brightness about 0.95 (default 0.4) |
| 24 | Tall Order | Cinema Poster | |
| 25 | Crimson House | Blood Moon | No second person's face in the sky |
| 26 | Field Notes | Biographical Take | |
| 27 | Cross Strike | Action Bump | Wedges use your clip, not other footage |
| 28 | Walk-On Title | Silhouette Revealer | |
| 29 | Side Banner | Poster Prologue | |
| 30 | Cast Shadows | Multi Vision | Side faces repeat your clip; the test picture needed Mask Threshold 0.76 |

## Testing

Tested in DaVinci Resolve Studio on a Mac M4 Pro, 1920x1080, 24 fps.
**The test pictures were still frames from the previews, not moving video.**

| Check | Result |
|---|---|
| All 30 load and render | Pass |
| Compared with the originals at intro, middle and outro frames | Done, differences above |
| Editing text, colour and size (effect 01) | Pass |
| "Tracks below" options leave see-through areas (03, 22, 30) | Pass, not tried with footage underneath |
| Applying from the Effects Library | Not tested (tests loaded the effect files directly) |
| Moving video, playback speed, export | Not tested |
| Vertical or 4K timelines, other frame rates | Not tested |
| Magic Mask, Clip Alpha, most other sliders | Not tested |

During scripted testing Resolve froze once and closed by itself twice. The cause is unknown.

In an earlier test on the same Mac, H.264 export added random coloured bars.
Export to ProRes or H.265 and check the file.

## Files

| Path | What it is |
|---|---|
| `build/fxlib.py` | Engine that writes the Fusion effect files |
| `build/effects_a.py`, `effects_b.py`, `effects_c.py` | The 30 effects |
| `build/build.py` | Writes them to `Fusion Settings/` |
| `build/package.py` | Makes the thumbnails and the `.drfx` |
| `build/metrics.json` | Measured text widths, used for sizing |
| `build/calibrate.py`, `test_in_resolve.py`, `compare.py` | Measuring and test scripts. They need helper files that were temporary and are not included, so they do not run as they are |
