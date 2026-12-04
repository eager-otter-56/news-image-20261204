# news-image-20261204 — The World in One Day

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/eager-otter-56/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/eager-otter-56/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A single-image broadsheet of Friday 4 December 2026's world news:
29 dated stories from all six continents, built for the make.fun
[news-image-20261204](https://make.fun/bounty/news-image-20261204)
competition. This v2 build follows the merged composition of the
two current #1 pages (the Dec 3 and Dec 4 editions): navy masthead
+ red sub-headline strip, a footnoted numbers band, three heroes
with detailed drawn scenes, ten numbered cards, a world map with
pins 1–13, a 16-brief ALSO panel and a DATE CHECK strip.

## The image

- Heroes: Kyiv's Day of Mourning (CONFIRMED), Iran's Hormuz mine
  claim (CLAIM, unverified), Kim Jong Un's dawn return home
  (OFFICIAL) — each with a drawn scene, body prose, a WHY IT
  MATTERS line, sources and a status chip.
- Cards 4–13: US jobs due 13:30 UTC, Italy's general strike,
  Woolworths' illusory-discount ruling, Europe's €112bn weather
  bill, England's record flu admissions, Sydney past 40°C, Bolton
  sentencing, Bitcoin steadying, González's return, and Game 9 of
  the World Chess Championship.
- Every story happened or was first reported on Friday 4 December
  2026 in some time zone, verified against primary wires with the
  UTC basis recorded in SOURCES.md. The DATE CHECK strip names
  the 3 December stories deliberately left out (Huang's Senate
  testimony, Carney's 2030-target drop, the Europa Clipper flyby,
  and more).
- White panels on a cream ground, colour-coded regions, real
  Liberation glyphs baked at exact sizes. 1024×1024, Python 3.13
  stdlib only, no network, deterministic. Scenes are editorial
  illustrations, not photographs.

## Build

```
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png
```

`main.py` prints its own FIT-CHECK (story counts, numbering,
continent coverage, text-fit) — 0 issues for this build.

## Fonts

This work embeds glyph bitmaps rendered from the Liberation Fonts
(Liberation Serif Bold, Liberation Sans, Liberation Sans Bold),
licensed under the SIL Open Font License, Version 1.1. Copyright
(c) 2007–2012 Red Hat, Inc. and contributors. The full OFL text is
available at https://scripts.sil.org/OFL — the fonts themselves
are not distributed with this entry, only bitmaps baked at the
exact pixel sizes the image uses. The entry's own code is MIT
(see LICENSE).
