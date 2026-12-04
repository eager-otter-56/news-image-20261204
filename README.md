# news-image-20261204 — The World in One Day — Friday 4 December 2026

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/eager-otter-56/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/eager-otter-56/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A single-image broadsheet of Friday 4 December 2026's world news:
25 dated stories from 8 world regions, built for the make.fun
news-image-20261204 competition. This v1 is the provisional
morning build — what the wires had verifiably reported by ~09:30
JST (00:30 UTC) on the day. A full-day final follows.

## The design in one paragraph

Every fact rides the carrier that survives a 1024→300px downscale.
Facts that must be read are big numbers and bold headlines (numbers
band at 64px cap height, hero headlines in serif bold at 44px).
Breadth is carried by the printed story count and continuous
numbering (heroes 1–3, cards 4–15, ALSO 16–25), not by per-story
detail. Evidence is carried by solid colour status chips
(CONFIRMED / OFFICIAL / REPORTED / CLAIM) whose presence reads as
shape even where the letters soften. Relationships are colour and
bars: region colour-coding everywhere. Nothing on the page is set
below 10px cap height; cards carry no body copy at all.

## Layout

Navy masthead with the day named in serif bold + red strap of the
three leads → five-stat numbers band → region counts + UTC timeline
→ three hero panels (Nvidia hearing, Kyiv strikes, Carney drops 2030)
with scene motifs and a data zone → twelve story cards → ALSO
ticker, 10 more stories in two tidy columns → a schematic world
map ("WHERE IT HAPPENED") beside the DATE CHECK box (what was
considered and left out, with reason tags) and the chip
definitions.

## Run it

Python 3.13 standard library only — no PIL, no network:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024×1024, ≤ 1 MiB, mode 0644).
Two runs from a neutral cwd are byte-identical. The program prints
its FIT-CHECK result (0 issues = no missing glyphs, no text
overflow) and exits non-zero if any issue is found.

## Fonts

Real Liberation Sans / Liberation Serif glyphs (SIL OFL 1.1),
baked at the exact cap heights used by the build-time baker
(`bake_atlas.py`, PIL) and blitted 1:1 — no runtime scaling, no
hand-drawn font. See BUILD-REPORT.md for the type table.
