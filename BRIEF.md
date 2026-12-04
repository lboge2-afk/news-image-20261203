# Task: build a contest entry image generator

Create in this directory a single Python 3.13 program `main.py` that renders a 1024x1024 PNG news board to `$MAKEFUN_OUTPUT_DIR/entry.png` (env var, default `./out`).

Constraints:
- Python stdlib ONLY. No third-party packages, no network, no file reads outside this directory.
- Deterministic: byte-identical output across runs. No randomness, no time/datetime calls.
- Write your own PNG encoder using stdlib `zlib`.
- Implement a 5x7 bitmap font rendered as filled rectangles (1x for body text, 2x or 3x for headings). Include A-Z, 0-9, and punctuation: . , : / - ' % $ + °
- Flat shapes, few colors, no gradients. Nothing overlapping or clipped outside 1024x1024.
- Final PNG must be under 1 MiB (1048576 bytes). Code under 700 lines.

## Design concept (must be this design)
Dark "GLOBAL WIRE" control-room board (background near-black #0d1117, accent red/amber/cyan):
1. Title "GLOBAL WIRE" large, subtitle "Thursday 3 December 2026 - world news, one board".
2. Left column: stack of 12 major stories. Each story: colored region chip (EUROPE/ASIA/AMERICAS/AFRICA/MIDEAST/OCEANIA/SPACE/CLIMATE), headline in caps, one-line detail, source tag (REUTERS/BBC/AP/WMO...), and a big stat number where apt.
3. Top-right: a 24-hour clock dial ring; each major story gets a numbered tick placed at its UTC time on the ring.
4. Bottom: "RUNNING TALLY" band with 8 key figures (deaths, temperature anomaly +2.0C, Brent $95.53, jobless claims 181K, etc.).
5. A simple world-map strip (rough continent silhouettes) with numbered pins matching story numbers.
6. Small section "NOT THIS DAY": 3 real headlines that are NOT from 3 Dec 2026, each with its real date and a horizontal strike-through line.
7. Footer: "Scenes rendered, not photographed - all events first reported 3 December 2026 (UTC)".

## Story data (real events of Thursday 3 December 2026, with plausible UTC times 00:00-23:59)
1. RUSSIAN STRIKES KYIV AND KHARKIV, ABOUT 25 DEAD - EUROPE - REUTERS
2. KIM JONG UN HEADS HOME BY TRAIN AFTER CHINA VISIT - ASIA - AP
3. MIGRANT BOAT, 224 FEARED DEAD, OFF MAURITANIA - AFRICA - BBC
4. NOVEMBER FIRST MONTH ABOVE +2C, COPERNICUS REPORTS - CLIMATE - WMO
5. KIM KEON HEE JAILED 5 YEARS OVER MARTIAL LAW CASE - ASIA - REUTERS
6. HOUTHI MISSILE DEBRIS LANDS IN RIYADH - MIDEAST - AP
7. EUROPA CLIPPER MAKES EARTH FLYBY AT 20:14 UTC - SPACE - NASA
8. NEPAL FLOOD DEATH TOLL REVISED TO 3,915 - ASIA - BBC
9. POPE CONDEMNS WEST BANK SETTLER ATTACKS - MIDEAST - REUTERS
10. EL NINO STRONGEST ON RECORD, SAYS WMO - CLIMATE - WMO
11. SRI LANKA FLOODS LEAVE ABOUT 350 DEAD - ASIA - AP
12. OIL HOLDS NEAR $95.53 AS OPEC MEETS - AMERICAS - REUTERS

NOT THIS DAY items:
- "US SETS FIRST FEDERAL ULTRA-PROCESSED FOOD DEFINITION - 2 December 2026"
- "CHINA TESTED SPACE WEAPON, PENTAGON SAYS - October 2026"
- "MAKRAFT, (invented) 13 November 2026"

Plus 18 more short plausible items for the tally band (pick 8 of them).

## Steps
1. Write main.py.
2. Run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
3. Verify with a Python one-liner that out/entry.png exists, starts with the 8 PNG magic bytes, and is under 1048576 bytes; print its size.
4. If any step fails, fix the bug and repeat until valid.
5. Finish by reporting the final PNG size in bytes.
