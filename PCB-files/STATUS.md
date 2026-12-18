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

Measured 2026-12-12–15 with `kicad-cli` 10.0.6, zone refill enabled, fresh XML
netlists, direct `pcbnew` geometry checks, and per-layer SVG renders.

**Integration state:** these measurements are from the three current project
PCBs. The reviewed flight and power routing candidates, including coordinated
C4, U1.69 VDD/GND, R28/EN33, SW_B/GND/FB33, L2/+3V3_RAW, C12/GND, and
R9/BATT_PROTECTED repairs, have been promoted;
other additive and narrowly coordinated scratch repairs have not produced
another valid improvement. The remaining unconnected items below are real
limitations, not excluded warnings, so the flight and power boards are not
manufacturing releases.

| board | schematic ERC | project PCB DRC | tracks / vias | schematic ↔ PCB pad-net parity |
|---|---|---|---|---|
| **Flight controller v2** | **0 errors, 1 reviewed warning** (intentional USB-host ID grounding on U1 PM13) | **2 reviewed library warnings; 47 unconnected**; no other violations | **2,345 / 421** | **0 errors** (492 schematic nodes, 528 board pad keys) |
| **Daughterboard GPS + Wio-S3** | **0 errors, 0 warnings** | **0 violations; 0 unconnected** | **533 / 63** | **0 errors** (126 schematic nodes, 158 board pad keys) |
| **Power board v4** | **0 errors, 0 warnings** | **3 reviewed library warnings; 1 unconnected**; no other violations | **804 / 121** | **0 errors** (255 schematic nodes, 275 board pad keys) |

All three boards were placed by functional block before routing. The validated
project PCBs retain their reviewed functional-block placements and pad-net
assignments; L2's documented 0.325 mm relocation remains the only placement
change across the promoted residual repairs, and the C12 repair moves no
footprints. Flight and power have **zero In1.Cu tracks**: the flight In1 layer
remains a solid GND reference, and the power In1 layer remains pour-only.

The flight board has no ordinary-signal opens; its residuals are **35 GND** and
**12 +3V3** copper-island connections. The power board has **1 BATT_PROTECTED**
residual connection. A separate read-only review confirmed
that all six original power residuals were required electrical connections, not
disposable DRC artifacts. A coordinated EN33 relocation and R28 GND stitch closed
the R28/C11 island without changing power or pyro copper. A later coordinated
SW_B/GND/FB33 repair closed SW_B using a short two-layer connection, a local GND
stitch, and small PYRO_SENSE2/FB33 jogs that preserve their endpoints, widths,
and the pyro interlocks. An early 0.025 mm direct-route search found no 0.50 mm
escape from R9.1; the later validated repair uses blind vias and an In2.Cu link.
Resolving the remaining residual requires broader local rerouting or placement
changes, not power-width narrowing or via-in-pad.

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
- U1 VDD50USB and VDD33USB are both on `+3V3`, matching ST's regulator-off
  configuration in datasheet Table 24. Firmware must keep the internal USB
  regulator bypassed; VDD50USB must not be treated as a required 5 V rail in
  this configuration.
- **X1 is a 16 MHz HSE crystal** on U1 PH0/PH1 with C43/C44 load capacitors.
- The project PCB contains the validated integration, subsequent ground
  repairs, and coordinated C4 and U1.69 +3V3/GND reroutes, leaving **47
  unconnected items** without adding clearance, hole, edge, dangling, crossing,
  short, or starved-thermal violations.

### Flight high-speed review — corrections required before release

Read-only review and independent `pcbnew` geometry checks found these defects in
the integrated candidate. They are not additional DRC violations, and no
high-speed route edits have been applied:

- **Ground/decoupling first:** U6.4 GND, U1 VSS42/VSS50/VSS132/VSS138, U1
  VDD133/VDD139, C31.1, and C7.2 are among the measured opens. Close these
  before treating the affected interfaces as sound. The In1-zone/F.Cu-GND open is
  an island-level connectivity report, not evidence of a floating In1 plane: the
  saved In1 fill is one continuous 2,909.961 mm² polygon, and all 78 through GND
  vias have measured annular overlap with it. KiCad reports only the parent zone
  UUIDs and their shared (77.516, 45.000) anchor, not the exact F.Cu island.
  Independent collision checks confirmed physically isolated F.Cu islands,
  including those touching U1.80 and C7.2. Repair these with short local GND
  tracks/through vias in the authorized routing pass; do not alter In1 or add vias
  there indiscriminately.
- **Residual repair audit (2026-12-10):** an exact-shape, no-track island scan
  tested 465,649 via positions and found no compliant additive repair. A
  corrected short-route planner found zero legal direct GND escapes. Its first
  C41.2 candidate was rejected after refill DRC exposed shorting, crossing, and
  solder-mask violations caused by endpoint-only spatial indexing; it was never
  promoted. Bounded C33.1/U1.123 and U1.115/U1.116 searches also found no short
  legal +3V3 connection. A later coordinated C4 +3V3 relocation freed a
  1.768 mm C4.2–C3.2 GND link and closed one island without changing ordinary
  signal routing, footprints, zones, or the In1 plane. A subsequent U1.69 repair
  added four 0.20 mm F.Cu +3V3 tracks and three 0.20 mm F.Cu GND tracks, joining
  U1.69 to the R22.1 component while preserving C41.2/U1.70 and every prior
  pad-to-pad connection; total opens fell to 47. A final bounded U1.133 search
  tested direct, three-layer, and coordinated SWO/BOOT0/NRST/PWM restoration
  routes to the main C30.1-containing In2 +3V3 component. No legal fully restored
  bridge was found, so every incomplete intermediate was rejected. The other
  negative results require broader local rerouting, not another repetition of
  the same via grids.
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
- The PCB setup now matches its two-layer, 1.6 mm design: F.Cu/B.Cu with one
  1.51 mm FR4 core. This removes phantom inner-copper labels from the stackup
  metadata only; routing, placements, zones, connectivity, and clean DRC/parity
  are unchanged. It is not a vendor-specific impedance stackup and does not
  close the RF-signoff requirement above.

## Power board

- The pyro power stage, gate/source connections, and interlocks were corrected;
  fire commands use J25, and J24 remains the 0603-sized pyro-arm solder link.
- The squib outputs use the specified **2 A JST PH connectors**, and the board
  is arranged by power, servo, logic, buzzer, and pyro function.
- **The buzzer is on ribbon pin 46** (`GPIO_B`, on/off only, active buzzer), as
  recorded in `RIBBON_STANDARD.md` §3.4.
- The project PCB retains the validated `BATT_PROTECTED`, Q9 ground,
  coordinated R28/C11 ground, SW_B, and L2/+3V3_RAW repairs. The R28/C11 repair
  relocates a short EN33 branch to free a 0.745 mm, 0.30 mm R28 GND link and a
  0.50 mm through via. The SW_B repair connects U2.9 to L2.2 through one
  0.60/0.30 mm via, adds a Q6.2 GND stitch, and locally reroutes PYRO_SENSE2 and
  FB33 with their original endpoints and 0.25 mm widths. The +3V3_RAW repair
  moves only L2 from (48.5,21.5) to (48.5,21.175) mm without rotation, adds a
  0.60/0.30 mm through via at (49.475,23.55), two short 0.30 mm F.Cu approaches,
  and a 1.00 mm B.Cu link, joining U2.7/U2.8 to the main raw-3.3 V component.
  EN33, PYRO_SENSE2, and VAUX33 were locally restored with their original
  endpoints and widths; both original switching tracks remain unchanged and
  terminate inside the moved L2 pads. The C12 GND repair adds one 0.30 mm B.Cu
  track, 0.761577 mm long, from C12.2 to a 0.50/0.30 mm blind In1.Cu–B.Cu via
  at (48.425,24.45). It joins C12.2 to the 80-pad GND component without
  removing or modifying existing copper, moving footprints, changing zone
  definitions or the outline, adding via-in-pad contact, or adding an In1.Cu
  track. The lower BATT_PROTECTED repair adds 0.50 mm F.Cu escapes from R9.1 at
  (49.75,26.075) to (49.0,26.525) and from the Q8 island at (47.5,28.25) to
  (47.1,27.175), joined by a 2.008109 mm, 0.50 mm In2.Cu link. Two 0.50/0.30 mm
  blind F.Cu–In2.Cu vias join R9.1 to the 12-pad lower battery component; total
  added track length is 4.029758 mm, with no removed copper, footprint moves,
  or zone-definition changes. One open remains between R9.1 and the upper U2
  BATT_PROTECTED island. Fabrication outputs and vendor capability must
  explicitly support both blind spans, F.Cu–In2.Cu and In1.Cu–B.Cu, before
  release, and the remaining open must be resolved or explicitly accepted. The
  rejected coordinated GND candidate's 0.075 mm pyro clearance and its shifted
  variant's via-in-pad defect were not promoted.
- A coordinated battery experiment found that removing one PYRO_ARM_ON segment
  permits a 2.962 mm, 0.50 mm lower-battery path, but that path leaves no legal
  exact-endpoint restoration of the arm segment (4,791 reachable search nodes
  exhausted). No edit was saved. A later bounded B.Cu experiment tested Q8/U2
  through-via access with coordinated PYRO_ARM_MCU and VAUX33 restoration. The
  northern and southern access screens found 5/73 and 11/78 exact collisions;
  local 0.025 mm searches at six U2 sites naturally exhausted VAUX33 restoration
  after 1,512-1,581 expansions per site, with no legal merged plan. A separate
  alternate-source review tested R30.1's eastern F.Cu escape to U2 on 0.05 and
  0.025 mm grids; three naturally exhausted searches totaled 15,360 expansions
  with no path. No candidate or tracked PCB edit resulted from either search.
  Two later placement probes were also rejected in scratch. Rotating R9 from
  90° to 0° at (49.75,25.25), with local BATT_PROTECTED/EN33 restoration,
  produced 10 exact collisions including via-in-pad; refill DRC found 20
  violations (seven foreign-net shorts) and retained one open. Relocating R30
  to (52.75,19.35) at -90° and probing new F.Cu battery/arm corridors produced
  11 refill-DRC violations, including two SW_A/BATT_PROTECTED shorts, pyro
  crossings, 0.1358 mm clearance against the 0.1500 mm requirement, and a
  dangling battery via, with one open. Removing the original R30 branch also
  meant it no longer bridged U2 to the lower R9/Q8 battery component. Neither
  probe edited the tracked PCB. Fresh real-board refill DRC remains three
  reviewed library warnings and one BATT_PROTECTED open; fresh normalized XML
  parity remains zero errors across 255 schematic nodes and 275 board pad keys.
  These are bounded negative results, not proof that no route exists; any
  further repair requires a distinct topology review that preserves the pyro
  interlocks and switching loops.
- The four-layer setup now names In1.Cu and In2.Cu explicitly, matching the
  actual copper layer list and the flight board's stackup. This metadata-only
  correction leaves all routing, placements, zones, connectivity, and DRC
  results unchanged. Fabrication outputs and vendor capability must still
  explicitly support both blind spans, F.Cu–In2.Cu and In1.Cu–B.Cu.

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

1. Resolve or explicitly accept the flight board's 47 residual copper-island
   connections and the power board's remaining BATT_PROTECTED connection.
   Preserve power widths and the no-via-in-pad rule. The measured power-board
   blocker requires further coordinated rerouting around R9/U2 or validated
   local placement changes; do not conceal it with long switching-node detours.
   Confirm vendor support for both blind spans, F.Cu–In2.Cu and In1.Cu–B.Cu,
   before fabrication.
2. Correct the daughterboard's confirmed `GNSS_RF_IN` defect as a short F.Cu
   coplanar launch using the real manufacturer stackup and u-blox/Hirose
   guidance. Add a continuous reference, local GND fence/return vias, and keep
   digital aggressors out of the RF corridor. Do not alter J2's correct keepout.
3. Apply the verified USB, HSE, XSPI1, SPI1, and SPI4 corrections as a
   separately validated routing pass. Preserve the documented good F.Cu routes
   and reserved geometry, then regenerate DRC/ERC/parity reports and per-layer
   views before any manufacturing release.
