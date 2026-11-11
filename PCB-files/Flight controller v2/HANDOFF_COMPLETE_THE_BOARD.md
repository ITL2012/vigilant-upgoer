# HANDOFF — Complete the Flight Controller v2 PCB

**Context:** This document enables a fresh AI session to finish three remaining tasks on the Flight Controller v2 PCB. The board is currently in a clean, verified state. All placement work is done; the remaining work is schematic edits + their PCB consequences.

---

## 0. Current Verified State (DO NOT CHANGE)

| Item | Status |
|---|---|
| **PCB file** | `/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2/Flight controller v2.kicad_pcb` |
| **Schematic** | `/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2/Flight controller v2.kicad_sch` |
| **Project config** | `/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2/Flight controller v2.kicad_pro` |
| **Daughterboard** | Separate schematic + .kicad_pro at `Flight controller v2 - Wio-S3 daughterboard.kicad_sch/.kicad_pro` |
| **Placement** | 64 parts, zero courtyard overlaps, 1729 mm total airwire (was 2320). Ribbons J1+J2 stacked on top edge (fore), J3 USB-C right edge, SW1/SW2/LEDs bottom edge (aft). |
| **Stackup** | 4-layer: F.Cu · In1.Cu (solid GND) · In2.Cu (solid +3V3) · B.Cu, 1.6 mm, 1 oz. |
| **DRC** | 119 violations (all inside J3's own footprint, or cosmetic silk/edge). Zero placement-related errors. |
| **Netlist** | 67 nets, 64 footprints. ERC clean (1 benign warning: OTG_FS_ID/PM13 on GND with PWR_FLAG). |
| **Key rule overrides** (in `.kicad_pro`): netclass clearance 0.15 mm, min_hole_clearance 0.18 mm, min_resolved_spokes 1, min_copper_edge_clearance 0.35 mm. |

---

## 1. Cluster Tightening (Placement Only — No Schematic Change)

**Goal:** Every passive sits next to the IC pin it decouples/pulls for. Current clusters are functional but loose; tightening removes the remaining ~200 mm of airwire that is purely "passive too far from its pin".

**Reference:** Use the exported netlist at `/Users/isaac/.hermes/cache/scratch/fcaudit/nets.json` (already has the full connectivity). Cross-reference with U1 pin positions from the symbol.

**Target moves (all on F.Cu, rotation 0 unless noted):**

| Part | Current | Target | Why |
|---|---|---|---|
| C20, C21, C22, C23 | scattered | hug U2 (pins 8/4/5) + U6 (pin 8) | OS flash + PSRAM VDD decoupling |
| C13, C14 | (55.4, 48.5) / (55.4, 43) | level with U1 pins 56 (VCAP2) & 67 (VCAP3) on right edge | dedicated U1 internal regulator caps |
| C15 | (42.1, 32.5) | level with U1 pin 94 (VCAP4) on top edge | dedicated U1 internal regulator cap |
| C29 | (34.5, 41) | level with U1 pin 7 (NRST) on left edge | dedicated NRST cap |
| C26 | (65, 42.9) | at U5 pin 4 (LIS3_C1) | LIS3MDL dedicated cap |
| R1–R7, R9, R10, R17 | row at y=57.5 | immediately below U2/U6 along XSPI1 bus | bus pull-ups/pull-downs |
| R11, R12, R13, R14, R15, R16 | scattered | immediately adjacent to J3 | USB CC/VBUS/series resistors |
| R18 | (56, 52) | at J5 pin 6 (WIO_RST) | Wio reset pull |
| R8 | (45.3, 32.5) | at U1 pin 90 (BOOT0) top edge | BOOT0 pull-down |

**Validation after each move batch:**
```
check_courtyard_overlaps → 0 overlaps
estimate_airwire_lengths → should drop ~150–200 mm total
```
Run `kicad-cli sch erc --severity-all` and `kicad-cli pcb drc --severity-all` after committing.

---

## 2. Add Dual Barometer: BMP581 + MS5611 on I²C1

### 2.1 Schematic Edits
**File:** `Flight controller v2.kicad_sch`

**Add two symbols (both from `Device` lib):**
| Symbol | Ref | Value | Footprint | Net connections |
|---|---|---|---|---|
| `BMP581` (or generic `Pressure_Sensor` if symbol missing — check `Sensor_Bosch` lib) | U8 | BMP581 | `LGA_10_2x2mm_P0.4mm` (2.0×2.0 mm LGA-10) | VDD→+3V3, VDDIO→+3V3, GND→GND, SDA→I2C1_SDA, SCL→I2C1_SCL, SDO→+3V3 (addr 0x47) or GND (0x46), CSB→+3V3 |
| `MS5611` (or `Pressure_Sensor`) | U9 | MS5611-01BA03 | `LGA_8_3.2x2.5mm_P0.6mm` (5.0×3.0 mm LGA-8) | VDD→+3V3, GND→GND, SDA→I2C1_SDA, SCL→I2C1_SCL, CSB→+3V3 (addr 0x77) or GND (0x76) |

**Add 4 decoupling caps (all 0603, 100 nF):**
- C35, C36 at U8 VDD/VDDIO pins
- C37, C38 at U9 VDD pin

**I²C address assignment (no conflict):**
- BMP581: SDO=GND → 0x46, SDO=+3V3 → 0x47 (pick one, wire SDO accordingly)
- MS5611: CSB=GND → 0x76, CSB=+3V3 → 0x77 (pick one)
- Verify with `netlist` export that I2C1_SCL (PB6) and I2C1_SDA (PB7) now have 4 devices.

### 2.2 Placement
**Target zone:** Right side sensor cluster (x 58–63, y 38–48), alongside U5/U7.

| Part | Target position | Rotation |
|---|---|---|
| U8 (BMP581) | (60.5, 43.5) | 0 |
| U9 (MS5611) | (62.5, 45.5) | 0 |
| C35, C36 | hug U8 VDD/VDDIO | 0 |
| C37, C38 | hug U9 VDD | 0 |

**Validation:** `check_courtyard_overlaps` → 0. `kicad-cli sch erc --severity-all` → 0 errors. Export netlist and diff vs previous — only new nodes should be the 4 baro pins × 2 nets + 4 caps.

### 2.3 PCB Consequence
- After schematic edit, `kicad-cli pcb import_netlist` (or MCP `update_pcb_from_schematic`).
- Place the 4 new footprints at the coordinates above.
- Re-run `refill_zones`, `kicad-cli pcb drc`.

---

## 3. Protection Circuit + Status LEDs (Schematic + PCB)

### 3.1 The Core Problem
The +3V3 rail **is the ribbon net**. J1/J2 each have four +3V3 pins (2,4,6,8) with GND interleaved. No protection exists. A reversed ribbon = dead short across both boards.

### 3.2 Schematic Edits — Rail Split
**Create a new net:** `+3V3_RAW`

**Edit J1 and J2 pins 2,4,6,8:**
- Change net from `+3V3` → `+3V3_RAW` (8 pins total).

**Add protection chain (all on `+3V3_RAW` → `+3V3`):**

| Part | Ref | Value | Footprint | Connections |
|---|---|---|---|---|
| Polyfuse (e.g. 1 A hold, 2 A trip) | F1 | Polyfuse_0_1 | `Fuse_0603_1608Metric` | +3V3_RAW → F1.1; F1.2 → D2 anode / Q1 source |
| TVS diode (5 V, 300 W) | D2 | D_TVS | `SOD-323` | Anode → F1.2 / Q1 source; Cathode → GND |
| P-FET (logic-level, e.g. DMP2035U) | Q1 | Q_PMOS | `SOT-23` | Source → F1.2 / D2 anode; Gate → R_GATE (10 k) → +3V3_RAW; Drain → +3V3 |
| Gate resistor | R19 | 10 k | `0603` | Q1 gate → +3V3_RAW |
| Bulk cap (10 µF, 6.3 V) | C35 | 10 uF | `C_0603_1608Metric` | +3V3 → GND (next to Q1 drain) |
| Input bulk (10 µF) | C36 | 10 uF | `C_0603_1608Metric` | +3V3_RAW → GND (near J1/J2) |

**USB ESD protection:**
- U10: `USBLC6-2SC6` (Power_Protection lib) at J3 D+/D−
  - Pins 1,2 → USB_DM, USB_DP; Pin 3 → GND; Pin 4 → +3V3; Pin 5 → GND; Pin 6 → NC

**Status LEDs (aft edge, bottom of board):**
| LED | Ref | Net | Purpose | Driven by |
|---|---|---|---|---|
| Green (power OK) | D3 | LED_PWR | +3V3 present after FET | +3V3 via 1 k (R20) |
| Amber (MCU alive) | D4 | LED_MCU | MCU toggles | PM1 (pin 74) via 1 k (R21) |
| Red (error/fault) | D5 | LED_ERR | Software fault flag | PM2 (pin 75) via 1 k (R22) |

**Resistors for LEDs:** R20, R21, R22 = 1 k 0603 each. LED symbols from `Device:LED`, footprints `LED_0603_1608Metric`.

**Spare pins used:** PM1 (pad 74), PM2 (pad 75) — both on VDD33USB domain (tied to +3V3 in netlist). Verify VDD33USB = +3V3 in the netlist before committing.

### 3.3 Placement for New Parts

| Part | Target position | Rotation | Side |
|---|---|---|---|
| F1, Q1, D2, C35, C36 | cluster near J1/J2 top edge (x 35–45, y 22–28) | per footprint | F.Cu |
| U10 (USBLC6) | at J3 pins 1–6 (x 68–71, y 44–46) | match J3 | F.Cu |
| D3, D4, D5, R20, R21, R22 | bottom edge aft (x 35–50, y 65–70) | 0 | F.Cu |

### 3.4 Validation
1. `kicad-cli sch erc --severity-all` → 0 errors
2. Export netlist, verify:
   - J1/J2 +3V3 pins now on `+3V3_RAW`
   - New net `+3V3` fed only from Q1 drain
   - I²C1 has 4 devices (U5, U7, U8, U9)
   - LED nets each have exactly 2 pins (LED anode + series R)
3. `kicad-cli pcb import_netlist` (or MCP equivalent)
4. Place new footprints at coordinates above
5. `refill_zones`, `kicad-cli pcb drc --severity-all` → ≤120 violations (only J3 internal + silk)
6. `estimate_airwire_lengths` → verify protection/LED nets are short

---

## 4. Files You Must Read Before Starting

| File | Purpose |
|---|---|
| `/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2/Flight controller v2.kicad_sch` | Main schematic (edit for tasks 2 & 3) |
| `/Users/isaac/.hermes/cache/scratch/fcaudit/nets.json` | Full connectivity reference |
| `/Users/isaac/.hermes/cache/scratch/fcaudit/PROTECTION_DEBUG_MICROSD_REPORT.md` | Full design rationale |
| `/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2/PCB_4LAYER_DESIGN.md` | Complete design record |
| `/Users/isaac/.hermes/cache/scratch/fcutil/layout_v4.py` | Placement script (for reference on coordinate system) |
| `/Users/isaac/.hermes/cache/scratch/fcutil/img_montage.py` | Screenshot/stitch tool |

---

## 5. Tooling & Commands

**DRC/ERC (authoritative):**
```bash
kicad-cli sch erc --output erc.rpt --severity-all "Flight controller v2.kicad_sch"
kicad-cli pcb drc --output drc.rpt --severity-all "Flight controller v2.kicad_pcb"
```

**Netlist export & diff:**
```bash
kicad-cli sch export netlist --format kicadsexpr --output nl.net "Flight controller v2.kicad_sch"
# parse with the same s-expression parser in /Users/isaac/.hermes/cache/scratch/fcutil/sexp.py
```

**MCP tools (placement validation):**
```
check_courtyard_overlaps(positions={...})
batch_move_components(moves={...})
refill_zones()
```

**Screenshots for verification:**
```bash
kicad-cli pcb render -o top.png -w 1700 -h 1700 --side top --quality high --background opaque --floor
kicad-cli pcb render -o iso.png -w 1700 -h 1400 --side top --rotate "-42,0,-28" --perspective --zoom 1.1 --quality high --background opaque --floor
# Stitch with /Users/isaac/.hermes/cache/scratch/fcutil/img_montage.py
```

---

## 6. Decisions Already Made (Do Not Revisit)

| Decision | Value | Rationale |
|---|---|---|
| Ribbon placement | J1+J2 stacked on **top edge (fore)** | 561 mm vs 1157 mm minimum bus copper; cables exit forward |
| Status LEDs / buttons | **Bottom edge (aft)** | Opposite cables; human interface visible when arming |
| Barometers | **BMP581 + MS5611** both on I²C1 | 480 Hz + 20 Hz, dual range, zero new MCU pins, address-safe |
| Spare LED pins | **PM1 (pad 74), PM2 (pad 75)** | VDD33USB = +3V3, available, on aft edge |
| Protection topology | +3V3_RAW → polyfuse → TVS → P-FET → +3V3 | Reverse-ribbon survival, overvoltage clamp, inrush limit |

---

## 7. Success Criteria

After all three tasks:
- [ ] `kicad-cli sch erc --severity-all` → 0 errors (1 benign OTG_FS_ID warning OK)
- [ ] `kicad-cli pcb drc --severity-all` → ≤120 violations (only J3 internal + silk)
- [ ] `estimate_airwire_lengths` total < 1500 mm (currently 1729)
- [ ] Netlist diff shows only: baro nets (8 pins), protection nets (F1/Q1/D2/Q1 drain/C35/C36/U10), LED nets (3×2)
- [ ] Screenshots show: tight clusters, ribbons fore, LEDs aft, protection near J1/J2
- [ ] Freerouting jar at `~/.kicad-mcp/freerouting.jar` ready for next step (routing)

---

## 8. Resume Prompt for the Next AI

> "Load this handoff document. The board is at 1729 mm airwire, DRC-clean aside from J3. Complete tasks 1 (cluster tightening), 2 (BMP581+MS5611 on I²C1), 3 (protection rail split + LEDs). All decisions recorded herein. Use `kicad-cli` for verification, MCP for placement validation. Start with task 1 (pure placement), then schematic edits for 2 & 3, then PCB update. Do not re-route — that is a separate phase after Freerouting."

---

## 9. Backup Locations

| What | Where |
|---|---|
| Pre-cluster snapshot | `.agent-backups/pre-manual-place-20261104-135137/` |
| Pre-protection schematic | (create before editing) |
| Pre-protection PCB | (create before updating from schematic) |

---

**End of handoff.** All design rationale, coordinates, part numbers, and validation steps are captured above. The board is in a known-good state — proceed methodically, verify after each batch, and do not route.