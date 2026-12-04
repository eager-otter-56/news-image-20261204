# Build report — v1 (news-image-20261204, provisional)

**Status: LOCAL ONLY. Not published, not bundled, not submitted.**
Provisional morning build of "The World in One Day — Friday
4 December 2026", built to the NI29 v6 design (GLM judge-debrief
prescriptions) in a fresh post-opening session. A previous sibling
builder failed mid-write (output token cap, partial `main.py`
truncated at the atlas payload); this build was written fully
fresh in `work-v1b/` without reading that partial file, in
multiple smaller steps with the atlas baked by a script.

## Output (after fix-up — see below)

- `entry.png`: 1024×1024 PNG, 52,602 bytes (≤ 1 MiB), mode 0644.
- sha256 `1289178f94623b930b8a8884e75c6eebc4e5cf6169294a5373f8f6349847838c`
- Deterministic: two server-form runs (`python3 -P -s` from a
  neutral cwd, fresh output dirs) are byte-identical.
- Runtime: Python 3.13 stdlib only (base64, math, os, struct, sys,
  zlib). No PIL, no network. Internal fit-check prints **0
  issues**: no missing glyphs, no text overflow anywhere.

## House metrics (final PNG)

- colourful@300 (ffmpeg bicubic 300px downscale; share of pixels
  with max−min > 40 and max > 60): **25.26%** — gate 12–28%. ✓
- dark@full (share with r, g, b all < 70): **15.33%** — gate
  ≥ 10%. ✓ (Reached by the navy masthead/band plus the charcoal
  DATE CHECK box.)

## Fix-up — coordinator QA catch (4 Dec ~10:30 JST, after v1b)

The coordinator independently verified the heroes against the
wires and found TWO hero-level factual defects in the first
render; this build fixes them with targeted edits (no rebuild):

1. **Hero 3 was a wrong-day story.** "Kim arrives in Beijing /
   STATE VISIT" is a 1 Dec event (arrived 1 Dec 14:00 Beijing
   time; visit 1–3 Dec; went home 3 Dec — the 20261203 edition
   already used that). Replaced by **Carney drops 2030** (BBC,
   published 2026-12-03T22:01:10Z = 4 Dec 07:01 JST): Canada
   will miss the 2030 target (~25% vs the 40–45% pledge),
   Bill C-39 passed the House 169–153 the same day. Hero 3 is
   now "TARGET / GONE", body "Canada to miss 2030 target.",
   stat "25% CUT BY 2030". The Kim arrival and the Huawei/Musk
   items stay in SOURCES.md as considered-and-excluded.
2. **Hero 2 conflated two days.** "25 DEAD IN KYIV" attached
   Wednesday 2 Dec's NATIONWIDE toll (25 killed / 90+ injured)
   to Thursday's mall strike. Corrected to the mall strike's
   own figures: **4 killed, 26 injured** (Kyiv police 11:50
   Dec 3; BBC 08:42Z Dec 3 "at least four killed"), hero
   "4 DEAD / IN KYIV", body "4 killed, 26 hurt in mall.",
   stat "4 KILLED"; the numbers-band stat is now "4 / KILLED
   IN KYIV". The 2 Dec toll moved to DATE CHECK as OTHER DAY.
3. **Swap chain (counts unchanged, still 25/8):** Carney was
   card 11 → card 11 is now the Murdoch story (from ALSO 24,
   BBC 23:15 GMT); ALSO 24 is now a new verified story,
   StarHub selling its Ensign stake for $255m (Reuters,
   Fri 4 Dec). Region totals are identical to the first
   render (N Amer 7, Europe 5, E Asia 2, S Asia 1, Mid East 3,
   Africa 2, Lat Am 3, Oceania 2).
4. **Ticker overflow:** ALSO 17, 22 and 23 headlines ran into
   their right-aligned sources; all three shortened (17 drops
   "in Georgia", 22 is now "EU boards suspect shadow ship",
   23 drops "Cape Town") — verified clean at full size.
5. **Map pins:** pin 3 moved Ottawa → (-62, 50) so it clears
   pin 1 (Washington); pin 10 moved (-80, 28) → (-92, 20)
   (Gulf of Mexico) so it clears pin 1; pin 11 moved to
   Sydney (151, -34) for the Murdoch story. Same schematic
   offset practice as the 3 Dec v1.
6. **Known limitation (pre-existing, unchanged):** on the
   schematic map the Europe pins sit close (2/9/12/13) and pin
   1 (Washington) sits under pin 4 (New York) — the map panel
   spans 180° of latitude in 70px, so same-region pins
   collide. At 300px the map reads as pins present, which is
   its job; not chased further.

## Counts audit (verified programmatically against the shipped data)

- Numbering is continuous **1–25**: heroes 1–3, cards 4–15,
  ALSO ticker 16–25. The masthead claim "25 stories" and the
  ALSO title "10 MORE STORIES" are exactly true.
- Region counts sum to 25 and match the printed strip: N Amer 7,
  Europe 5, Mid East 3, Lat Am 3, E Asia 2, Africa 2, Oceania 2,
  S Asia 1 — printed claim "8 regions" is true.
- **All 25 stories carry a status chip** in the same visual form
  (solid colour rect, white Sans Bold 11 text): CONFIRMED green,
  OFFICIAL blue, REPORTED amber, CLAIM red.
- UTC times appear only where the research record verifies one —
  exactly 6 on the page: 18:53, 19:10, 22:01, 22:21, 23:02,
  23:15 (all GMT = UTC in December). No time was invented;
  ticker rows without a verified time print a dash.
- Numbers band: 25 stories / 8 regions / 4 killed in Kyiv /
  14% bitcoin fall / 100 feared dead at sea. (Was "25 killed in
  Ukraine" in the first render — corrected by the fix-up; see
  above.)

## How the five GLM prescriptions were implemented

1. **Numbers band + big illustrated heroes kept.** Five 64px-cap
   numerals in a navy band (six did not fit: "100+" at 64px cap
   is 210px wide, wider than a 166px sixth of the band); three
   hero panels with 44px-cap serif headlines, scene bands with
   motifs (chip/circuit, Kyiv skyline, leaf) and a data
   zone each. Heroes occupy 3 × 328 × 232 px ≈ 21.5% of the canvas.
2. **Uniform verification net.** Every story — heroes, all 12
   cards, and every one of the 10 ALSO lines — carries the same
   chip in the same form, plus its source; verified UTC times sit
   next to the chip (hero/card rows) or in the ticker's time slot.
3. **Stated counts exactly true.** Masthead prints 25 stories /
   8 regions; the region strip's counts sum to the same 25; the
   continuous numbering reaches exactly 25 (audited above).
4. **DATE CHECK v2.** All 4 exclusions from the research record
   are listed, each with a reason tag (3 × OTHER DAY with the
   actual day in SOURCES.md, 1 × DUPLICATE), and the chip
   definitions are printed inside the box.
5. **ALSO as a strict 1-line ticker.** Two tidy columns of 5;
   every line is number · time-or-dash · chip · headline ·
   source. It reads as a checklist that was actually completed.

## Type sizes (cap heights, all baked at exact size, blitted 1:1)

| Layer | Font | Cap |
|---|---|---|
| Numbers-band numerals | Liberation Sans Bold | 64 |
| Masthead date | Liberation Serif Bold | 44 |
| Hero headlines | Liberation Serif Bold | 44 |
| Hero data values | Liberation Sans Bold | 13 |
| Card headlines | Liberation Sans Bold | 19 |
| Section titles | Liberation Sans Bold | 15 |
| Strap / badges | Liberation Sans Bold | 13 |
| Chips & small labels | Liberation Sans Bold | 11 |
| Hero body lines | Liberation Sans | 13 |
| Card sources | Liberation Sans | 12 |
| Ticker, times, small print | Liberation Sans | 11 |

Nothing below the 10px cap-height floor. Sans everywhere except
serif bold for the masthead date and hero headlines. Embedded
glyph data is packed into 14 long lines (2,000-char chunks) in
`main.py`; the payload was produced by the build-time baker
(`bake_atlas.py`, PIL rendering of the real Liberation TTFs) and
spliced in by script — the builder never pasted atlas data by hand.

## Deviations from v6 (measured, not assumed)

- **Hero headlines are 2 lines of ≤6 chars each.** Measured
  Liberation Serif Bold at 44px cap is ~48px per character
  ("SMUGGLED" = 390px); a 304px hero column simply cannot hold
  longer words. Headlines were cut to their load-bearing words
  (CHIPS / CHINA; 25 DEAD / IN KYIV; STATE / VISIT) with the
  kicker and body line carrying the rest.
- **Hero data is one 13px value+label pair**, not 26px bars:
  two pairs at any size ≥11px measure 314–376px wide against a
  304px column (measured, all three heroes). Same deviation as
  the 3 Dec v1, which scored dev 0.952245. The second figure
  moves into the hero body line where it fits (90+ hurt; 44 years).
- **Card headlines are 2 lines** (19px cap measures ~16px/char;
  one line holds ~19 chars). Card scene bands are 12px strips
  with the motif clipped to the band and the number/badge on dark
  pills so motif lines never cross the text.
- **Region strip and timeline were shortened after measuring:**
  region entries at 11px, timeline labels cut to one word
  (ROBOTS / SYRIA / CARNEY / KYIV / HUANG / MURDOCH) so both
  strips end inside the panel.

## Content decisions worth noting

- Provisional set: 25 stories is the honest morning total — the
  UTC day was 30 minutes old at build time. N Amer 7/25 repeats
  the 3 Dec v1's early-set skew (US-evening news dominates what
  is verifiable at 00:30 UTC); the full-day final builder should
  rebalance. No story was padded or inflated to reach 25.
- Dating: see SOURCES.md. Late 3 Dec GMT/ET wires count as
  4 Dec in the zones east of Greenwich (CET/MSK/IST/JST) or in
  UTC after 19:00 EST, per the competition's "any time zone"
  rule; each entry records the wire's own published time.
  The fix-up applied the same rule strictly: the Kim arrival
  (1 Dec, no reading makes it 4 Dec) was removed outright,
  while the Kyiv mall strike stays because its BBC roundup was
  published 22:21 GMT 3 Dec (= 4 Dec JST) — only its toll was
  wrong, and that was corrected to the strike's own figures.
- DATE CHECK lost the DWP item (28 Nov) in the final spacing
  pass: 5 exclusions at 11px pitch overlapped vertically, so the
  box holds 4 at 13px pitch. The DWP story stays in SOURCES.md
  as considered-and-excluded.

## 300px QA (top gate)

Viewed at 300px wide (re-checked after the fix-up): the date,
numbers band (25 / 8 / 4 / 14% / 100) and all 3 hero headlines
("CHIPS CHINA", "4 DEAD IN KYIV", "TARGET GONE") read; card
headlines read; chips read as clean coloured marks; map pins and
the DATE CHECK box are present. No smeared wall. Full-size visual
QA (after the 300px pass) caught and fixed four real defects:
motif shapes bleeding out of the 12px card bands onto headlines
(fixed with clip rects), hero data rows overflowing their panels
(fixed to one pair), region strip and timeline running past the
panel edge (shortened), and DATE CHECK rows overlapping
vertically (re-spaced to 4 items at 13px pitch). The fix-up's own
full-size pass caught and fixed the ALSO 17/22/23 source
overlaps and the map pin 1/10 collision (see Fix-up section).

## Files

`main.py` (the whole entry, stdlib only), `entry.png`,
`SOURCES.md` (all 25 stories + 4 exclusions with provenance),
`README.md`, `LICENSE` (MIT, with `SPDX-License-Identifier: MIT`
and the Liberation OFL attribution). Build-time helpers, not
shipped: `bake_atlas.py` (font baker).
