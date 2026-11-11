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
circle with three flats, 65.07 x 58.84 mm, with the centre at (33.025,
29.419) relative to its lower-left corner. It is copied as
`(start)/(mid)/(end)` arcs - do not rebuild it from a rectangle.

The four mounting holes are the main board's 40 x 40 mm pattern:

    (13.03, 9.42)   (53.02, 9.42)
    (13.03, 49.42)  (53.02, 49.42)

They are `MountingHole_2.7mm_M2.5_Pad` - **plated and on GND**, so a
metal standoff is also a ground path between the boards.

The main board's J1 and J2 are the same 50-pin FFC **wired in parallel** -
every net on J1 is the same net on the same pin of J2 - so a daughterboard
plugs into either.

---

## Where each board stands

| board | schematic | PCB | notes |
|---|---|---|---|
| **Flight controller v2** | 0 errors, 1 warning (benign, see `AUDIT_2026-11-11.md` §3.1) | 0 error-class violations | **not routed** (0 track segments); no on-board 3.3 V regulator. Mounting holes, footprint strings and F1 fixed. Audit + fixes: `Flight controller v2/AUDIT_2026-11-11.md` |
| **Daughterboard GPS + Wio-S3** | **0 errors, 0 warnings** ✓ (was 42 / 15) | 0 error-class violations | **not routed**; netlist verified pin-by-pin. Fixes + open findings: `Daughterboard GPS + Wio-S3/REVIEW_2026-11-11.md` |
| **Power board v4** | **0 errors, 0 warnings** ✓ (v4 is BUILT as `Power board v4.kicad_sch`; the old v2 is kept) | 0 error-class violations | **not routed**; PCB is still the v2 and must be brought to v4. 37/37 nets + J7 50/50 verified. Spec: `Power board servo + buzzer/V4_BUILD_SPEC.md` |

**Resume from `WORKPLAN.md`** — it carries the verified mechanical standard, the authoritative
50-pin ribbon map, the four decisions taken, and the ordered next steps.

"Error-class violations" means shorting, clearance, courtyard, edge
clearance and outline errors - not silkscreen warnings, and not the
unrouted ratsnest, which is yours to route.

---

## Known bugs, by board

### Flight controller v2

1. **There is no 3.3 V regulator on it.** Its parts are the MCU, the
   PSRAM, two flash chips, four sensors, the USB ESD array and one P-FET.
   The STM32H7R3Z8T6's own footprint is correct (LQFP-144 20x20 mm - I
   had thought it wrong; Digi-Key confirms the Z8T6 is a 144-LQFP ✓), and
   all 144 of the symbol's pins match the footprint's pads ✓. But the
   logic rail has to come from somewhere: either give it its own buck
   (a TPS54302, $0.26) or carry 3.3 V over the ribbon.
2. **One courtyard overlap** remains: SW1's courtyard against H2's. Moving
   SW1 about 2 mm clears it; every spot I tried put it on something else.
3. One dangling via and one isolated copper fill.
4. The value and datasheet on U1 now say STM32H7R3Z8T6 ✓ (they said
   STM32H7R3V8Tx, the LQFP-100 part).

### Daughterboard GPS + Wio-S3

1. **42 ERC errors**: 19 pins unconnected, 22 nets undriven, 14 isolated
   labels. The cause is that the net labels sit beside their pins rather
   than on them - the MCP's label placement is not reliable. The fix is to
   rewrite the labels from the board's nets, which the script
   `reattach_labels.py` does; it made things worse when I ran it, because
   the board's nets carry different names than the schematic expects.
2. The PCB is clean and laid out on the main board's outline ✓, with the
   FFC at the bottom on the centre line ✓ and the 40 x 40 mm holes ✓.

### Power board

1. The schematic and PCB are the **v2**, which has four real defects,
   all listed in `Power board servo + buzzer/DESIGN.md` section 6:
   - the AP2112K LDO on the 3.3 V rail (it dissipates (Vin-3.3) x I - if
     it feeds the flight controller at 500 mA and 6 V in that is 1.4 W in
     an SOT-23-5)
   - the TPS63060 is a 2 A part for eight servos
   - R7 is one 4.7 k strap **across** I2C_SDA and I2C_SCL - the bus is
     shorted and has no pull-ups
   - J7's pin map puts servo signals on pins 2-5, which are +3V3_RAW on
     the main board - a dead short on the battery rail
   - plus a 100 uF capacitor in a 0603 and a 10 V TVS on a 2S pack
2. **The TPS63070's symbol and footprint are not in KiCad** - both are in
   Ultra Librarian (the link is in the power board's DESIGN.md).

---

## The 3.3 V power budget

Computed from the datasheets, for the whole stack:

| item | typ | max |
|---|---|---|
| STM32H7R3Z8T6 at 600 MHz, cache on | 320 mA | 550 mA |
| APS6404L-3SQN PSRAM at 133 MHz | 30 mA | 40 mA |
| 2 x W25Q128JVSIQ flash, reading | 30 mA | 40 mA |
| LSM6DS3 + LIS3MDL + BMP581 + LPS22HH | 1.8 mA | 1.8 mA |
| WS2812B at full white + 3 discrete LEDs | 26 mA | 66 mA |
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
and 2, with the sourcing in `Power board servo + buzzer/SOURCING.md`.

---

## Things to know before you edit anything

- **The MCP's `add_schematic_component` leaves schematics KiCad will not
  load.** It worked for some edits and not others. The symptom is
  "Failed to load schematic" from kicad-cli while the MCP still reads the
  file. Write the symbols and the instances into the file directly
  instead - `add_tps63070.py` and `write_labels.py` show the format, and
  `sch_tree.py` / `clearance.py` parse the files.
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

---

## The order I'd do the work in

1. Pull the TPS63070's symbol and footprint from Ultra Librarian, then
   build the power board's v4 schematic from `DESIGN.md` section 4.
2. Decide the two open questions in that document: 6 V or 8.4 V servos,
   and where the flight controller's 3.3 V comes from.
3. Fix the daughterboard's schematic labels (`reattach_labels.py`, once
   its net names are reconciled).
4. Route everything - 256 + 99 + 89 unrouted items.
5. Move SW1 2 mm on the main board to clear H2's courtyard.
