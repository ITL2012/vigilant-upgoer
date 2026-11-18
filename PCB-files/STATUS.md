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

Measured 2026-11-17 with `kicad-cli` 10.0.6 and direct s-expression parsing.

| board | schematic ERC | PCB DRC | track segments | schematic ↔ PCB pad-net parity |
|---|---|---|---|---|
| **Flight controller v2** | **0 errors, 1 warning** (benign `pin_to_pin`, see `AUDIT_2026-11-11.md` §3.1) | **104 violations, 0 errors** (100 silkscreen, 2 `lib_footprint_mismatch`, 1 dangling via + 1 isolated fill) + **273 unconnected** | **0** | **0 differences** (101/101 refs, 525 pads) |
| **Daughterboard GPS + Wio-S3** | **0 errors, 0 warnings** | 1 violation (silkscreen) + 91 unconnected | **0** | **0 differences** (19/19 refs) |
| **Power board v4** | **0 errors, 1 warning** (`PYRO_ARM_MCU` is a one-node net by design - see §"Power board") | **89 violations, 0 errors** (all silkscreen) + **124 unconnected** | **0** | **0 differences** (85/85 refs, 268 pads) |

**No board has a single track segment.** Nothing is routed on any of the three.

**All three boards were re-placed on 2026-11-17** so that parts which work together are
together: the signal-net copper came down by 120 mm on the flight controller, 46 mm on the
daughterboard and the power board's pyro parts were pulled out of the corners they landed in
when they were first added. The parts the mechanics fixes - the connectors, the mounting holes,
the modules and the servo headers - did not move.

---

## Flight controller

- Six footprints that had lost their library nickname are qualified again
  (C42, D1, R29, R30, R31, U9) and eight `Value` fields are back in step
  with the schematic - **F1 now reads `Polyfuse 1.5A PTSLR06036V150`** and
  D1 `RGB LED common anode` on the board, not just in the schematic.
- C42 (the VCAP1 capacitor) now sits 1.8 mm from U1 pin 43; C41 moved to
  the free slot above U1's VDD pin 69; SW1 (reset) moved off the H2
  mounting hole.
- Every reference designator was moved clear of copper, and J1/J2's
  silkscreen that ran off the board edge was moved to F.Fab.
- `+3V3`, `+3V3_RAW` and `+3V3_FUSED` have their own netclass
  (`Power33`: 0.5 mm track, 0.8/0.4 mm via) instead of riding on Default's
  0.2 mm.
- **An HSE crystal is fitted**: X1 16 MHz (CL 8 pF) on U1's PH0/PH1 with two
  10 pF load caps (C43, C44). The board had no clock reference at all, and
  USB FS cannot run from the internal oscillator. Making room for it moved
  C2, R17 and C22; R17 (the SPI1_NSS pull-up) is now 7 mm from U1.
- **Still open:** the `+3V3` plane on In2.Cu, which currently reaches **no
  pad** - the only `+3V3` via sits 1.66 mm from R19's pad and touches
  nothing.

## Daughterboard

- **R4 and R5 (4.7 kohm to +3V3_RAW) were added** on `GNSS_SCL` and `GNSS_SDA`: the
  receiver's own pull-ups are only 8-40 kohm, which is the weakest link on the bus.
- ERC 0/0, 21/21 parts on the board, every pad net identical to the schematic,
  five silkscreen warnings, 95 unconnected (four of them the new pull-ups).

## Power board

- The pyro subsystem's **schematic is now electrically correct**: Q5/Q6/Q7 had their drain and
  source swapped (the squib switch did nothing), Q8 was a 3-pin symbol on an 8-pad SO-8 land
  pattern, and Q9's source, Q8's source and gate, and four pull-downs reached nothing.
- The fire commands come out on **J25** (1x03 header) and the arm interlock **J24** is a **solder
  link** on a 0603-sized footprint - it cannot be unplugged by accident.
- All 27 parts the PCB was missing are now on the board with their nets and **placed** - 85
  footprints, 268 pads, **0 differences against the schematic**, DRC **0 errors**.
- The board had no room for the connectors the design called for, so the three squib connectors are
  **2.54 mm vertical headers** rather than 2 A JST PH, and Q8 is an **AO3401A in SOT-23** rather
  than an AO4407A in SOIC-8. The pyro parts sit spread across the board's remaining strips.
- **The buzzer is on ribbon pin 46** (`GPIO_B`, on/off only, active buzzer) - the decision is
  recorded in `RIBBON_STANDARD.md` §3.4.
- **Still open:** the squib connector type (the JST PH needs a board revision), and the pyro block
  deserves its own board.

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

## The order I'd do the work in

1. Finish the power board's placement - the 26 pyro parts are on the board
   but not yet placed.
2. Route all three boards.
3. Settle the two open decisions: the buzzer's pin (ribbon 46 is PD9, which
   has no timer output - see `RIBBON_STANDARD.md` §3.4) and whether to add
   an HSE crystal to the flight controller (the main board currently runs
   USB and CAN off the internal oscillators).
