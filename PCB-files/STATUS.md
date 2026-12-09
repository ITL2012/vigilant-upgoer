# vigilant-upgoer - the three boards

A rocket at Mach 2.5: a flight controller, a GPS and radio daughterboard,
and a servo power board. Three PCBs, the same outline, the same four
holes, stacked on M2.5 standoffs.

```
  Flight controller v2            (the main board)
  Daughterboard GPS + Wio-S3       (stacks above, FFC at the bottom)
  Power board servo + buzzer       (stacks below, FFC at the top)
```

**Read this first**, then each board's own document.

---

## The shared mechanical standard

All three boards use the **main board's Edge.Cuts exactly**: a 66 mm
circle with three flats, 65.02 x 58.79 mm, with the centre at (45.000,
45.000) on the main board and (33.025, 29.419) on the other two (the same
shape translated by -11.975, -15.5811). It is copied as
`(start)/(mid)/(end)` arcs - do not rebuild it from a rectangle.

The four mounting holes are the main board's 40 x 40 mm pattern:

    (25, 25)   (65, 25)
    (25, 65)   (65, 65)

They are `MountingHole_2.7mm_M2.5_Pad` - **plated and on GND**, so a
metal standoff is also a ground path between the boards.

The main board's J1 and J2 are the same 50-pin FFC **wired in parallel** -
every net on J1 is the same net on the same pin of J2 - so a daughterboard
plugs into either.

---

## Where each board stands

Measured 2026-12-08 with `kicad-cli` 10.0.6, zone refill enabled, fresh XML
netlists, and direct `pcbnew` geometry checks.

**Integration state:** the daughterboard measurements are from its project PCB.
The flight and power measurements are from the strongest fully validated scratch
candidates; their promotion into the project PCBs awaits explicit integration
authorization. The remaining unconnected items below are real limitations, not
excluded warnings, so the flight and power candidates are not manufacturing
releases.

| board | schematic ERC | candidate PCB DRC | tracks / vias | schematic ↔ PCB pad-net parity |
|---|---|---|---|---|
| **Flight controller v2** | **0 errors, 1 reviewed warning** (intentional USB-host ID grounding on U1 PM13) | **2 reviewed library warnings; 54 unconnected**; no other violations | **2,330 / 421** | **0 errors** (492 schematic nodes, 528 board pad keys) |
| **Daughterboard GPS + Wio-S3** | **0 errors, 0 warnings** | **0 violations; 0 unconnected** | **533 / 63** | **0 errors** (126 schematic nodes, 158 board pad keys) |
| **Power board v4** | **0 errors, 0 warnings** | **3 reviewed library warnings; 8 unconnected**; no other violations | **782 / 113** | **0 errors** (255 schematic nodes, 275 board pad keys) |

All three boards were placed by functional block before routing. The validated
candidates preserve footprint placements and pad-net assignments. Flight and
power have **zero In1.Cu tracks**: the flight In1 layer remains a solid GND
reference, and the power In1 layer remains pour-only.

The flight candidate has no ordinary-signal opens; its residuals are **41 GND**
and **13 +3V3** copper-island connections. The power candidate's residuals are
**4 GND, 2 BATT_PROTECTED, 1 +3V3_RAW, and 1 SW_B**. A separate read-only review
confirmed that all eight power residuals are required electrical connections,
not disposable DRC artifacts. No safe target-only route was established for
them without power-width narrowing, via-in-pad, or broader rerouting.

The remaining `lib_footprint_mismatch` warnings are reviewed customizations:
flight J1/J2 and power U2/J21 have cosmetic silk/fab decluttering; power U1
uses intentional 0.30 mm thermal-via drills instead of the library's 0.20 mm.
Power J24's incorrect resistor footprint content was corrected to the specified
0603 capacitor geometry while preserving its placement and pyro-arm nets.

---

## Flight controller

- J1/J2 retain the shared 50-pin FFC pin map, and the reserved
  `SPI2_CS2`/`GPIO_ID_A` geometry is preserved exactly in the integrated
  candidate.
- `+3V3`, `+3V3_RAW`, and `+3V3_FUSED` use the `Power33` netclass. The In2 pour
  and routed power branches were checked together after every candidate merge.
- **X1 is a 16 MHz HSE crystal** on U1 PH0/PH1 with C43/C44 load capacitors.
- The best integrated candidate reduces the clean routed checkpoint from 60 to
  **54 unconnected items** without adding clearance, hole, edge, dangling,
  crossing, short, or starved-thermal violations.

### Flight high-speed review — corrections required before release

Read-only review and independent `pcbnew` geometry checks found these defects in
the integrated candidate. They are not additional DRC violations, and no
high-speed route edits have been applied:

- **Ground/decoupling first:** U6.4 GND, U1 VSS42/VSS50/VSS132/VSS138, U1
  VDD69/VDD133/VDD139, C31.1, and C7.2 are among the measured opens. Close these
  before treating the affected interfaces as sound. The In1-zone/F.Cu-GND open is
  an island-level connectivity report, not evidence of a floating In1 plane: the
  saved In1 fill is one continuous 2,909.961 mm² polygon, and all 78 through GND
  vias have measured annular overlap with it. KiCad reports only the parent zone
  UUIDs and their shared (77.516, 45.000) anchor, not the exact F.Cu island.
  Independent collision checks confirmed physically isolated F.Cu islands,
  including those touching U1.80 and C7.2. Repair these with short local GND
  tracks/through vias in the authorized routing pass; do not alter In1 or add vias
  there indiscriminately.
- **USB:** reroute D+/D− as a symmetric, closely coupled F.Cu pair with short
  connector-side U10 shunt taps. D− currently reaches y=28.1436 and includes an
  11.649 mm horizontal detour; endpoint-path and ESD-branch asymmetry is severe.
  Preserve the existing no-via strategy, but do not claim a measured timing or
  impedance violation without the applicable device/stackup limits.
- **HSE:** HSE_IN totals 13.954 mm with two vias and 6.763 mm on In2. HSE_OUT has
  6.134 mm on B.Cu with no adjacent In2 `+3V3` pour at sampled points. Rebuild
  X1/C43/C44 as a short, symmetric local F.Cu network over In1 GND. Preserve the
  sound 2.850 mm U1.14–X1.2 and 2.956 mm C43.1–X1.1 portions where practical.
- **XSPI1:** localize R6's IO2 pull-up instead of retaining its roughly 22.5 mm
  bus stub. Reroute bottom-layer IO/NCS sections over a continuous reference and
  stitch every retained transition. Independent saved-fill sampling found large
  reference gaps on IO2, IO3, NCS1, and NCS2. Preserve XSPI1_CLK and IO1's
  F.Cu/no-via reference strategy, while shortening IO1's detour and establishing
  a real bus skew budget.
- **SPI1 flash:** SCK totals 19.653 mm with three vias and 12.888 mm on B.Cu;
  approximately 6.166 mm lacks adjacent In2 `+3V3`. MISO totals 22.562 mm and has
  the same reference problem. Reroute SCK/MISO with continuous reference and
  nearby return stitching; preserve F.Cu-only NSS where compatible.
- **SPI4 microSD:** SCK totals 40.940 mm with four vias, and all 7.452 mm of its
  B.Cu routing lacks adjacent In2 `+3V3`. The measured U1.11–J11.7 MISO path is
  60.787 mm, including 35.820 mm on B.Cu with approximately 34.637 mm without
  that reference. Remove the loop and long SCK/MISO parallel run with a direct,
  continuously referenced reroute.

These are saved-geometry and filled-pour checks, not field-solver, impedance, or
timing certification. No reserved `SPI2_CS2`/`GPIO_ID_A` changes are proposed.

## Daughterboard

- **R4 and R5 (4.7 kohm to +3V3_RAW)** provide the external `GNSS_SCL` and
  `GNSS_SDA` pull-ups.
- J2's U.FL `top_keepout` prohibits tracks, vias, pads, and copper pour while
  allowing footprints; this correction is required for RF connector clearance.
- The project PCB is fully connected and has clean DRC, ERC, and pad-net parity,
  but it is **not RF-signoff complete**. Read-only geometry review confirmed that
  `GNSS_RF_IN` is a 16.878 mm, 0.20 mm route with two signal vias and 14.308 mm
  on B.Cu. Only 7/39 samples along its long B.Cu diagonal have F.Cu GND directly
  opposite; the nearest GND connections to the two RF vias are 5.060 mm and
  7.775 mm away. This does not implement the short F.Cu coplanar route and GND
  fence required by `DESIGN.md` §§2 and 4. Re-route it from the actual fab
  stackup and vendor launch guidance, preserve J2's keepout, and repeat DRC and
  return-path review before fabrication.

## Power board

- The pyro power stage, gate/source connections, and interlocks were corrected;
  fire commands use J25, and J24 remains the 0603-sized pyro-arm solder link.
- The squib outputs use the specified **2 A JST PH connectors**, and the board
  is arranged by power, servo, logic, buzzer, and pyro function.
- **The buzzer is on ribbon pin 46** (`GPIO_B`, on/off only, active buzzer), as
  recorded in `RIBBON_STANDARD.md` §3.4.
- The best validated candidate closes one `BATT_PROTECTED` island using six
  1.0 mm B.Cu segments. The eight remaining opens are concentrated around the
  U2/C12/L2/R9 circuitry and the U4/C12 ground escapes; they must be resolved
  or explicitly accepted before fabrication.

---

## The 3.3 V power budget

Computed from the datasheets, for the whole stack:

| item | typ | max |
|---|---|---|
| STM32H7R3Z8T6 at 600 MHz, cache on | 320 mA | 550 mA |
| APS6404L-3SQN PSRAM at 133 MHz | 30 mA | 40 mA |
| 2 x W25Q128JVSIQ flash, reading | 30 mA | 40 mA |
| LSM6DS3 + LIS3MDL + BMP581 + LPS22HH | 1.8 mA | 1.8 mA |
| RGB LED + 3 discrete LEDs | 26 mA | 66 mA |
| the USB-C's CC resistors and the ESD array | 0.2 mA | 0.2 mA |
| **the flight controller subtotal** | **408 mA** | **698 mA** |
| MAX-M10S GNSS, continuous tracking (25 mW) | 7.6 mA | 45 mA |
| Wio-S3: the ESP32-S3R8 WiFi + the SX1262 LoRa | 120 mA | 350 mA |
| **the daughterboard subtotal** | **128 mA** | **395 mA** |
| **the 3.3 V rail total** | **536 mA / 1.77 W** | **1093 mA / 3.61 W** |

So the 3.3 V regulator wants **at least 1.1 A**, and 2 A gives margin.

---

## The servos

Eight 10-25 kg.cm metal servos (the MG90S class and up - a 9 g micro is
not enough at Mach 2.5):

| | each | eight |
|---|---|---|
| idle | 15 mA | 0.12 A |
| cruising | 640 mA | **5.12 A** |
| one stalling | 2.5 A | 7.62 A |
| all eight stalling | 2.5 A | 20 A |

Most metal servos are rated **4.8-6.0 V and 6.0 V is their maximum** -
7 V will destroy them. The upper end of the adjustable range is only
usable with 8.4 V-rated (2S) servos.

The full working is in `Power board servo + buzzer/DESIGN.md` sections 1
and 2, with the sourcing in `Power board servo + buzzer/SOURCING_v4.md`.

---

## Things to know before you edit anything

- **The MCP's `add_schematic_component` leaves schematics KiCad will not
  load.** The symptom is "Failed to load schematic" from kicad-cli while
  the MCP still reads the file. Write the symbols and the instances into
  the file directly instead - `add_tps63070.py` and `write_labels.py` show
  the format, and `sch_tree.py` / `clearance.py` parse the files.
- **The MCP's `add_schematic_net_label` does not reliably leave the label
  on the pin.** Write the labels yourself: `write_labels.py` computes
  every pin's position from the library symbols and the instance
  placements and puts each label exactly there.
- **A symbol's y axis points up and the sheet's points down**, so a
  library pin at (x, y) is on the sheet at (ox + rx, oy - ry).
- **`pcbnew.SaveBoard` resets the `.kicad_pro`** - re-apply the project
  rules after every save (`set_project_rules.py`): min copper edge
  clearance 0.35 mm, min hole clearance 0.18 mm, min resolved spokes 1.
- **Footprints' Edge.Cuts graphics join the board outline.** The
  mounting holes' circles and any connector's mechanical outline must be
  on F.Fab, not Edge.Cuts, or the DRC measures copper against them.
- `pcbnew`'s Python bindings degrade once a second board has been loaded:
  take the data out of the SWIG objects before you remove or add
  anything.
- The scripts that built all of this are in
  `/Users/isaac/.hermes/cache/scratch/fcutil/` - `copy_outline_text.py`,
  `apply_power_layout.py`, `replace_fp.py`, `reattach_labels.py`,
  `write_labels.py`, `set_project_rules.py` and the rest.
- **Never use a shell heredoc, and never a multi-line `python3 -c`** - both
  hang the terminal tool here and surface as a denied/timed-out command.
  Write a script file instead.
- **`kicad-cli pcb drc` reads the project's `.kicad_dru`, but a rule whose
  condition matches a footprint by reference does not fire for pad-to-pad
  pairs** (`A.Reference == 'U9'` was tested, both clause orders). A global
  rule does fire. Do not rely on a scoped clearance exception here.

---

## The next work, in order

1. Obtain integration authorization, then promote the strongest validated flight
   and power scratch candidates into their project PCBs without changing their
   preserved placements, project rules, or reserved routing. Re-run the full
   checks after promotion; do not treat the candidates as fabrication-ready.
2. Correct the daughterboard's confirmed `GNSS_RF_IN` defect as a short F.Cu
   coplanar launch using the real manufacturer stackup and u-blox/Hirose
   guidance. Add a continuous reference, local GND fence/return vias, and keep
   digital aggressors out of the RF corridor. Do not alter J2's correct keepout.
3. Resolve or explicitly accept the flight candidate's 54 residual copper-island
   connections and the power candidate's eight residual connections. Preserve
   power widths and the no-via-in-pad rule; broader coordinated rerouting may be
   required around the power board's U2/C12/L2/R9 circuitry.
4. Apply the verified USB, HSE, XSPI1, SPI1, and SPI4 corrections as an
   authorized, separately validated routing pass. Preserve the documented good
   F.Cu routes and reserved geometry, then regenerate DRC/ERC/parity reports and
   per-layer views before any manufacturing release.
