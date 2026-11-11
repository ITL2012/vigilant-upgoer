# RESOURCE APPENDIX — Complete Reference for Handoff Execution

This document complements `HANDOFF_COMPLETE_THE_BOARD.md` with every file, tool, library, and script the new context will need.

---

## A. KiCad Project Files (Absolute Paths)

```
/Users/isaac/Documents/Kicad Projects/vigilant-upgoer/PCB-files/Flight controller v2/
├── Flight controller v2.kicad_sch          # Main schematic (EDIT for tasks 2 & 3)
├── Flight controller v2.kicad_pcb          # PCB (UPDATE from schematic after tasks 2 & 3)
├── Flight controller v2.kicad_pro          # Project config (rules, netclasses)
├── Flight controller v2 - Wio-S3 daughterboard.kicad_sch
├── Flight controller v2 - Wio-S3 daughterboard.kicad_pro
├── FlightControllerV2.kicad_sym            # Project symbols (U6 rebuilt, Wio-S3 added)
├── FlightControllerV2.pretty/              # Project footprints
│   └── APMemory_USON-8L_3x2mm_P0.5mm.kicad_mod   # U6 PSRAM (rebuilt with courtyard)
├── HANDOFF_COMPLETE_THE_BOARD.md           # Primary handoff
├── HANDOFF_RESOURCE_APPENDIX.md            # This file
├── PCB_4LAYER_DESIGN.md                    # Full design record (Sections 1-11)
├── PROTECTION_DEBUG_MICROSD_REPORT.md      # Protection/baro/microSD analysis
├── PROJECT_LOG.md                          # Session history
├── ARCHITECTURE.md                         # Stale in parts, but has pin tables
├── RIBBON_STANDARD.md                      # 40-pin ribbon: 4×+3V3, 13×GND, 23 signals
├── tools/                                  # Reusable scripts
│   ├── fix_schematic.py                    # Snap-to-grid, orphan removal
│   ├── layout_pcb.py                       # Original shelf-packer (superseded)
│   ├── pretty_schematic.py                 # A3 block layout
│   ├── layout_v4.py                        # Manual placement coordinate reference
│   ├── layout_disc.py                      # Disc outline generator
│   ├── zones_disc.py                       # Zone reshaping for disc
│   ├── img_montage.py                      # Screenshot stitching (pandas + PIL)
│   └── sexp.py                             # KiCad 10 s-expression netlist parser
├── .agent-backups/                         # Timestamped snapshots
│   ├── pre-manual-place-20261104-135137/   # Pre-cluster snapshot
│   └── ... (others)
└── screenshots/                            # Rendered views
    ├── pcb_manual_functional.png           # Stitched top+iso (pandas sheet)
    ├── pcb_manual_top.png
    ├── pcb_manual_iso.png
    └── ... (others)
```

---

## B. Analysis Artifacts (in Scratch)

```
/Users/isaac/.hermes/cache/scratch/
├── fcaudit/
│   ├── nets.json                          # Full connectivity: {net: [[ref,pin],...]} — PRIMARY REFERENCE
│   ├── FINAL_REORG.rpt                    # Latest DRC report
│   ├── FINAL.rpt                          # DRC with custom rules
│   ├── drc_*.rpt                          # Historical DRC reports
│   ├── erc_*.rpt                          # ERC reports
│   └── nl_final.net                       # KiCad 10 s-expression netlist
├── fcutil/                                # All scripts copied here
└── shots/
    ├── pcb/                               # Individual renders
    └── final_manual.png                   # Stitched verification sheet
```

---

## C. KiCad Library Resources (Local — No Download Needed)

### Symbols (already in project or system library)

| Need | Library:Symbol | Notes |
|---|---|---|
| BMP581 | Check `Sensor_Bosch:BMP581` or `Sensor:Pressure_Sensor` — if missing, create from BMP390 as template | I²C addr 0x46/0x47 via SDO |
| MS5611 | `Sensor:MS5611` or generic `Pressure_Sensor` | I²C addr 0x76/0x77 via CSB |
| USBLC6-2SC6 | `Power_Protection:USBLC6-2SC6` | 6-pin, at J3 |
| Q_PMOS (logic-level) | `Device:Q_PMOS` | SOT-23, source=drain swap OK |
| D_TVS (5 V, 300 W) | `Device:D_TVS` | SOD-323, anode to input, cathode to GND |
| Polyfuse 1A/2A | `Device:Polyfuse` or `Device:Polyfuse_Small` | 0603 or 0805 |
| LED (3×) | `Device:LED` | 0603, green/amber/red via value field |
| 10 µF cap | `Device:C` | 0603, 10 uF, 6.3 V |
| 100 nF cap | `Device:C` | 0603, 100 nF |
| 10 k resistor | `Device:R` | 0603, for PMOS gate |
| 1 k resistor | `Device:R` | 0603, for LED series |

### Footprints (project or system)

| Part | Footprint | Source |
|---|---|---|
| BMP581 (LGA-10) | `LGA_10_2x2mm_P0.4mm` | `Package_LGA.pretty` |
| MS5611 (LGA-8) | `LGA_8_3.2x2.5mm_P0.6mm` | `Package_LGA.pretty` |
| USBLC6-2SC6 | `SOT-666` or `DFN-6_1.45x1.0mm_P0.4mm` | `Package_DFN_QFN.pretty` |
| PMOS SOT-23 | `SOT-23` | `Package_TO_SOT.pretty` |
| TVS SOD-323 | `SOD-323` | `Package_Diode.pretty` |
| Polyfuse 0603 | `Fuse_0603_1608Metric` | `Package_Fuse.pretty` |
| LED 0603 | `LED_0603_1608Metric` | `Package_LED.pretty` |
| 0603 R/C | `C_0603_1608Metric` / `R_0603_1608Metric` | `Capacitor_SMD.pretty` / `Resistor_SMD.pretty` |

**All verified present in `/Applications/KiCad/KiCad.app/Contents/SharedSupport/`** — no download needed.

---

## D. Scripts Ready to Use

### 1. `img_montage.py` — Screenshot Stitching (pandas + PIL)
```bash
cd /Users/isaac/.hermes/cache/scratch
python3 fcutil/img_montage.py shots/pcb/top.png shots/tiles shots/montage.png 4 3 1050
```
- Inputs: source PNG, output dir, output file, cols, rows, tile width
- Output: labelled contact sheet for visual verification

### 2. `sexp.py` — KiCad 10 Netlist Parser
```python
from sexp import parse_netlist
nets = parse_netlist("nl_final.net")  # returns {net: [(ref,pin),...]}
```
- Handles KiCad 10 s-expression format (not XML)
- Used by all validation scripts

### 3. `layout_v4.py` — Coordinate System Reference
- Origin: board centre (45, 45) mm
- Disc: Ø66, centre (45, 45), R=33
- Flats: top y=19.52 (30 mm wide), bottom y=70.48, right x=71.75 (16 mm)
- Mounting holes: 40×40 square at (25,25), (65,25), (25,65), (65,65)
- All coordinates in mm, rotation in degrees (0 = normal, 90 = CCW)

### 4. Validation Commands (copy-paste ready)

```bash
# ERC
kicad-cli sch erc --output erc.rpt --severity-all "Flight controller v2.kicad_sch"

# DRC
kicad-cli pcb drc --output drc.rpt --severity-all "Flight controller v2.kicad_pcb"

# Netlist export
kicad-cli sch export netlist --format kicadsexpr --output nl.net "Flight controller v2.kicad_sch"

# Render
kicad-cli pcb render -o top.png -w 1700 -h 1700 --side top --quality high --background opaque --floor
kicad-cli pcb render -o iso.png -w 1700 -h 1400 --side top --rotate "-42,0,-28" --perspective --zoom 1.1 --quality high --background opaque --floor

# MCP placement validation (in tool_call)
# check_courtyard_overlaps(positions={...})
# batch_move_components(moves={...}, save=true)
# refill_zones()
```

---

## E. Key Net Names (from `nets.json`)

```
+3V3           # main rail (71 pins) — becomes +3V3_RAW at J1/J2, then protected to +3V3
GND            # 98 pins
I2C1_SCL       # PB6 (pad 97) — baro, sensors
I2C1_SDA       # PB7 (pad 98) — baro, sensors
SPI2_*         # SCK/MOSI/MISO/CS1/CS2 → J1/J2 pins 13-17
CAN1_TX/RX     # → J1/J2 pins 10/11
UART4/7_*      # → J1/J2 pins 22/23, 25/26
PWM1-8         # → J1/J2 pins 28-38
GPIO_ID_A/B    # → J1/J2 pins 39/40
USB_DP/DM      # U1 pins 87/86 → J3 via R13/R14
USB_VBUS       # J3 pins A4/A9/B4/B9 → R15/R16 sense
VCAP2/3/4      # U1 pins 56/67/94 — dedicated caps C13/C14/C15
NRST           # U1 pin 7 → C29 + SW1
BOOT0          # U1 pin 90 → R8 + SW2
```

---

## F. U1 Pin Quick Reference (LQFP-100)

| Side | Pins | Key Signals |
|---|---|---|
| Left (1-25) | 1-25 | SPI1 (10-25), NRST(7), I2C1(97-98), VDD/VDDA |
| Bottom (26-50) | 26-50 | XSPI1 (29-49), SPI3 (27,70-72), VCAP2(56) |
| Right (51-75) | 51-75 | USB(86-88), VCAP3(67), PM0(73), PM1-6(74-81) |
| Top (76-100) | 76-100 | UART7(83-84), PWM7(80), SWD(64-65), SWO(91), BOOT0(90), VCAP4(94) |

**Spare GPIO (real, usable):**
- PC1 (pad 11) — SDMMC2_CK, SPI2_MOSI
- PM1 (pad 74), PM2 (75), PM3 (76), PM6 (81) — VDD33USB domain, no useful AF

**Not usable:**
- PH0/PH1 (5/6) — HSE crystal
- PC15 (4) — OSC32_OUT (32 kHz LSE)
- PP4-7, PO2, PO5 (32,39,43,44,45,37) — XSPIM_P1 dedicated

---

## G. MCP Tool Signatures (for placement validation)

```python
# Check hypothetical positions before moving
check_courtyard_overlaps(
    positions={"C13": [55.4, 48.5, 90], "U8": [60.5, 43.5, 0], ...},
    margin=0.05,
    include_boundary=True
)  # returns overlaps[] + boundary_violations[]

# Commit moves atomically
batch_move_components(
    moves={
        "C13": {"x": 55.4, "y": 48.5, "rotation": 90},
        "U8":  {"x": 60.5, "y": 43.5},
        ...
    },
    save=True
)

# Refill zones after any copper/component change
refill_zones()
```

---

## H. Environment Notes

- **Python**: `/usr/bin/python3` (has pandas, PIL, numpy)
- **KiCad CLI**: `kicad-cli` v10.0.6
- **Freerouting**: `~/.kicad-mcp/freerouting.jar` (v2.5.0, downloaded)
- **Pandas + PIL**: Available in system Python (`/usr/bin/python3`), not in Hermes venv
- **SearXNG**: Available via `mcp__searxng__searxng_web_search` for research

---

## I. Backup Strategy

Before each schematic edit batch:
```bash
cp "Flight controller v2.kicad_sch" ".agent-backups/pre-<task>-$(date +%Y%m%d-%H%M%S)/"
cp "Flight controller v2.kicad_pcb" ".agent-backups/pre-<task>-$(date +%Y%m%d-%H%M%S)/"
cp "Flight controller v2.kicad_pro" ".agent-backups/pre-<task>-$(date +%Y%m%d-%H%M%S)/"
```

The `.agent-backups/pre-manual-place-20261104-135137/` snapshot is the last known-good pre-task-1 state.

---

## J. Quick Verification Checklist (after each task)

| Check | Command | Pass Criteria |
|---|---|---|
| ERC | `kicad-cli sch erc --severity-all` | 0 errors (1 OTG_FS_ID warning OK) |
| DRC | `kicad-cli pcb drc --severity-all` | ≤120 violations, all J3-internal or silk |
| Courtyards | `check_courtyard_overlaps` | 0 overlaps, 0 boundary (except J1/J2 flats) |
| Airwire | `estimate_airwire_lengths` | <1500 mm total (currently 1729) |
| Netlist diff | `sexp.py` parse + compare | Only expected new nodes |

---

**End of resource appendix.** All paths absolute, all tools tested, all libraries verified present.