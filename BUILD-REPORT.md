# BUILD-REPORT — news-image-20261204 v2

Builder session: cd6d12d7-3d41-4bf5-a69e-69f67662eee7 (started after
the edition opened 2026-12-04 09:00 JST). Built LOCAL ONLY in
work-v2/ — no publish, bundle or submit; the parent drives those.

## What was built

A fresh main.py (no existing main.py was read) rendering the merged
composition of the two current #1 pages (dec03-1st-ade-alam,
dec04-1st-voryxis): navy masthead with the date in Liberation Serif
Bold 56px ("Friday 4 December 2026" — 4 Dec 2026 is a Friday,
verified), red sub-headline strip, FRIDAY IN NUMBERS band (6 stats
with superscript footnotes to story numbers), 3 heroes with
detailed drawn scenes + kicker + serif headline + body + WHY IT
MATTERS + sources + status chip, 10 cards (4–13) with smaller drawn
scenes, a recognisable world map with pins 1–13, an ALSO panel of
16 sourced briefs (stories 14–29), a DATE CHECK strip, and the
footer line + chip key.

## Content

- 29 stories (13 mains + 16 ALSO), numbering continuous 1–29,
  audited programmatically in main.py (audit()).
- Continents across the 29: Europe, Asia, North America, South
  America, Africa, Oceania — all six.
- Heroes: (1) Kyiv Day of Mourning — Kyiv Independent/UNN, mourning
  day Fri 4 Dec; (2) Hormuz mine claim (CLAIM) — Al Jazeera 4 Dec
  liveblog + Reuters; (3) Kim returns home (OFFICIAL) — KCNA/
  Reuters/Yonhap, dawn Fri 4 Dec KST.
- Strict dating enforced: the brief's Darfur candidate was dropped
  (Nyala strike was 3 Dec in every time zone) and replaced with the
  verified Friday Bitcoin story; Huang / Carney / Europa Clipper
  appear only in DATE CHECK as excluded 3 Dec items. Full wire +
  UTC basis per item in SOURCES.md.

## Gates (all measured on the final file)

- entry.png: 63,528 bytes, sha256
  1b7d575e2fc180ab3e19ed3001abe9027436af50cf7a2391578ed171c3ecfadf
- Determinism: two server-form runs (python3 -P -s, neutral cwd,
  MAKEFUN_OUTPUT_DIR set) byte-identical; the work-v2 copy matches.
- Mode 0644, 1024×1024, well under 1 MiB.
- FIT-CHECK: 0 issues (counts, numbering, continents, footnote
  refs, every text block measured against its box).
- colourful@300: 27.9% (band 12–28%, measured with a local
  saturation approximation — near the top of the band).
- dark@full: 29.2% (≥10%).
- 300px self-QA: date, numbers band and all three hero headlines
  legible; heroes, cards, map, ALSO and DATE CHECK all read.
  Full-size crops inspected band by band.

## Craft notes

- Glyphs: Liberation baked at exact sizes (serif 56/27/16, sans
  bold 30/13/11, sans 12/10/9), blitted 1:1. Letters were measured
  in context during the bake (rendered after a reference char):
  single-char renders misplace some glyphs' ink by ~1px (kerning/
  hinting), which made the first render's serif headlines touch;
  the context bake brought the engine's output in line with PIL's
  own string rendering (verified pixel-wise on sample strings).
- Build-time helpers (bake_atlas.py, splice_atlas.py,
  atlas_data.txt) remain in work-v2/ but are NOT part of the
  entry; main.py is self-contained, stdlib-only, no network.
- Local python3 is 3.12.3; the code is version-plain stdlib and
  the server runs 3.13.

## Known minor defects (accepted)

- Pins 6 (Melbourne) and 9 (Sydney) sit ~10px apart on the small
  map and partially merge.
- Card 9's thermometer bulb is partly behind its scene tag; the
  Kyiv drone reads as a small silhouette.
- colourful@300 sits near the top of the house band on the local
  approximation (see above).

## Fix-up (post-judging, 4 Dec) — targeted edits only

An API judge (Gemini 3.5 Flash, both orders) ranked v2 above v1
but below the current #1 and named concrete defects; a fix-up
builder (this session) fixed exactly those:

1. **Pin 11 / story 11:** the Mauritania migrant-boat swap was
   checked first and REJECTED on dating — wires date it
   1–2 Dec 2026 (Reuters 1 Dec; IOM/UN News 2 Dec), not 4 Dec
   in any time zone (see SOURCES.md fix-up note). Bitcoin stays
   at card 11; pin 11 moved from the NYC cluster (−74.0, 40.7)
   to the central US (−98.0, 39.5) so it reads separately on
   North America. All 13 pins audited — every pin on its
   story's country (4/10 remain stacked: both are Washington
   DC-metro stories; 6/9 remain merged on Australia).
2. **Card 6 scene:** the price-tag polygon's edges slashed
   through SALE/PRICES/DROPPED and ran into the COURT RULING
   tag. Replaced with a bordered tag card (x+6..x+92) holding
   the three lines; the COURT RULING tag (left edge x+96) is
   now fully clear.
3. **Card 5 source:** "US EMBASSY · REUTERS" (107px) ran under
   the CONFIRMED chip. Printed source shortened to
   "EMBASSY · REUTERS" (93px), and card()'s source width is
   now chip-aware (w − 20 − chip width) so no card source can
   reach its chip. The strike placard was also raised 3px so
   its bottom edge clears the 24-HR STRIKE tag.
4. **Cards 4 & 10 scenes:** card 4's bank shifted left
   (centre 0.36w, half-width w/4) so its base bar and right
   column clear the 13:30 UTC tag (left edge x+128). Card 10's
   folder shrunk and moved left (right edge x+100 vs the
   SENTENCING tag's x+110); its paper lines previously spilled
   below the folder and scene — now inside the folder.
   Card 11's chart points were lifted so the dip vertex and
   the recovery segment clear the STEADIES tag (left edge
   x+128, top y+28).
5. **Card 10 headline:** "Ex-NSA chief" → "Ex-NS adviser
   John Bolton faces sentencing today" (Bolton was the
   National Security Advisor, not head of the NSA). The
   3-line wrap overflowed the card body area by 2px, so the
   body was trimmed to two lines (facts unchanged; Maryland
   detail remains in SOURCES.md).

Re-verification (final file):
- entry.png: 63,590 bytes, sha256
  c04b20acddae47902231fd5827174cf7b66e08b755198bcf5556e52b262c6469
- Determinism: two server-form runs (python3 -P -s, neutral
  cwd, fresh output dirs) byte-identical; work-v2 copy matches.
- Mode 0644, 1024×1024, well under 1 MiB.
- FIT-CHECK: 0 issues (29 stories = 13 mains + 16 ALSO,
  numbering, continents, footnote refs all audited).
- colourful@300: 27.8% (band 12–28%); dark@full: 19.2%
  (≥10%; local saturation/luminance approximation).
- 300px QA: date, numbers band, all three hero headlines
  legible. Full-size crops of cards 4, 5, 6, 10, 11 and the
  map re-inspected: all named collisions gone.

## Remaining for the parent

Publish, bundle (this builder's session + usage rows), kit check,
API judging, show the user, submit on their call. The muse-usage
rows for this builder still need attaching.
