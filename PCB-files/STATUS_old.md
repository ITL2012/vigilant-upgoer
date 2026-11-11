# Project status — 2026-11-08

## Done

### Flight controller v2 (main board)
`PCB-files/Flight controller v2/Flight controller v2.kicad_pcb`

- **DRC: 0 error-class violations** (was 183 at the start of this session).
  Remaining 126 items are all `silk_over_copper` / `silk_overlap` /
  `silk_edge_clearance` warnings plus the 255 `unconnected_items` ratsnest
  entries — the board is deliberately unrouted.
- **0 courtyard overlaps.**
- J3 (USB-C, GCT USB4105) fixed: the board file had every pad stored with
  angle 0 while the footprint sat at 90 deg, so the pad *shapes* never
  rotated with it and the A/B contact rows physically overlapped —
  36 `shorting_items`, 46 `solder_mask_bridge`, 18 `clearance`. Each pad now
  carries the footprint's rotation. (Same class of bug would hit any
  footprint rotated after placement in this KiCad build.)
- The stitching via at (72.5, 57.5) sat directly on SW2's BOOT0 pad, which
  is why its net kept reverting to BOOT0 on every save. Moved to
  (72.5, 47.5) and tagged GND.
- U9 (LPS22HH) clearance fixed with a new project-local footprint
  `FlightControllerV2:ST_LGA-10_2x2mm_P0.5mm_LayoutBorder3x2y` — 0.30 x 0.30
  mm lands per ST AN5886 (1:1 with the package land). KiCad's stock
  `Package_LGA:ST_HLGA-10` uses 0.425 x 0.35 mm, which leaves 0.125 mm
  between pads. Mirrors what was already done for U8 (BMP581).
- Schematic: `sym-lib-table` rewritten (it had been left in a broken state);
  Sensor_Pressure / Sensor_Magnetic / Sensor_Motion now registered.
- Project rules in `Flight controller v2.kicad_pro` verified:
  min_copper_edge_clearance 0.35, min_hole_clearance 0.18,
  min_resolved_spokes 1, netclass clearance 0.15.

### Main schematic tidy-up
`PCB-files/Flight controller v2/Flight controller v2.kicad_sch`

Measured before → after, using the MCP's own text-collision audit:

| | before | after |
|---|---|---|
| text-overlap collisions | 185 | **2** |
| total overlap area | 294 mm² | **0.79 mm²** |
| duplicate global labels | 6 | **0** |
| components whose fields collide | 39 | **0** |

The two that remain are two pairs of adjacent `GND` global labels, 0.4 mm²
each — both are anchored to their own pins, so neither can move.

- **ERC: 1** — the one pre-existing benign `pin_to_pin` on U1's OTG_FS_ID.
  Unchanged by every edit.
- **Netlist: 136 nets before and after, 0 differ.** Every change was proved
  electrically neutral by exporting the netlist and diffing it.
- What was fixed:
  - 166 net labels re-pointed (angle + justification) so their text runs
    along a dense row instead of across it. The anchors never moved — a
    label's `(at x y)` is its electrical connection point.
  - 31 components' Value/Reference fields moved clear of the labels. Those
    are pure annotation, so moving them changes nothing electrical.
  - 8 duplicate global labels removed (two labels with the same name drawn
    at the same point render as double-struck text).
  - U6's (APS6404L) body rectangle was filled dark red, hiding its pin
    names under an unreadable block. Changed to `background`, matching every
    other symbol on the sheet.
  - U6's pin names hidden — they were drawn on top of each other inside a
    5 mm body, and the net labels on the same pins already say what they
    are. Changed in BOTH the schematic's embedded `lib_symbols` and
    `FlightControllerV2.kicad_sym` so the two stay in step (editing only one
    makes ERC report `lib_symbol_mismatch`).
- Verified by rendering the sheet to PDF → PNG, tiling it and reading the
  tiles — not by the collision count alone.
- What is still imperfect: the small sensor symbols (LIS3MDL, LSM6DS3) draw
  their own pin names (VDD, SDA/SCL, INT1/INT2) *inside* the body while the
  net label on the same pin sits just outside, so the two read as doubled.
  Hiding the pin names would fix it, but those symbols come from KiCad's
  system libraries — editing the embedded copy alone makes ERC report
  `lib_symbol_mismatch`, and editing the system library is worse. Left as-is.

### Daughterboard — GPS + Wio-S3
`PCB-files/Daughterboard GPS + Wio-S3/`

- **Schematic decluttered**: 57 text-overlap collisions / 134 mm² of overlap
  → **0 collisions / 0 mm²**. 21 component fields moved clear of the labels
  and 78 net labels re-pointed along their rows instead of across them.
  ERC counts unchanged: 14 `isolated_pin_label`, 19 `pin_not_connected`,
  22 `pin_not_driven`, 1 `power_pin_not_driven` (the spare ribbon signals and
  the module's unused pins).
- **A real wiring defect found and NOT changed** — ERC: *"Both GNSS_RXD_1V8
  and GNSS_RXD_3V3 are attached to the same items"*. Two net names are
  stacked on the MAX-M10S's RXD pin at (60.96, 53.34), so the 1.8 V side of
  the level shifter is shorted to the 3.3 V side. Related: `WIO_TX` also sits
  on that GPS pin, and `WIO_RX` sits on the shifter's output (U3 pin 4), so
  the two UART paths are crossed. The Wio-S3's own UART pins already carry
  `WIO_TX`/`WIO_RX` (they go to the main board over the ribbon), so the GPS's
  UART needs different ribbon pins — that is a design decision, so the
  connectivity was left exactly as found.
- **PCB brought up to the main board's standard**: rounded corners (R=3 mm,
  0.05 mm Edge.Cuts, matching the main board), the 4-layer stackup copied
  from the main board, and the design rules set to 0.35 / 0.18 / 1 with a
  0.15 mm netclass instead of KiCad's defaults.
- **The 50-pin FFC connector was buried 5.5 mm inside the board** — a
  horizontal connector's ribbon cannot enter a socket that is not at the
  edge. It is now flush with the bottom edge, its face 0.5 mm proud of the
  outline, the same relationship the main board's FFC connectors have.
- MAX-M10S (RF_GPS:MAX-M10S) + Wio-S3 + two 74AHCT1G125 level shifter
  channels (the module's I/O is 1.8 V, the Wio-S3 is 3.3 V).
- Ribbon pinout taken from the main board's netlist (50-pin rev, not the
  40-pin rev E in `RIBBON_STANDARD.md` — that file is stale and needs
  updating).
- PCB: 60 x 45 mm, 19 footprints placed, **0 courtyard overlaps, 0
  error-class DRC violations** (only silk warnings + the expected
  unrouted ratsnest).
- 3D model for the MAX-M10S generated as VRML (9.7 x 10.1 x 2.5 mm) because
  KiCad's RF_GPS 3D package is not installed here. The Wio-S3 model
  reference pointed at another machine's path and was removed.

### Power board — servo + buzzer
`PCB-files/Power board servo + buzzer/`

- **Schematic written and complete** — 43 parts, 141 net labels.
- Power path: LiPo → JP1 (1S/2S jumper) → F1 (1812 polyfuse) → Q1
  (reverse-block P-FET) → D1 (TVS) → U1 TPS63060 buck-boost → SERVO_V_RAIL
  (4–6 V, set by the MCU's DAC into the FB pin) → U2 AP2112K-3.3 → +3V3.
- LS1 (12 mm buzzer) driven by Q2; U3 (STM32G0B1CBTx) reads the wanted servo
  voltage over I2C1 from the flight controller and writes DAC1_OUT1 into the
  TPS63060 feedback node.
- **Schematic decluttered**: 78 text-overlap collisions / 107 mm² of
  overlap → **5 collisions / 6.7 mm²**. 43 component fields moved and 86
  net labels re-pointed.
- **PCB brought up to the main board's standard**: rounded corners (R=3 mm,
  0.05 mm Edge.Cuts), the main board's 4-layer stackup, and the design
  rules set to 0.35 / 0.18 / 1 with a 0.15 mm netclass.
- **The LiPo JST was buried 5 mm inside the board with its wire exiting
  into the board interior.** It is now rotated so the wire exits the left
  edge, and its copper clears the edge by the 0.35 mm rule.
- **The second mounting hole was in the middle of the board**; it is now in
  the bottom-right corner, mirroring H1.
- PCB: 70 x 50 mm, **0 courtyard overlaps, 0 error-class DRC violations**
  (only silk warnings + the expected unrouted ratsnest).
- Visually verified from a render: battery connector at the left edge,
  three 3-pin servo headers along the bottom edge, buzzer in the lower-left,
  TPS63060 in the middle with its two inductors, STM32G0B1 on the right half.
- **ERC: 34 `pin_to_pin` warnings, all one class.** 36 of U3's unused GPIO
  pins are deliberately tied to GND, and the GND net carries a `PWR_FLAG` —
  KiCad warns for every bidirectional pin sharing a net with a power output.
  This is the textbook benign pattern, not a fault. Left as-is; the
  alternative is a dozen ERC exclusions.

## MCP improvements

`/Users/isaac/Downloads/KiCAD-MCP-Server/`

### Fixed
- `add_schematic_component` only ever read a nested `component` dict, while
  its own tool schema advertises a flat form (`symbol`, `reference`, `value`,
  `footprint`, `position{x,y}`, `unit`, `angle`, `mirrorY`). Every call in the
  documented form failed with "Component definition is required". The handler
  now accepts both.

### New — `python/commands/schematic_declutter.py`
- **Correct text geometry.** The old model assumed 1.5 mm per character
  (45 % wider than KiCad actually draws) and ignored the label's justify
  entirely, so it reported phantom collisions on rows that are fine.
  Measured against a rendered sheet: the advance is ~0.83 × the font size,
  and `bottom` justify puts the text entirely above its anchor while `top`
  puts it below.
- **A joint solver** (`mode="joint"`, now the default) minimises the total
  overlap area across the whole sheet over several rounds, instead of
  scoring each label against positions the others had before the pass. It
  also shrinks a label's font when no orientation can separate it from its
  neighbours — the only lever left on a 2.54 mm connector row.
- **`audit_schematic_text`** (new, read-only) reports every text overlap on
  a sheet, including component Reference/Value fields, plus duplicate global
  labels. Read-only, so it is safe to run before and after a cleanup to
  compare.
- **`declutter_schematic_fields`** (new) moves component Value/Reference
  fields clear of the labels. Those are annotation, so they can move; a net
  label cannot.
- **`removeDuplicates`** on `suggest_schematic_declutter` removes global
  labels drawn twice at the same point, resolving library symbol pins
  (rotation-aware) first so an attached label is never mistaken for a
  floating one.
- The apply path writes the sheet back **from the end of the file backwards**
  and re-derives the spans each round — editing front-to-back shifts every
  later block's offsets and corrupts the sheet.
- `lint_schematic_cosmetic` gained a `references` filter, so
  `hide_pin_names` can target one symbol (a connector whose pin names
  duplicate its labels) without hiding the MCU's useful pin names.

### Tests
`tests/test_schematic_declutter_improved.py` — 29 new tests covering the
geometry, the joint solver, the s-expression helpers, the duplicate handling
and both apply paths. Full suite: **2543 passed, 107 skipped, 0 failed.**

## The PCBs, updated 2026-11-08

### Power board — PCB brought in line with the new schematic
The board still carried the OLD design (the STM32G0B1, its decoupling, the
old feedback divider and the reset button). Now:
- **off**: U3 (STM32G0B1CBTx), SW1 (reset), R9/R10/R11 (the old servo-sense
  divider and PG pull-up), JP1
- **on**: U4 (MCP4725 DAC, SOT-23-6), D4 (reverse-discharge Schottky),
  F2 (2 A servo-rail polyfuse), R5/R6/R7/R8 (PG pull-up, servo-sense
  divider, I2C pull-ups)
- every pad carries its schematic net; every footprint's value text follows
  the schematic
- **DRC: 0 error-class violations.** One courtyard overlap remains, between
  two parts that were already there (the buzzer and its driver).

### Mounting holes — plated and grounded
All the holes are now `MountingHole_2.7mm_M2.5_Pad`: a PLATED hole with a
5.4 mm pad on GND, so a **metal** standoff bonds the boards' grounds
together - a second ground return path, which matters on the power board
where the servo currents are large.

- Daughterboard: H1 (13, 17.7), H2 (53, 5), H3 (13, 40), H4 (53, 40)
- Power board: H1 (24.43, 5), H2 (58.08, 5), H3 (13, 45), H4 (50.46, 45)
- **Main board: left NPTH.** Its holes are surrounded by parts, and a 5.4 mm
  grounded pad there shorts to them. Grounding them means clearing ~3 mm
  around each corner, which is a placement job.

### Stacking
- The daughterboard's 50-pin FFC moved to x=33 mm, which is the main board's
  J1 offset from its left edge, so the two line up with a ribbon.
- The **hole patterns are not yet identical** - each board's holes are
  placed where its own parts leave room, so the same standoffs will NOT
  currently line up between the boards. Making them identical means
  clearing the corners on all three boards.

## Open items found while tidying

- **Daughterboard: the GPS UART is shorted across the level shifter** (see
  above). Needs two ribbon pins assigned, and the `WIO_TX`/`WIO_RX` labels
  moved off the GPS's RXD pin and the shifter's output.
- **The three boards' mounting holes do not share one pattern yet** (see
  above). The standoffs will not line up until the corners are cleared.
- **The daughterboard's schematic is still the old messy layout** - it has
  not had the functional-block rebuild the power board got.
- **No parts have been sourced** - there is no BOM with LCSC/DigiKey part
  numbers for any of the three boards.
- **The 74AHCT1G125 is the wrong level shifter for a 1.8 V side.** An AHCT
  input threshold is ~0.8 x VCC, so at 3.3 V it needs ~2.6 V and will not
  read a 1.8 V signal. A 74LVC1T34 / 74AVC1T34 / 74LVC2T45 class part is
  needed for 1.8 V <-> 3.3 V.
- The power board's 34 ERC warnings and the daughterboard's 19/22/1 counts
  are the expected "spare pin" and "unused GPIO tied to GND" patterns.

## Still to do

### Main board routing and placement
The user's job. Placement and routing on the main PCB are untouched.

### Stale documentation
- `RIBBON_STANDARD.md` still describes the 40-pin rev E. The board is now
  50-pin (nets added: UART8, GPIO_A-E, extra grounds).
- `PROJECT_LOG.md` and `HARDWARE_CHANGES_2026-11-05.md` predate this session.

## User's stated intent
"i can place the board manually" — routing is the user's job. Placement on
the daughterboard and the power board is done as a starting point and may be
moved.
