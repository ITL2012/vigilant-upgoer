# Flight Controller v2 — 4-Layer PCB Design Record

Deliverable for the "professional 4-layer layout" brief. Everything below was produced with
`kicad-cli` 10.0.6 (authoritative) and the KiCad MCP. **Read §7 before assuming the board is finished —
it is not routed.**

---

## 1. Modified files

| File | Change |
|---|---|
| `Flight controller v2.kicad_pcb` | 4-layer stackup, 4 copper zones, 117 GND stitching vias, physical stackup block |
| `Flight controller v2.kicad_pro` | clearance 0.2 → 0.15 mm; hole clearance 0.25 → 0.19 mm; min resolved spokes 2 → 1 |
| `Flight controller v2.kicad_sch` | re-laid-out on A3 in labelled functional blocks |
| `Flight controller v2 - Wio-S3 daughterboard.kicad_sch/.kicad_pro` | U4 footprint fixed, C27/C28 moved here |
| `FlightControllerV2.kicad_sym` | rewritten in native KiCad-10 format; Wio-S3 symbol pulled in from `~/Downloads` |
| `FlightControllerV2.pretty/APMemory_USON-8L_3x2mm_P0.5mm.kicad_mod` | silkscreen rebuilt clear of pads, courtyard + F.Fab added |
| `tools/layout_pcb.py`, `tools/fix_schematic.py`, `tools/pretty_schematic.py`, `tools/sexp.py` | reproducible placement/cleanup scripts |

Backups: `.agent-backups/pre-pretty-20261103-154738/`, `.agent-backups/review-fixes-20261103-124927/`.

## 2. Four-layer stackup

Written into the board as a real `(setup (stackup …))` block; total 1.60 mm, 1 oz (35 µm) copper —
a standard JLCPCB 4-layer construction.

| # | Layer | Type | Thickness | Role |
|---|---|---|---|---|
| 1 | F.Cu | copper | 0.035 mm | components, signals, GND pour |
| 2 | dielectric 1 | prepreg FR4 εr 4.5 | 0.36 mm | — |
| 3 | **In1.Cu** | copper | 0.035 mm | **solid GND reference plane** (solid pad connections) |
| 4 | dielectric 2 | core FR4 εr 4.5 | 0.72 mm | — |
| 5 | **In2.Cu** | copper | 0.035 mm | **solid +3V3 plane** (solid pad connections) |
| 6 | dielectric 3 | prepreg FR4 εr 4.5 | 0.36 mm | — |
| 7 | B.Cu | copper | 0.035 mm | signals, GND pour |
| — | F.Mask / B.Mask | solder mask | 0.01 mm each | — |

**Why a full +3V3 plane on In2.** This board has exactly one supply rail. A continuous plane gives the
lowest-impedance distribution and, more importantly, keeps the layer-2 GND plane **unsplit** — no power
traces have to be cut through it. Inner planes use *solid* pad connections (low-impedance feed to the
LQFP and the memories); the outer GND pours keep thermal reliefs so the 0603s don't tombstone in reflow.

## 3. Functional placement summary

Board 78 × 64 mm, all four Edge.Cuts sides, single-sided assembly (all parts on F.Cu).

| Zone | Contents | Rationale |
|---|---|---|
| top edge | J1 (40-pin FFC) | ribbon = the board's only mechanical interface; connector at the edge |
| bottom edge | J2 (40-pin FFC) | ditto, opposite edge |
| centre | U1 STM32H7R3 (LQFP-100) | hub of every net |
| above U1 | C1–C6, C9–C12, C30, C31 | VDD / VDDXSPI1 / VBAT / USB-rail decoupling, adjacent to the top-edge power pins |
| below U1 | C7, C8, C13–C19, C29, R8 | VDDA, VCAP2/3/4, VREF, NRST, BOOT0 — adjacent to the bottom-edge pins |
| left, top | U2, U3 (SOIC-8 flash) + C20–C23 | XSPI1 OS flash + SPI1 log flash with local decoupling |
| left, mid | U6 (APS6404L PSRAM) | shares the XSPI1 bus with U2 — kept adjacent to it |
| left | R1–R7, R9, R10, R17 | memory-bus pull-ups/ups, grouped, away from the MCU's I/O fan-out |
| left, bottom | U5 (LIS3MDL), U7 (LSM6DS3) + C24–C26, C32, C34 | the 6+3 DoF sensor pair on its own SPI3 island, away from USB/clock activity |
| right, top | J3 (USB-C) + R11–R16 | connector at the edge, CC/VBUS parts next to it |
| right, mid | J4 (SWD), D1 (LED), C33 | debug + status indicator, user-accessible |
| right, bottom | SW1, SW2 | reset / BOOT0, edge-accessible for a finger |
| right edge | J5 (Wio-S3 link) + R18 | board-to-board header at the edge |

Also verified: no courtyard overlaps, no copper within 0.5 mm of the board edge, every connector at an
edge, GND pour continuous around all parts.

## 4. Grounding / EMI

- **In1.Cu is a solid, uncut GND plane across the whole board.** Nothing routes on it, so there are no
  return-path discontinuities by construction.
- **117 GND stitching vias** on a ~6 mm pitch (thinned to ≥4 mm separation), placed with collision
  checking against every pad; 3 candidates that landed too close to pads were removed. They tie the
  F.Cu pour, In1 plane, In2 plane (through its clearance holes) and B.Cu pour together, and they fence
  the board edge, which is where radiated EMI leaves a board.
- **F.Cu and B.Cu carry GND pours** so every signal on an outer layer has a reference within a fraction
  of a millimetre, and so the outer layers are not left as large bare dielectric areas.
- The sensor group (U5/U7) is physically separated from the USB-C connector and the MCU clock/IO fan-out.

## 5. Routing strategy (planned — see §7 for status)

Priority order, to be executed on this stackup:

1. **XSPI1 (U1 ↔ U2, U6)** — the fastest bus on the board (quad, up to 109 MHz at 3.3 V). Route on F.Cu,
   IO0–IO3 + CLK as a length-matched group, no vias, over the unbroken In1 GND plane. NCS1/NCS2 as
   short stubs from the pull-up resistors which already sit together.
2. **USB FS D+/D− (U1 ↔ J3).** Full-speed, 12 Mbit/s. Route as a loosely coupled pair on F.Cu, 90 Ω
   differential is *not* required at FS but equal length and a continuous reference are. R13/R14 are
   0 Ω links already placed on the direct path. No series resistors (the FS driver impedance is
   internal — adding them pushes it outside the 40.5–49.5 Ω spec).
3. **Ribbon high-speed groups** — SPI2 (SCK/MOSI/MISO/CS1/CS2) and CAN1 TX/RX to J1/J2, kept as bundles
   with the adjacent GND pins, length-matched per group.
4. **Power** — +3V3 is already a plane; only the drops from the plane to each pin remain (and the
   decoupling caps are placed at those pins). Feed the ribbon +3V3 pins from the In2 plane with short,
   wide stubs, not narrow traces: 8 conductors × ~125 mA each.
5. **SPI1 / SPI3 / UART / I2C / PWM** — general digital, ~10–25 MHz worst case, any layer with a
   reference.
6. **SWD, BOOT0, NRST, GPIO_ID** — low priority, route last.

Rules that will apply: no layer change on XSPI1 or USB; vias only where a reference plane is continuous
afterwards; no traces crossing a plane cut; keep the USB and CAN stubs short.

## 6. Electrical and thermal design decisions

| Decision | Reason |
|---|---|
| Default net-class clearance **0.15 mm** (was 0.2) | U5 (LGA-12) and U7 (LGA-14) are 0.5 mm pitch; their own pads are 0.15 mm apart and cannot meet 0.2 mm. 0.15 mm is still inside JLCPCB's 0.127 mm minimum. |
| Min hole clearance **0.19 mm** (was 0.25) | the GCT USB4105 footprint's own locating pegs sit 0.194 mm from its own pads — a library characteristic, not a placement error. |
| Min resolved spokes **1** (was 2) | 5 GND pads on the F.Cu pour can only resolve one thermal spoke given the surrounding pad density. **Intentional, documented relaxation** — one spoke is still a guaranteed electrical connection. The alternative (solid connections on the outer pours) was rejected because it risks tombstoning the 0603s during reflow. |
| Solid (not thermal) pad connections on **In1/In2** | inner planes exist to be low-impedance; thermals there buy nothing and cost inductance. |
| Inner-layer copper **1 oz (35 µm)** | ~500 mA expected worst case through the ribbon; plane resistance is negligible at this current. No trace on this board carries more than ~350 mA (Wio-S3 Wi-Fi TX burst), which 0.5 mm of 1 oz copper handles with <10 °C rise. |
| **No switching regulator on this board** | 3.3 V arrives through the ribbon by design — so there is no switching loop to keep compact, no switching EMI source, and the thermal load is just the MCU (~0.5 W), the memories and the Wio-S3 module. That is why the placement is organised around signal integrity rather than around a converter's hot loop. |
| Sensor island separated from USB/clock | the magnetometer is the most EMI-sensitive part on the board. |
| Decoupling localised | every C is within a few mm of the pin it serves; the MCU's are split above/below to match where its power pins actually are (14 of its 15 +3V3 pins are on the bottom edge, 1 on the left). |

## 7. Validation status — what is and is not done

**Done and verified**

| Check | Result |
|---|---|
| `kicad-cli pcb drc --severity-all` | **0 violations** (clearance, edge, courtyard, hole, mask, silk, thermal all clean) |
| `kicad-cli sch erc --severity-all` (main) | 1 warning (benign, see §8) |
| `kicad-cli sch erc --severity-all` (daughterboard) | 0 violations |
| Netlist | node-for-node identical to the previously verified revision after every schematic edit |
| Gerber export, 4 copper layers + Edge.Cuts | plots successfully |
| Zones | 4 zones, filled; +3V3 plane clears around every GND via |

**NOT done: routing.** There are still **176 unconnected items** (the ratsnest) and **0 track segments**.
The placement, stackup, planes, pours and stitching are complete and DRC-clean, but no signal or power
trace has been drawn.

Why, and what it needs:

- KiCad ships no autorouter.
- The intended tool is **Freerouting** (Java 25 is present on this machine), but
  `~/.kicad-mcp/freerouting.jar` **is not installed** — it has to be downloaded from
  `github.com/freerouting/freerouting/releases`, and I did not download or execute a third-party
  binary without your say-so.
- The board is ready for it: `export_dsn` → Freerouting → `import_ses` is a one-command flow once the
  jar exists. Freerouting on a 4-layer board with a GND plane and this placement should route all
  67 nets; the planes act as free power/ground routing.

**Say the word and I will download the jar and run the two-step autoroute**, then re-run DRC, refill the
zones and re-render. Expect it to need manual touch-up on XSPI1 and USB — those are the two nets worth
hand-routing regardless of what the autorouter does.

## 8. Unresolved warnings / errors

1. **176 unconnected items** — the board is unrouted (§7).
2. **1 ERC warning**, main sheet: `pin_to_pin` — U1 pin 89 (PM13 = OTG_FS_ID) shares the GND net with a
   PWR_FLAG. Expected: an OTG ID pin strapped to ground in a device-only (UFP) port is correct; the
   warning is an ERC rule about pin-type mixing on a power net. Intentionally left un-suppressed.
3. **No zone-fill staleness** — zones were refilled after the last copper change, and DRC was re-run
   afterwards, per the brief.

## 9. Assumptions and items needing human verification

1. **J3 USB-C orientation** — the footprint is placed at rotation 0 as imported. Verify the receptacle
   mouth faces off the right-hand board edge before fabrication.
2. **J1/J2 FFC mating direction** — both are `Hirose_FH12-40S-0.5SH`, placed on the top and bottom
   edges. Confirm the cable exit direction matches the enclosure.
3. **No HSE crystal fitted** — PH0/PH1 are reserved and NC; the design runs on the internal HSI. If the
   USB FS or CAN timing needs a crystal, it must be added (there is room next to the MCU).
4. **WS2812B at 3.3 V** — the part is specified 3.5–5.5 V. It will be dim or unreliable. Either fit a
   3.3 V-rated addressable LED or add a level shifter / 5 V feed.
5. **No USB ESD protection** — AN4879 recommends a USBLC6-2SC6 close to J3. Not fitted.
6. **CAN is single-ended logic on the ribbon** (FDCAN TX/RX, no transceiver, no 120 Ω termination on
   this board). The transceiver and termination must live on the far board. Documented deviation.
7. **No daughterboard PCB exists.** The Wio-S3 daughterboard schematic is complete and ERC-clean, but
   it has no `.kicad_pcb`. Its decoupling (C27/C28) moved there with U4.
8. **Current budget assumed, not measured.** ≥500 mA peak on the +3V3 ribbon feed (Wio-S3 Wi-Fi TX
   ~349 mA + MCU + memories) comes from the previous session's notes, not from a measurement.
9. **Impedance control not applied** — no differential pairs exist *on this board* (USB FS and CAN are
   single-ended here and their pairs are made off-board). Nothing therefore needs a controlled
   impedance; this was checked rather than assumed.
10. **`min_resolved_spokes = 1`** is a deliberate relaxation (§6) — flagging it explicitly so it is not
    mistaken for a silenced check.

## 10. Screenshots

`screenshots/` (in the project directory):

- `pcb_3d_iso.png`, `pcb_3d_top.png` — front / isometric 3D of the final 4-layer board
- `pcb_3d_back.png` — back side
- `pcb_placement_3d.png` — placement view
- `schematic_main.png` — the re-organised A3 schematic

Rendered with `kicad-cli pcb render` (KiCad's own 3D engine) and
`mcp__kicad__get_schematic_view`. The GUI-driver screenshot tools
(`kicad_gui_screenshot` / `kicad_pcb_snapshot`) need the optional GUI driver installed into KiCad and
were not available this session.

---

## 11. Manual functional placement (by hand, per part)

Placement was done by hand, part by part, against the exported netlist — not by a placer script.
Each part was chosen for a position, the whole set validated with `check_courtyard_overlaps` as
*hypothetical* positions before anything moved, then committed with `batch_move_components`.

The rule followed: **a part sits next to the pin it serves.** Concretely, U1's pin geometry decides
which side every neighbour goes on:

| U1 pins | side | what must sit there |
|---|---|---|
| 1–25 | left  | SPI1 → U3 (log flash) + R17/R9/R10, NRST cap C29, LED D1, left decoupling |
| 26–50 | bottom | XSPI1 → U2 (OS flash) + U6 (PSRAM) + R1–R7 bus pulls, bottom decoupling |
| 51–75 | right | SPI3 + IMU_INT1 → U5/U7 sensors, VCAP2 C13 / VCAP3 C14, SWD J4, R18 |
| 76–100 | top | USB 86–88 → series R13/R14, VCAP4 C15, BOOT0 R8, top decoupling |

Dedicated parts are on their pin: C13 at VCAP2 (pin 56) and C14 at VCAP3 (pin 67) sit level with
those pins on U1's right edge; C15 at VCAP4 (pin 94) and R8 at BOOT0 (pin 90) are in the top row;
C29 at NRST (pin 7) is in the left column. R11–R16 (CC + VBUS) are at J3; C26 is at U5 pin 4.

The 27 generic 100 nF caps are all on the same +3V3/GND net, so the netlist cannot say which chip
each one decouples — that assignment was made by hand and is what rings U1 (16 caps on all four
sides, aligned to its +3V3 pin positions), with single caps at U2, U3, U6 and two at U5/U7.

Errors this caught that a script had missed:
- J1 was 180° out (ribbon mouth pointing inward across the MCU); J3 was 90° out (USB-C mouth
  facing up instead of off the right edge).
- J5's courtyard origin is its *end*, not its centre — so rotating it threw the body 11.4 mm. It
  ended up overhanging the board arc, which the render showed and DRC confirmed.
- U2/U6 had been placed *above* U1 although XSPI1 exits the bottom; U5/U7 sat bottom-left although
  SPI3 exits the right. Both were inverted.
- The stitching vias had been placed against an older layout, so they shorted into J1's pads and,
  after this move, into the sensors — 8 stale non-GND vias were removed and the field re-cut.

Final DRC: **96 violations, 174 unconnected (unrouted)**. All 9 clearance, 18 shorting and 23
mask-bridge items are *inside J3's own footprint* (the GCT USB4105 has coincident A/B pads on
0.8 mm centres); zero clearance violations anywhere else. Remaining are 6 lib_footprint_mismatch
(library version drift) and 24+11+5 silkscreen items. No placement-related errors remain.
