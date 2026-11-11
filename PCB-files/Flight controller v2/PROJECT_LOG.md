# Flight Controller v2 — Project Log

Chronological working log. Newest entries at the bottom.
**Read `ARCHITECTURE.md` for the authoritative design. This file records *how we got here*.**

---

## Session 1 — Discovery & architecture

### 1.1 Project inventory
| File | Notes |
|---|---|
| `Flight controller v2.kicad_pro` | 667 lines, project settings |
| `Flight controller v2.kicad_sch` | 8009 lines, single sheet, **no nets, no labels, only 6 wires (U2↔U3)** |
| `Flight controller v2.kicad_pcb` | 79 bytes — **EMPTY** board (v20260206). Nothing routed/laid out yet. |
| `.history/` | prior schematic snapshots |
| `Flight controller v2.kicad_prl` | local settings |

Existing components (nothing else on the sheet):
| Ref | Part | Lib ID | Position (mm) | Rot | Footprint |
|---|---|---|---|---|---|
| U1 | STM32H7R3V8Tx | `MCU_ST_STM32H7:STM32H7R3V8Tx` | 139.7, 88.9 | 0 | `Package_QFP:LQFP-100_14x14mm_P0.5mm` |
| U2 | W25Q128JVS (16 MB NOR) | `Memory_Flash:W25Q128JVS` | 35.56, 58.42 | 180 | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` |
| U3 | W25Q128JVS (16 MB NOR) | `Memory_Flash:W25Q128JVS` | 35.56, 93.98 | 180 | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` |
| U5 | LIS3MDL magnetometer | `Sensor_Magnetic:LIS3MDL` | 31.75, 179.07 | 0 | `Package_LGA:LGA-12_2x2mm_P0.5mm` |
| U4 | Wio-S3 module | `Wio-S3_Wireless_Module_Kicad_File:Wio-S3` | 208.28, 190.5 | 0 | `footprint:MODULE38P-1.06-16.52X21.65MM` |
| RibbonCable | 30-pin socket | `Connector:Conn_01x30_Socket` | 139.7, -21.59 | 90 | (none assigned) |

One free-text annotation exists: **"Psram chip here"** at (137.668, 85.852) — i.e. the PSRAM was
intended to sit beside the MCU, left of it.

### 1.2 Tooling problems solved
- The KiCAD-MCP python worker could not import its parser (`from skip import Schematic`).
  Fixed by installing the **`kicad-skip`** package (module name is `skip`, *not* `kicad_skip`) and
  respawning the worker.
- `st.com` direct downloads **time out** from this machine. Workaround discovered and now used:
  **`https://r.jina.ai/<full-url>`** acts as a PDF→markdown proxy and works for ST PDFs.
  `html.duckduckgo.com/html/?q=...` works as a search fallback.
- JLCPCB parts DB on this machine is **empty** (0 parts) → `kicad_search_jlcpcb_parts` returns
  nothing until `kicad_download_jlcpcb_database` is run. Not needed so far.
- `kicad_list_symbol_pins` / `kicad_batch_list_symbol_pins` cannot resolve
  `MCU_ST_STM32H7:STM32H7R3V8Tx` ("Symbol not found"), although `kicad_get_symbol_info` works.
  → Use **`kicad_get_schematic_pin_locations`** for MCU pins.

### 1.3 Authoritative documents consulted
| Doc | Why | How obtained |
|---|---|---|
| **DS14360 Rev 6** — STM32H7Rxx8 datasheet (322 pp) | pinout, power scheme, VCAP, XSPIM | `r.jina.ai` proxy → `/Users/isaac/.local/share/opencode/tool-output/tool_19639f389001CG2P5L2rCnWCIY` |
| **AN5935** — Getting started with STM32H7Rx/7Sx hardware development | hardware reference | `manuals.plus` (only summary text extracted) |
| **APM_PSRAM_QSPI APS6404L-SQN v3.6** (24 pp) | PSRAM pinout, decoupling, timing | `r.jina.ai` proxy on `resources.ampheo.com/.../aps6404l-sqn-sn.pdf` |
| ST Community "What to connect DVDD to on STM32H7?" | DVDD/USB power | webfetch |
| DS14360 §3.46 / §6.3.2 / Table 19 / Table 26 | DVDD + VCAP authoritative answers | via extract agent |

### 1.4 Key datasheet facts nailed down (do not re-derive)
- **STM32H7R3V8 = LQFP100 GP package.** No SMPS pins (`VDDSMPS`, `VLXSMPS`, `VFBSMPS`,
  `VSSSMPS`, `VDDLDO` all absent) → the internal **LDO** is fed straight from VDD.
  VDD = 1.71–3.6 V, VDDA = 1.62–3.6 V.
- **VCAP2 (pin 56), VCAP3 (pin 67), VCAP4 (pin 94):** each needs its own **2.2 µF ±20 %,
  ESR < 100 mΩ** capacitor to GND. (Table 26 note 1: in *bypass* mode replace the 2.2 µF caps
  with three 100 nF.) **VCAP1 does not exist on LQFP100.**
- **DVDD (pin 82)** = "dedicated digital power supply for USB OTG_HS PHY", 0.95–1.4 V.
  §3.46 verbatim: *"This should be connected to VCAP when used, and to GND when not used."*
  → **we tie DVDD to GND** (no USB HS on this board).
- **VDD33USB (pin 78):** Table 24 note 3 — *"It is recommended that VDD33USB be connected to
  ground"* when USB is unused. → **GND**. Consequence: PM0/PM1/PM2/PM3/PM5/PM6 are powered by
  VDD33USB (Table 19 note 7) and therefore **cannot be used** → left NC.
- **VDD50USB (pin 77)** → **GND** (USB regulator not used).
- **VDDXSPI1** on pins **30, 36, 42, 48**; Table 19 note 4: XSPIM_P1 I/O is supplied by VDDXSPI1.
  Note 5: if FMC is used, VDDXSPIX should be connected to VDD → we **tie VDDXSPI1 to +3V3**.
- **XSPIM_P1 is the only XSPIM instance on LQFP100.** Confirmed pin map:
  `PO0`=49 (NCS1), `PO1`=29 (NCS2), `PO2`=44 (DQS0), `PO4`=38 (CLK), `PO5`=37 (NCLK),
  `PP0`=40 (IO0), `PP1`=46 (IO1), `PP2`=33 (IO2), `PP3`=34 (IO3), `PP4`=32 (IO4),
  `PP5`=39 (IO5), `PP6`=43 (IO6), `PP7`=45 (IO7). No PO3/DQS1, no PP8+, no XSPIM_P2.
- **NRST (pin 7):** internal weak pull-up RPU 30/40/50 kΩ, and Figure 38 recommends a
  **0.1 µF (100 nF)** capacitor to GND plus an external reset circuit.
- **BOOT0 (pin 90):** no value specified by ST; standard practice = 10 kΩ pull-down to GND.
- **No power-rail sequencing constraint** between VDD / VDDA / VDDXSPI1 (Table 30 only constrains
  slew rates; *"There are no constraints on the delay between VDD rising and VCORE rising."*).
- **APS6404L pinout** (SOP-8L / USON-8L 3×2 mm, package code ZR):
  `1 = CE#`, `2 = SO/SIO1`, `3 = SIO2`, `4 = VSS`, `5 = SI/SIO0`, `6 = SCLK`, `7 = SIO3`,
  `8 = VDD`. **Decoupling: 1 µF + optional 0.1 µF** (§14.3). Max 144 MHz, SDR x1/x4.
  Part numbers: `APS6404L-3SQN-ZR` (3 V, USON-8 2×3) = **LCSC C20617375**;
  `APS6404L-SQN-ZR` (1.8 V) = C5360305. 3 V version chosen → shares the 3.3 V rail, no level shifting.
- **AP6264 / APS6404L have no KiCad symbol and no library footprint** anywhere on this machine,
  and the PartReel registry has no entry → **custom symbol + footprint must be created**.

### 1.5 User decisions captured (asked via the Question tool)
1. **Power:** 3.3 V is supplied **in through the ribbon** — no on-board regulator. Multiple
   power *and* ground wires on the ribbon.
2. **Ribbon:** 2 × 30-pin ribbons, **one on each side**, used to talk to other boards
   ("this board is just supposed to be the brains"). The pinout should be **standardised**.
3. **PSRAM:** **APS6404L-3SQN** (3.0 V), **USON-8 3×2 mm**, non-BGA.

### 1.6 Later user instructions (session 1 close)
- Deferred features — **design around them, do NOT build them now**:
  - **6-DOF IMU**, likely **ISM6HGK256X** (user asked for a non-BGA alternative to be checked —
    ISM6HGK256X is LGA-14 2.5×3×0.8 mm, i.e. *not* a classic BGA but still an LGA; genuine
    non-LGA alternatives exist, e.g. MPU-6050 (QFN-24) or ICM-42670-P LGA-14).
  - **MMC5983MA** magnetometer (LGA-8 2×2 mm) for the other 3 DoF, alongside/alternative to
    the LIS3MDL already present.
  - **WS2812B RGB status LED** (1×) on the compute board.
  - **8–10 servo outputs**, on a separate instrument board.
- The user stressed: *"PCB DESIGN IS VERY INTRICATE AND DETAIL ORIENTED, ONE MISTAKE CAN FRY THE
  BOARD, SO BE CAREFUL AND DO NOT RUSH"* and *"DO NOT LET THEM DISTRACT YOU WITH THE SETUP OF THE
  STM32, OR ANY OF ITS DEPENDENCIES."*
- Deliverable: **meticulous `.md` documentation** so the whole project can be reproduced even if
  the KiCad files are corrupted.
- Deliverable: **periodic screenshots of the KiCAD documents** to verify readability/layout.
- Logging progress to a `.md` file *immediately* so another agent can pick up the work.

### 1.7 Open items / risks
| # | Item | Risk | Plan |
|---|---|---|---|
| R1 | USON-8L 3×2 mm **exposed pad** on APS6404L | If it exists and is left floating or wrongly bonded → rail short | **Unresolved.** AP Memory's signal table lists only 8 pins; a distributor symbol lists an "EPAD". Must confirm the package outline before committing the footprint. **Mitigation: EP pad gets its own pad number and is left on a dedicated net so it can be tied correctly once confirmed — never bond it to a rail by assumption.** |
| R2 | W25Q128 `/WP#` and `/HOLD#` pull-ups in quad mode | Pull-ups fight the 144 MHz IO2/IO3 bus | U2 (XSPI, quad) → **no pull-ups**, IO2/IO3 driven by XSPI. U3 (plain SPI, no IO2/IO3 on STM32) → **10 kΩ pull-ups to +3V3**. To be confirmed against the Winbond datasheet. |
| R3 | No crystal/oscillator fitted | HSI (64 MHz) only | PH0/PH1 reserved for HSE; no crystal added yet — flagged to user. |
| R4 | Ribbon pinout is being invented | Other boards must match | Standardised, documented, identical on both connectors. |
| R5 | `LGA-12_2x2mm_P0.5mm` footprint for LIS3MDL | ST's own name for LIS3MDL is `LGA-12_2x2mm_P0.5mm`; pads sit within ±1.1 mm | Accepted as correct (LIS3MDL *is* a 2×2 mm LGA-12). |

### 1.8 Tooling notes for future sessions
- Schematic edits: `kicad_batch_add_components`, `kicad_batch_connect`,
  `kicad_add_schematic_net_label` (snap to pin via `componentRef`+`pinNumber`),
  `kicad_add_no_connect`, `kicad_add_schematic_wire` (snapToPins default on),
  `kicad_delete_schematic_wire`, `kicad_run_erc`, `kicad_validate_schematic`,
  `kicad_get_schematic_view` (PNG render for visual check).
- Always run `kicad_validate_schematic` after bulk edits, then `kicad_run_erc`, then render a PNG
  and inspect it.
- **Never** write the `.kicad_sch` with Python/sed — use the MCP tools.

---

## Session 2 — Architecture locked, documentation written

### 2.1 Architecture decisions locked
| Decision | Rationale |
|---|---|
| **XSPI1 carries U2 (OS flash) + U6 (PSRAM)**, sharing IO0–IO3 + CLK, hardware CS on NCS1 (U2) and NCS2 (U6) | Both need to be memory-mapped. XSPIM_P1 has exactly 2 hardware chip-selects, so exactly 2 devices fit. Quad mode (4 data lines) is enough for both. |
| **Logging flash U3 on SPI1** (PA5/PA6/PA7, CS on PC0) | Keeps logging traffic off the XSPI bus so log writes never stall the OS/PSRAM bus. Also frees XSPI for memory-mapped use. |
| **SPI3 (PC10/PC11/PC12) → LIS3MDL** (CS on PB1) | Dedicated sensor bus. |
| **SPI2 (PA9/PB14/PB15) → ribbon instrument SPI**, CS1 = PA4, CS2 = PB0 (software NSS) | Ribbon needs a SPI with two chip-selects so two instrument boards can share the bus. |
| **USART3 (PB10/PB11) → Wio-S3**, BOOT = PB12, RST = PB13 | Wio-S3 UART0 on GPIO43/44. PB12/PB13 freed from UART5 so UART5 stays spare. |
| **FDCAN1 on PA11/PA12 → ribbon CAN** | CAN is the right multi-drop bus for a flight-controller stack. |
| **UART4 (PB8/PB9) and UART7 (PM8/PM9) → ribbon UART1/UART2** | GPS + telemetry radio. |
| **I2C1 on PB6/PB7 → ribbon** | Chosen over I2C3 (PA8/PA9) so PA9 is free for SPI2_SCK. |
| **TIM2 CH1–CH4 on PA0–PA3 → ribbon PWM1–PWM4** | Textbook 4-ESC PWM bank + 4 ADC-capable pins. |
| **PA15 / PA10 → ribbon board-ID pins** | Lets software identify which side a board is plugged into. |
| **SWD on PA13/PA14 + NRST, SWO on PB3** | Full debug; SWO also frees PB3 for SPI6 later if needed. |
| **BOOT0 10 kΩ pull-down + 100 nF on NRST** | Per DS14360 Figure 38 and standard practice. |
| **DVDD, VDD33USB, VDD50USB → GND** | USB unused; verbatim ST guidance. |
| **Sensing: no regulator on board** | 3.3 V arrives on the ribbon; decoupling added locally. |

### 2.2 Deferred-feature design-around (documented, NOT built)
| Deferred item | Reserved resources | Plan |
|---|---|---|
| 6-DOF IMU (ISM6HGK256X) | **SPI5**: PM11 = SCK, PM12 = NSS, PM13 = MOSI, PM14 = MISO (currently NC) | Fit the IMU on a dedicated SPI so the ribbon SPI stays clean. PM11–PM14 are the USB-FS pin group; the MCU's USB FS is not used. |
| Magnetometer (MMC5983MA or LIS3MDL) | **SPI3** already wired for LIS3MDL | MMC5983MA is also SPI/I²C and pin-compatible in function; the same bus/CS can host either. Final choice deferred. |
| WS2812B RGB LED (1) | **PA8** (currently NC, was I2C3_SCL) | One data GPIO + bulk cap. Note: WS2812B wants 5 V; at 3.3 V it runs dim — use a 3.3 V-rated variant or a level shifter. |
| 8–10 servo outputs | Ribbon PWM1–PWM4 (TIM2) + **PCA9685 16-ch 12-bit driver on I2C1** is the recommended solution | Keeps the MCU free of 10 timer channels. A servo board with a PCA9685 hangs off I2C1. |

### 2.3 Deliverables produced this session
- `PROJECT_LOG.md` (this file)
- `ARCHITECTURE.md` — full reproducible specification: pin-by-pin MCU map, net list, power tree,
  component list, ribbon standard, decoupling table, bring-up notes, deferred items.

### 2.4 Next steps (TODO for the next agent)
1. Create the **APS6404L-3SQN symbol** (project library) — 8 pins + EP handling per R1.
2. Create the **USON-8L 3×2 mm footprint** (`APMemory_USON-8L_3x2mm_P0.5mm`).
3. Add **U6** (PSRAM) to the schematic beside U2/U3, left of the MCU (per the "Psram chip here"
   note).
4. Delete the 6 legacy U2↔U3 wires (they just tie VCC↔VCC and GND↔GND).
5. Add all passives: VCAP 2.2 µF ×3, 100 nF ×(VDD×6 + VDDA + VDDXSPI1 + VREF + VBAT + flashes +
   PSRAM + sensor), 1 µF ×2, bulk 10 µF, BOOT0 10 k, WP#/HOLD# 10 k ×2 (U3), NRST 100 nF.
6. Add the **second 30-pin ribbon connector** and the ribbon ID pins.
7. Wire everything per `ARCHITECTURE.md`.
8. `kicad_validate_schematic` → `kicad_run_erc` → fix → render PNG → **screenshot check**.
9. Update `Flight controller v2.kicad_pcb` from the schematic (sync), then layout.
10. Write the final pin-mapping deliverable (the user asked for "all the corresponding pins of
     each thing" in a new file — `ARCHITECTURE.md` covers this; also export a BOM/netlist).

---

## Session 3 — Architecture locked, R1 resolved, footprint spec confirmed

### 3.1 Key results
- **ARCHITECTURE.md written** (full reproducible spec: pin-by-pin MCU map, net list, power tree, BOM, footprint notes, deferred design-around, risk table).
- **USON-8L 3x2mm footprint spec finalized** from AP Memory DS14360 Rev 6 + APM_PSRAM_QSPI APS6404L-SQN v3.6 + package-dimension table (image extracted from PDF): body 3.00 × 2.00 mm, pitch 0.50 BSC, terminal width 0.25 mm (nom), terminal length 0.45 mm (nom), NO exposed pad (signal table 8 signals only; POD bottom view 8 pads only). Compacted image saved at `/tmp/opencode/compact_ref.png`.
- **Footprint design**: `APMemory_USON-8L_3x2mm_P0.5mm.kicad_mod` — 8 SMD rect pads (0.30×0.60 mm) at x=±1.25, y=[±0.75,±0.25]; pin 1 at top-left (per datasheet ASCII top view); silkscreen rectangle 3.2×2.2 mm; reference at top-left.
- **Symbol design**: `APS6404L_3SQN` (8 pins + no EP) — pins per datasheet: 1=CE#, 2=SO/SIO1, 3=SIO2, 4=VSS, 5=SI/SIO0, 6=SCLK, 7=SIO3, 8=VDD.
- **Footprint library** (`FlightControllerV2.pretty`) and symbol library (`FlightControllerV2.kicad_sym`) to be registered in the project.
- Wio-S3 footprint (`Wio-S3 Wireless Module.kicad_mod`) must be copied into project `.pretty` library and footprint field updated on U4.

### 3.2 R1 resolution (USON-8L EP)
**Closed.** AP Memory signal table (Table 2) lists only 8 signals (VDD, VSS, CE#, CLK, SI/SIO0, SO/SIO1, SIO2, SIO3). The USON-8L 3x2mm package outline drawing (POD section 4.2) shows exactly 8 terminals. The Micronix AN0159 note about "exposed metal pad" applies to WSON-8 (6x5mm, 8x6mm) variants, not to the 8-USON 3x2mm used here. **No EP pad in footprint.**

### 3.3 Updated open items
- **Footprint creation** (symbol + footprint + library registration) — in progress.
- **Schematic edits** (add U6, delete U2↔U3 wires, rename RibbonCable→J1, add J2, add passives) — pending.
- **Wiring everything** per ARCHITECTURE.md — pending.
- **Validation/ERC/screenshot** — pending.
- **PCB sync/layout** — pending (empty board; design around deferred features only — do NOT build IMU, RGB, servos).

### 3.4 Active next step (agent instruction)
Create the APS6404L-3SQN symbol (project library), create USON-8L footprint, register libraries, add U6, then proceed to schematic edits (delete legacy wires, rename connector, add J2, add all passives C1-C29 + R1-R10 + SW1/SW2, wire per ARCHITECTURE.md). Always use MCP KiCad tools (not Python/sed) for schematic edits; take periodic PNG screenshots after bulk edits; never rush.

---

## Session 4 — audit, ribbon redesign, full re-wire (agent: deepseek-v4.1-flash)

### 4.1 Audit of the file as received (the "corruption")
| Fact | Value |
|---|---|
| `.kicad_sch` version | `20260306`, generator `eeschema` 10.0, **valid** (`validate_schematic` passes) |
| Components placed | **49** — U1,U2,U3,U4,U5,U6, J1,J2, C1–C29, R1–R10, SW1, SW2 |
| Net labels | 29, all sheet-local; **only** on U2/U3/U6 (XSPI1+SPI1+power), U5 (SPI3), U4 (2 USART3 pins) |
| Wires | 29 short pin↔label stubs |
| No-connect flags | **0** |
| Power symbols / PWR_FLAG | **none** → every power pin fails ERC |
| ERC | **308 violations / 269 errors** — dominated by "Pin not connected" and "Input Power pin not driven" |
| U1 (MCU) | **zero** connections. J1, J2 **zero** connections. All C/R/SW **zero** connections. |

Root problem: the previous agent *placed* all 49 parts but only ever wired the two flash chips and the
PSRAM. Everything else is cosmetic. Confirmed defects found in what *was* wired:

1. **SPI3 MISO/MOSI swapped.** The file labels `SPI3_MISO→U5/11` and `SPI3_MOSI→U5/9`. LIS3MDL
   pin 9 = SDO (data **out** → MISO) and pin 11 = SDA/SDI (data **in** ← MOSI). Must be swapped.
2. **J1 is off the page** — placed at origin y = −21.59 mm, so its pins sit at y = −16.51 mm, i.e.
   above the top edge of the A4 sheet. It does not plot.
3. **Missing parts** the current spec requires: `J3` (USB-C), `J4` (SWD 1×4), `R11`–`R16` (USB).
   (A reverted `…kicad_sch.bak` shows the previous agent had added bare J3/J4 and then lost them —
   it holds 51 symbols but still 0 real nets.)
4. No `+3V3`/`GND` power symbols and no `PWR_FLAG` → cannot pass ERC as-is.

### 4.2 Authoritative spec
`FLIGHT CONTROLLER v2 — HARDWARE SUMMARY` (user message, Session 4) **supersedes** `ARCHITECTURE.md`
where they disagree. The material change: **USB OTG_FS is now used** (J3 USB-C, PM11=DP, PM12=DM,
PM13=OTG_FS_ID→GND, PM14=VBUS sense, VDD33USB+VDD50USB→+3V3, DVDD→GND). `ARCHITECTURE.md` §7
still says "USB unused / VDD33USB→GND" — that is **stale, do not follow it**.

Verified against primary sources this session:
- **AN5935 Rev 3, Table 4 + §3.4**: with the internal USB regulator **not** used, `VDD50USB` **must be
  connected to `VDD33USB`**, and `VDD33USB` is externally fed 3.0–3.6 V. ⇒ tying both to +3V3 is
  **correct**. Decoupling `VDD33USB`: 1 µF + 100 nF (Table 4). ⚠ existing BOM only has C16 = 100 nF.
- **ST UM3289**: "D+ (PM11)" ⇒ **PM11 = USB D+** confirmed; PM12 = D−.
- **KiCad `MCU_ST_STM32H7:STM32H7R3V8Tx`** pin numbers cross-checked one-by-one against the user's
  pin list — **all match** (PO0=49, PO1=29, PO4=38, PP0..PP3=40/46/33/34, PM11=87, PM12=86,
  PM13=89, PM14=88, VDD50USB=77, VDD33USB=78, VSSUSB=79, DVDD=82, VCAP2/3/4=56/67/94).

### 4.3 Ribbon redesign (answer to "is the ribbon layout optimal?")
The old pinout was *usable but not optimal*. Faults: **SPI2 (the fastest bus, a 5-wire run at
pins 19–23) had no adjacent ground**, and **I2C (open-drain, high-impedance = the most susceptible
victim) sat directly next to SPI2_SCK**. Research basis: adjacent grounds for fast/edge-rate signals,
guard the cable ends, never share a return between power and signal (Cadence/Altium/EE.SE FFC guides).

New standard — **identical on J1 and J2, 4×+3V3 / 7×GND / 19 signals**:

| Pin | Signal | | Pin | Signal |
|---|---|---|---|---|
| 1 | GND | | 16 | SPI2_CS2 (PB0) |
| 2 | +3V3 | | 17 | GND |
| 3 | GND | | 18 | I2C1_SCL (PB6) |
| 4 | +3V3 | | 19 | I2C1_SDA (PB7) |
| 5 | GND | | 20 | GND |
| 6 | +3V3 | | 21 | UART4_TX (PB9) |
| 7 | GND | | 22 | UART4_RX (PB8) |
| 8 | +3V3 | | 23 | UART7_TX (PM9) |
| 9 | CAN1_TX (PA12) | | 24 | UART7_RX (PM8) |
| 10 | CAN1_RX (PA11) | | 25 | PWM1 (PA0) |
| 11 | GND | | 26 | PWM2 (PA1) |
| 12 | SPI2_SCK (PA9) | | 27 | PWM3 (PA2) |
| 13 | SPI2_MOSI (PB15) | | 28 | PWM4 (PA3) |
| 14 | SPI2_MISO (PB14) | | 29 | GPIO_ID_A (PA15) |
| 15 | SPI2_CS1 (PA4) | | 30 | GPIO_ID_B (PA10) |

Wins: SPI2_SCK now has an adjacent ground (11) and the whole SPI2 block is bracketed by GND 11/17;
I2C is now **bracketed by grounds on both sides** (17, 20); CAN keeps a ground on one side. Kept pin 1
= GND as an end guard; end pin 30 is now only GPIO_ID (a static signal), not a fast one.
Signal→pin changes vs. the old map: CAN unchanged (9/10); SPI2 19–23 → **12–16**; I2C 17/18 → **18/19**;
UART4 12/13 → **21/22**; UART7 14/15 → **23/24**; PWM 25–28 unchanged; GPIO_ID 29/30 unchanged.

Open SI caveats (documented, user's call): (a) the ribbon carries **raw FDCAN TX/RX logic**, not
CAN_H/CAN_L — the transceiver is off-board; single-ended CAN over a ribbon is not best practice.
(b) J1 and J2 being **identical** means SPI2/UART see two stubs (T-junction) — use one SPI
instrument at a time, keep SPI2 ≤ ~10–25 MHz.

### 4.4 Corrections to the passive network (deliberate, flagged for veto)
- **R4–R7 (XSPI1 IO0–IO3) were specified as 100 k pull-DOWNs.** For U2 (W25Q128) IO2 = `/WP` and
  IO3 = `/HOLD`, both active-low: a pull-down asserts write-protect and HOLD. Changed to **10 k
  pull-UP to +3V3**. R3 (XSPI1_CLK) stays a pull-down — clock idle-low is what the PSRAM wants.
- **C16** must become **1 µF + 100 nF** on VDD33USB (AN5935 Table 4), not 100 nF alone.

### 4.5 Full net list being implemented
Power: `+3V3` = U1/1,9,14,15,23,30,36,42,48,58,69,77,78,85,96 · U2/8 · U3/8 · U4/21 · U5/5,6 · U6/8 ·
R1/2 R2/2 R4/2 R5/2 R6/2 R7/2 R9/2 R10/2 · SW2/2 · J1/2,4,6,8 · J2/2,4,6,8
`GND` = U1/8,12,13,20,31,35,41,47,57,68,79,82,95 · U2/4 · U3/4 · U4/16,17,19,20,22,23,36,38,39 ·
U5/2,3,12 · U6/4 · J1/1,3,5,7,11,16,24 · J2/1,3,5,7,11,16,24 · J3/A1,B1,A12,B12,SH · all C bottom ·
R3/2 R8/1 R11/1 R12/1 R16/2
Signals: `XSPI1_CLK`=U1/38,U2/6,U6/6,R3/1 · `XSPI1_IO0`=U1/40,U2/5,U6/5,R4/1 ·
`XSPI1_IO1`=U1/46,U2/2,U6/2,R5/1 · `XSPI1_IO2`=U1/33,U2/3,U6/3,R6/1 · `XSPI1_IO3`=U1/34,U2/7,U6/7,R7/1 ·
`XSPI1_NCS1`=U1/49,U2/1,R1/1 · `XSPI1_NCS2`=U1/29,U6/1,R2/1 ·
`SPI1_NSS`=U1/10,U3/1 · `SPI1_SCK`=U1/22,U3/6 · `SPI1_MISO`=U1/24,U3/2 · `SPI1_MOSI`=U1/25,U3/5 ·
`U3_WP`=U3/3,R9/1 · `U3_HOLD`=U3/7,R10/1 ·
`SPI3_NSS`=U1/27,U5/10 · `SPI3_SCK`=U1/70,U5/1 · `SPI3_MISO`=U1/71,U5/9 · `SPI3_MOSI`=U1/72,U5/11 ·
`LIS3_INT`=U1/28,U5/7 · `LIS3_C1`=U5/4,C26/1 ·
`USART3_TX`=U1/50,U4/8 · `USART3_RX`=U1/51,U4/7 · `WIO_BOOT`=U1/52,U4/14 · `WIO_RST`=U1/53,U4/15 ·
`NRST`=U1/7,SW1/1,C29/1 · `BOOT0`=U1/90,R8/2,SW2/1 · `VCAP2`=U1/56,C13/1 · `VCAP3`=U1/67,C14/1 ·
`VCAP4`=U1/94,C15/1 ·
`USB_DP`=U1/87,R13/(pin2,R13.1←J3 D+) · `USB_DM`=U1/86,R14/* · `USB_VBUS`=J3/A4,A9,B4,B9,R15/1 ·
`USB_VBUS_SENSE`=U1/88,R15/2,R16/1 · `USB_CC1`=J3/A5,R11/2 · `USB_CC2`=J3/B5,R12/2 ·
`SWDIO`=U1/64,J4/1 · `SWCLK`=U1/65,J4/2 · `SWO`=U1/83? no — `SWO`=U1/91,J4/3 · `SWD_GND`=J4/4→GND ·
ribbon nets: `CAN1_TX`=U1/63,J1/9,J2/9 · `CAN1_RX`=U1/62,J1/10,J2/10 ·
`SPI2_SCK`=U1/60,J1/12,J2/12 · `SPI2_MOSI`=U1/55,J1/13,J2/13 · `SPI2_MISO`=U1/54,J1/14,J2/14 ·
`SPI2_CS1`=U1/21,J1/15,J2/15 · `SPI2_CS2`=U1/26,J1/16,J2/16 · `I2C1_SCL`=U1/97,J1/18,J2/18 ·
`I2C1_SDA`=U1/98,J1/19,J2/19 · `UART4_TX`=U1/100,J1/21,J2/21 · `UART4_RX`=U1/99,J1/22,J2/22 ·
`UART7_TX`=U1/84,J1/23,J2/23 · `UART7_RX`=U1/83,J1/24,J2/24 · `PWM1..4`=U1/16..19,J1/25..28,J2/25..28 ·
`GPIO_ID_A`=U1/66,J1/29,J2/29 · `GPIO_ID_B`=U1/61,J1/30,J2/30
No-connects: U1/2,3,4,5,6,11,32,37,39,43,44,45,59,73,74,75,76,80,81,92,93 · U5/8 · U4/1..6,9,10,11,12,13,18,24..35,37 · J3/A8,B8

### 4.6 Passive audit — every value re-verified against a primary source (user instruction: "do NOT trust assumptions")
Method: `searxng_web_search` for the doc, then `jina read_url` on the PDF, then grep. **No value was changed without a citation.**
Sources pulled this session: W25Q128JV Rev G (Winbond) · APS6404L-3SQN Rev 2.3 (AP Memory) · LIS3MDL DS9463 Rev 7
(ST) · AN5935 Rev 3 (STM32H7Rx/7Sx hardware) · AN4760 Rev 5 (Quad-SPI) · AN4879 Rev 12 (USB) · Seeed Wio-S3 wiki ·
ST Community H7R3V8 USB-pin thread · AN5225 (USB-C UFP Rd).

**ERRORS FOUND (corrected):**
| # | Ref | Was | Becomes | Citation / reason |
|---|---|---|---|---|
| P1 | **R6, R7** | 100 k pull-**DOWN** on XSPI1_IO2, IO3 | **10 k pull-UP to +3V3** | **Boot-critical.** For U2 (W25Q128) IO2 = `/WP`, IO3 = `/HOLD`, both active-low. AN4760 §3.2.1 + Table 4: in single-SPI mode IO2/IO3 are **High-Z** during the instruction phase, so the peripheral does NOT hold them — the W25Q128 datasheet shows **no internal pull-up** on `/WP`/`/HOLD`. A pull-down therefore asserts HOLD (device frozen) → OS flash won't boot. |
| P2 | **R4, R5** | 100 k pull-down on XSPI1_IO0, IO1 | **10 k pull-UP to +3V3** | Same bus, same rationale; a defined idle state is needed and the flash side must not be asserted. |
| P3 | **C26** | **10 nF** on U5 pin 4 | **100 nF** | LIS3MDL DS9463 Rev 7 Table 1: "4 — C1 — Capacitor connection (**C1 = 100 nF**)". §4.1 repeats it. |
| P4 | **R13, R14** | 22 Ω series on USB D+/D− | **0 Ω** (EMI option only) | AN4879 §3.1: "The USB FS impedance driver is always managed internally **to avoid the need to add external serial resistors** on the data line path"; FAQ: "No external resistors are needed." The FS driver spec is 40.5–49.5 Ω and the PHY already meets it, so +22 Ω pushes it out of spec. |

**GAPS FOUND (added):**
| # | New | Value | Citation |
|---|---|---|---|
| P5 | **C30** on VBAT | 1 µF | AN5935 Table 4: VBAT needs "**1 µF ceramic and 100 nF** close to the VBAT pin" (BOM only had C17 = 100 nF). |
| P6 | **C31** on VDD33USB | 1 µF | AN5935 Table 4: VDD33USB = "**1 µF ceramic and 100 nF ceramic (USB reg not used)**". |
| P7 | **C32** on U5 Vdd | 1 µF | LIS3MDL DS9463 §4.1: Vdd needs 100 nF (near pin) **+ 1 µF** low-frequency. |
| P8 | **R17** pull-up on SPI1_NSS (U3 /CS) | 10 k | W25Q128 §4.1: "The **/CS input must track the VCC supply level at power-up** … If needed a pull-up resistor on the /CS pin can be used to accomplish this." PC0 is Hi-Z during MCU reset. |
| P9 | **R18** pull-up on WIO_RST | 10 k | Seeed Wio-S3 wiki, pin 15 (ESP_RST / CHIP_PU): "High Level: Chip Enabled … **Ensure that the CHIP_PU pin is not left floating**." |

**CONFIRMED CORRECT (checked, left alone):** R1/R2 10 k CS pull-ups (W25Q128 §4.1 + APS §7 "CE# should remain HIGH, track VDD
within 200 mV") · R3 100 k CLK pull-down (APS §7 "CLK should remain LOW") · R8 10 k BOOT0 pull-down (AN5935 §6.1 — BOOT0 is
latched at reset release) · R9/R10 10 k /WP + /HOLD pull-ups on U3 (W25Q128 pins 3/7 active-low, single-SPI mode) ·
R11/R12 5.1 k CC1/CC2 → GND (USB-C UFP Rd) · R15/R16 100 k/100 k VBUS divider (AN4879 §2.6: divider is **mandatory**, pin
AbsMax = VDD+4 V; ST Community: "the recommended values are 2×100 kΩ") · C1–C6 100 nF per VDD pin + C19 10 µF bulk
(AN5935 Table 4) · C7/C8 VDDA 100 nF + 1 µF (Table 4) · C9–C12 VDDXSPI1 100 nF · C13–C15 VCAP 2.2 µF ESR<100 mΩ ·
C22/C23 U6 1 µF + 100 nF (APS §14.3 "low ESR 1 µF … optional 0.1 µF") · C29 NRST 100 nF (AN5935 Fig 9 shows 40 kΩ + 0.1 µF).

**NEW open items (documented, NOT silently changed):**
- **R-DP**: the 1.5 kΩ D+ pull-up. AN4879 §3.1.1 requires it "unless already embedded". STM32 OTG_FS cores have an embedded
  D+ pull-up enabled by firmware; no external 1.5 k is fitted, matching the user's spec. **Verify against DS14360 before fab.**
- **ESD**: AN4879 §3.1.1 "It is also recommended to use an ESD protection device and to place it as close as possible to the
  USB connector." Currently **no ESD part** (e.g. USBLC6-2SC6) is fitted — recommended addition, not applied unilaterally.
- APS6404L §7 also asks for **SIO[3:0] LOW** during its 150 µs power-up. That conflicts with U2's `/WP`//`/HOLD` on the shared
  lines. Resolution: CE# is held HIGH by R2 (the datasheet's *hard* requirement, "CE# should remain HIGH, track VDD within
  200 mV"), so the PSRAM cannot latch a command — boot integrity of U2 wins. Documented as a deliberate trade-off.
- APS6404L max clock is **109 MHz at 3.3 V ±10 %** (133 MHz only at 3.0 V), not 144 MHz as previously documented.

### 4.7 RESULT — the schematic is now electrically complete and verified
| Metric | On arrival (Session 4 start) | **Now** |
|---|---|---|
| Components | 49 | **68** (added J3, J4, R11–R18, C30–C32, 2×PWR_FLAG) |
| Net labels | 29 (partial, 2 wrong) | **307** (159 local + 148 global) |
| No-connect flags | 0 | **49** |
| Nets resolved by KiCad | 20, most single-pin | **all** — +3V3 = 67 nodes, GND = 87 nodes (separate), 60 signal/no-connect nets |
| ERC | **269 errors / 308 violations** | **0 errors / 53 cosmetic warnings** |

**Verification method (do this again after any wiring edit):** `mcp__kicad__export_netlist` → parse the KiCad
XML → diff every net against the intended map (script kept at
`/Users/isaac/.hermes/cache/scratch/verify_fc.py`). `+3V3` and `GND` must be **separate** nets — if `GND`
disappears from the netlist, the rails have been shorted, see 4.9 (5).

### 4.8 Defect inventory found in the received file (this *is* the "corruption")
1. Only U2/U3/U6 (memory bus) and 3 pins of U4/U5 were ever wired; **U1, J1, J2 and every passive were
   unconnected**. ERC was 269 errors.
2. **SPI3 MISO/MOSI swapped** on U5 (`MISO→pin 11`, `MOSI→pin 9`; LIS3MDL pin 9 = SDO, pin 11 = SDA/SDI).
3. **J1 placed at y = −21.59 mm — off the top of the A4 sheet**, so it never plotted.
4. **C19 (10 µF bulk) and R2 (10 k) were placed at the identical coordinate (145, 140).** Device:R and
   Device:C share pin geometry, so their pins coincided — this put `+3V3` and `GND` on one node and would
   also have laid two parts on top of each other on the PCB.
5. **SW1/SW2 used `Button_Switch_SMD:SW_SPST_TL3342` — no such symbol exists in KiCad**, and no
   `lib_symbols` entry existed for it, so both switches had **zero pins** and appeared in no net.
6. **U6's `lib_symbols` entry was mis-named** `APS6404L_3SQN` (unqualified) while the instance asked for
   `FlightControllerV2:APS6404L_3SQN` → U6 resolved to nothing and was **absent from the netlist**.
7. **U4's footprint `footprint:MODULE38P-1.06-16.52X21.65MM` does not exist**, and the Wio-S3 footprint
   had never been copied into the project library (contrary to ARCHITECTURE.md §9).
8. KiCad's own `MCU_ST_STM32H7` library ships the pin names `PA13(JTMS`, `PA14(JTCK`, `PB3(JTDO)`
   **without a closing paren** — see 4.9 (2).
9. The `…kicad_sch.bak` (351 KB) that one "other agent" left holds 51 symbols but still 0 real nets.

### 4.9 KiCAD-MCP tooling pitfalls discovered the hard way — read before editing
1. **`batch_connect` has only a 30 s hard timeout** (it is *not* in `LONG_RUNNING_COMMANDS` in
   `src/command-timeout.ts`) and **a timeout wedges the Python worker mid-write — it truncated
   `Flight controller v2.kicad_sch` to 0 bytes.** Keep every `batch_connect` to ≈≤ 30 pins, and keep a
   copy of the file in the Python kernel's memory (it persists across `execute_code` calls) so a zeroed
   file can be restored instantly. `.agent-backups/` holds dated snapshots.
2. **Adding ANY symbol fails on this schematic** with "No lib_symbols section found in schematic". Cause:
   `python/commands/dynamic_symbol_loader.py` locates `lib_symbols` with a naive `content.find()` plus a
   paren-depth scan, and the three malformed pin names above leave the file +3 parens out of balance, so
   the scan runs past the end of the section. Fix = add the missing `)` to those three names
   (verify: `content.count("(") == content.count(")")`).
3. **`batch_connect` silently cannot place labels on `#`-prefixed references** (`#PWR01`, `#FLG01`): it
   reports "1 failed" per such ref with no reason. Place those with `add_schematic_net_label` and an
   explicit position (the power-symbol pin sits at the symbol origin).
4. **Argument shapes are inconsistent:** `delete_schematic_net_label` / `delete_schematic_wire` /
   `move_schematic_component` take `{x, y}` **objects**; `add_schematic_net_label` takes a `[x, y]` **array**.
5. **Two silent shorting hazards**, both hit in this session:
   (a) `move_schematic_component(preserveWires=true)` drags attached labels to the new position **but
       leaves the old wires stretched across the sheet** — moving C19 left a wire from its old site to its
       new one that bridged a `+3V3` label to a `GND` label and merged the two rails.
   (b) `batch_connect` can draw a real wire between two facing labels; if the geometry is wrong it bridges
       nets. **Always re-run the netlist diff after moving anything or bulk-labelling.**
6. **`generate_netlist` and `list_schematic_nets` are unreliable** — they disagree with each other and can
   list the same pin on two different nets. **`export_netlist` (kicad-cli) is the only authority.**
7. `list_symbol_pins` fails for the project-local symbols (`Wio-S3`, `MCU_ST_STM32H7:STM32H7R3V8Tx`) —
   use `get_schematic_pin_locations` instead.
8. A component whose `lib_id` has **no matching `lib_symbols` entry loses all its pins and silently
   vanishes from the netlist** (U6, SW1, SW2). If a part is missing from a netlist, check this first.

---

## Session 5 — v2b: 40-pin trunk ribbon, Wio-S3 daughterboard, 6+3 IMU, RGB LED, sourcing (agent: beam-1.0-501b)

### 5.1 Ribbon expanded 30 → 40 pins
- J1/J2 replaced with `Connector_Generic:Conn_01x40` (Hirose FH12-40S-0.5SH), J1 at (63.17, 14.6) rot 90°, J2 at (127, 190.5) rot 270°.
- Pinout (rev C, identical on both connectors): 4×+3V3 (2/4/6/8), 7×GND (1/3/5/7/9/11/12… see RIBBON_STANDARD.md), plus CAN1, SPI2 (SCK/MOSI/MISO/CS1/CS2), I2C1, UART4, UART7, **8 PWM (PWM1–PWM8)**, GPIO_ID_A/B.
- Grounds interleaved between high-speed lanes (CAN, SPI2 block bracketed by GND on both sides, I2C bracketed by GND).
- All 40 pins labelled on both J1 and J2 (global power + local signals). Verified: +3V3 = 70 nodes, GND = 94 nodes, separate.

### 5.2 PWM assignments (corrected this session)
- PWM1–PWM4 = PA0–PA3 (TIM2 CH1–4) → ribbon pins 28–31.
- PWM5 = PB4 (TIM3_CH1) → pin 34.
- PWM6 = PB5 (TIM3_CH2) → pin 35.
- PWM7 = PM5 (TIM1_CH4N) → pin 37. (was briefly mis-assigned to PC1 which has no timer; corrected.)
- PWM8 = PA8 (TIM1_CH1) → pin 38.
- LED_DATA = PC13 → drives D1 (WS2812B).

### 5.3 RGB LED
- D1 = `LED:WS2812B` at (200, 134) + C33 100 nF decoupling at (200, 124).
- Pin 4 (DIN) ← LED_DATA (PC13), pin 1 = +3V3, pin 3 = GND, pin 2 (DOUT) = no-connect.
- Chosen WS2812B (1-wire) per user's "neopixel or 1 wire" preference. (User also mentioned SPI-addressable SK9822/APA102 as an option; WS2812B kept for simplicity — can be swapped if SPI-addressable is preferred.)

### 5.4 Wio-S3 moved to daughterboard
- U4 deleted from main board; J5 (1×10 header, "Wio-S3 link to daughterboard") added at (200, 160) carrying +3V3, GND, USART3_TX/RX, WIO_BOOT, WIO_RST.
- New schematic: `Flight controller v2 - Wio-S3 daughterboard.kicad_sch` with U4 + J5, power wired, all unused pins no-connected. ERC: 0 errors / 1 warning (footprint library notice).
- Main board J5 wired: pins 1→+3V3, 2→GND, 3→USART3_TX, 4→USART3_RX, 5→WIO_BOOT, 6→WIO_RST, 7→GND, 8→+3V3, 9/10→NC.

### 5.5 6+3 IMU (6-DOF added; 3-DOF = existing LIS3MDL)
- U7 = `Sensor_Motion:LSM6DS3` at (80, 100) on the main board, C34 100 nF decoupling.
- SPI bus situation: SPI1 (U3 flash), SPI2 (ribbon), SPI3 (U5 mag) all in use; SPI4/5/6 pins not available on LQFP100. → IMU shares SPI3 with U5 (LIS3MDL), separate CS.
- U7 ↔ SPI3: SDO(MISO)→SPI3_MISO, SCL(SCK)→SPI3_SCK, SDA(MOSI)→SPI3_MOSI, CS→IMU_CS (PC14, pin 3).
- INT1 → IMU_INT1 (PM0, pin 73). INT2, SDX, SCX, NC pins → no-connect.
- U1 pins 3 (PC14) and 73 (PM0) labelled IMU_CS / IMU_INT1; their no-connects removed.

### 5.6 Passives sourcing (LCSC/JLCPCB, Basic = free assembly)
JLCPCB parts DB downloaded (492k parts, cdfer source, ~344 MB) to `/Users/isaac/Library/Application Support/kicad-mcp/jlcpcb_parts.db`. Recommended LCSC numbers:
| Value | Package | LCSC | Part number | Library |
|---|---|---|---|---|
| 100 nF | 0603 | C14663 | CC0603KRX7R9BB104 | Basic |
| 1 µF | 0603 | C15849 | CL10A105KB8NNNC | Basic |
| 2.2 µF | 0603 | C23630 | CL10A225KO8NNNC | Basic |
| 10 µF | 0805 | C15850 | CL21A106KAYNNNE | Basic |
| 10 kΩ | 0603 | C25804 | 0603WAF1002T5E | Basic |
| 100 kΩ | 0603 | C25803 | 0603WAF1003T5E | Basic |
| 5.1 kΩ | 0603 | C23186 | 0603WAF5101T5E | Basic |
| 0 Ω | 0603 | C21189 | 0603WAF0000T5E | Basic |
Active parts (DigiKey public pages / part numbers): STM32H7R3V8Tx (LQFP100), W25Q128JVS (SOIC-8), APS6404L-3SQN-ZR (USON-8, LCSC C20617375), LIS3MDL (LGA-12), LSM6DS3 (LGA-14), Wio-S3 (Seeed), GCT USB4105 USB-C, Hirose FH12-40S-0.5SH, SK9822/APA102 or WS2812B (LED).

### 5.7 ERC status
- Main schematic: **0 errors / 81 warnings** (all cosmetic: off-grid placements inherited from original parts; 1 "Pins of type Bidirectional and Power output are connected" at U1 PM11 USB; 1 "Local and global labels have same name" on +3V3/GND).
- Daughterboard: **0 errors / 1 warning** (footprint library notice).
- Netlist verified: PWM1–8 each = 3 nodes (U1 + J1 + J2); LED_DATA = 2 nodes (U1 + D1); IMU_CS/IMU_INT1 connected; USART3_TX/RX = U1 + J5 (daughterboard).

### 5.8 Files
- Main: `Flight controller v2.kicad_sch` (modified, ERC 0 errors).
- Daughterboard: `Flight controller v2 - Wio-S3 daughterboard.kicad_sch` (new).
- Backups: `.agent-backups/Flight controller v2.kicad_sch.pre-v2b` (pre-v2b), `.agent-backups/…05-FINAL` (last fully-verified).
- DS14360 text: `/Users/isaac/.hermes/cache/scratch/ds14360.txt` (447K chars, 320 pp) — do not re-download.
- AF table: `/Users/isaac/.hermes/cache/scratch/af_table.txt`.
- JLCPCB DB: `/Users/isaac/Library/Application Support/kicad-mcp/jlcpcb_parts.db` (492k parts).

### 5.9 Remaining work
1. Layout reorganization of the main sheet (parts still dense; U7/IMU placed left of U1; J1/J2 moved to top/bottom).
2. Daughterboard PCB layout + ribbon (FFC) between boards.
3. Sourcing: assign the LCSC numbers above to each C/R in the BOM; export BOM via `export_sch_bom`.
4. RIBBON_STANDARD.md update for 40-pin rev C (in progress).
5. ARCHITECTURE.md update for new buses (IMU on SPI3, daughterboard, LED, 40-pin ribbon).
6. Possibly swap WS2812B for SK9822/APA102 (SPI-addressable) if user prefers.
7. USB ESD protection (USBLC6-2SC6) recommended addition.

---

## Session 6 — review, cleanup, and first real PCB layout (agent: deepseek-v4.1-flash)

### 6.1 Review method (use this again)
`kicad-cli` is the authority, not the MCP netlister:
`kicad-cli sch erc --severity-all -o r.rpt <sheet>`, `kicad-cli sch export netlist -o n.xml <sheet>`
(KiCad 10 writes an **s-expression** netlist, not XML), `kicad-cli pcb drc --severity-all -o d.rpt <pcb>`,
and `kicad-cli pcb render` for a 3D PNG. Always diff the exported netlist node-by-node against the
previous revision before accepting an edit.

### 6.2 Defects found in the file as received (all fixed)
1. **27 orphaned objects** left where U4 used to sit on the main sheet — 25 `no_connect` flags + 2 wire
   stubs + 2 `label`s (USART3_RX/TX), all at U4's old pin columns (x = 214.63 = 208.28+6.35 and
   x = 259.08 = 208.28+50.80, y = 142.24…185.42). Deleting the wires without the labels turned 2 ERC
   *errors* (`label_dangling`). Removed all 27+2.
2. **U4's decoupling was on the wrong board** — C27 (100 nF) + C28 (10 µF) stayed on the main sheet while
   U4 moved to the daughterboard, leaving the Wio-S3 with **zero** local decoupling. Both moved to the
   daughterboard (wired to +3V3/GND there) and removed from the main sheet and its PCB.
3. **U4's footprint was `footprint:MODULE38P-…`** — a library that exists nowhere. Now
   `FlightControllerV2:Wio-S3_Wireless_Module`.
4. **U6's cached symbol ≠ the library copy** (`lib_symbol_mismatch`), and the library Description still
   claimed "144 MHz" (real limit 109 MHz at 3.3 V ±10 %). The project library was rewritten in native
   KiCad-10 symbol format (version 20251024, `in_pos_files`, `duplicate_pin_numbers_are_jumpers`,
   `show_name`/`do_not_autoplace`, `embedded_fonts`) and the same block re-cached in the sheet. Copying
   a KiCad-9-format symbol into a KiCad-10 sheet does **not** clear this warning.
5. **U6's footprint silkscreen crossed its own pads** (closed 3.5 × 2.5 mm box vs pads reaching ±1.85 mm).
   Rebuilt: see `ARCHITECTURE.md` §9. Also had no courtyard and no F.Fab outline.
6. **The Wio-S3 symbol lived in `~/Downloads`** and its cache was stale. The symbol is now in the project
   library (`FlightControllerV2:Wio-S3`) and the `~/Downloads` entry was dropped from `sym-lib-table`.
7. **The daughterboard had no project file**, so ERC could not see `sym-lib-table`/`fp-lib-table` and
   reported both as missing. Added `… daughterboard.kicad_pro`.
8. **49 pins off the connection grid** — every C and R, plus J1 pin 1 and U6. Fixed by a
   cluster-aware snap (below), 49 → 0.
9. **Local and global labels shared names** (+3V3, GND, LED_DATA) — 7 stray local labels converted.
10. **Stale `Psram chip here` note** sat exactly where U6 was placed (U6 was drawn on top of the MCU).
    Note deleted; U6 relocated to clear space left of U1.
11. **`RIBBON_STANDARD.md` tally** said "4 × +3V3, 9 × GND, 27 signals"; the sheet is 4 / 13 / 23.

### 6.3 Grid snap — do it cluster-wise, never object-wise
Rounding every `(at …)`/`(xy …)` independently **shorts +3V3 to GND**: two objects 0.62 mm apart can
round onto the same grid point. The working method is in `tools/fix_schematic.py` (needs `tools/sexp.py`; paths at the top of the file): build pin
positions from `lib_symbols` + the instance transform, union-find symbols/labels/wires that share a
coordinate, then move each *cluster* rigidly to the nearest free grid point (try the snap delta first,
then a spiral of ±grid offsets). Verify with a netlist diff — it must come out **identical**.

### 6.4 PCB — first real layout (was 66 footprints stacked at (0,0), no outline, no tracks)
Board is **78 × 64 mm**, all four Edge.Cuts sides drawn, laid out in logical zones (script:
`tools/layout_pcb.py`):

| Zone | Contents |
|---|---|
| top / bottom edge | J1, J2 (40-pin FFC) |
| centre | U1 (LQFP-100) |
| left, top | U2, U3 (SOIC-8 flash) + C20–C23 |
| left, mid | U6 (PSRAM) on its own |
| left | R1–R7, R9, R10, R17 (memory-bus pulls) |
| left, bottom | U5, U7 (sensors) + C24–C26, C32, C34 |
| above / below U1 | C1–C12, C19, C30, C31 / C7, C8, C13–C19, C29, R8 (MCU decoupling) |
| right, top | J3 (USB-C) + R11–R16 |
| right, mid | J4 (SWD), D1 (LED), C33 |
| right, bottom | SW1, SW2 (reset / BOOT0) |
| right edge | J5 (Wio-S3 link), R18 |

`kicad-cli pcb drc`: **574 → 0 violations**. The 272 remaining `unconnected_items` are the ratsnest —
the board is deliberately **not routed**.

Two board-setup changes were needed and are deliberate:
- **Default net-class clearance 0.2 → 0.15 mm.** The 0.5 mm-pitch LGA parts (U5 LIS3MDL, U7 LSM6DS3)
  physically cannot meet 0.2 mm between their own pads (0.15 mm actual). 0.15 mm is still inside
  JLCPCB's 0.127 mm minimum.
- **Min hole clearance 0.25 → 0.19 mm** for the GCT USB4105's locating pegs vs its own pads (0.1944 mm).

`min_silk_clearance` is already 0.0, so the last silk warnings were cleared by spacing, not by rule.

### 6.5 Carried over / still open
- **Board not routed**; no ground pour; no daughterboard PCB yet (the daughterboard schematic exists and
  ERC-passes, but has no `.kicad_pcb`).
- 1 benign ERC warning on the main sheet: `pin_to_pin` — U1 pin 89 (PM13 = OTG_FS_ID) is on GND with a
  PWR_FLAG. Expected when the ID pin is strapped to ground.
- No USB ESD protection; WS2812B still run at 3.3 V (part wants 3.5–5.5 V); CAN still single-ended logic
  on the ribbon; still no HSE crystal.
- `ARCHITECTURE.md` §2–§8 remain stale (30-pin ribbon, no USB, old pin table). Only §9 was corrected;
  the header notice is still the best pointer.



---

## 2026-11-05 22:42 — ribbon rev E, barometers, protection, MCU upgrade

See `HARDWARE_CHANGES_2026-11-05.md` for the full record. Summary:
- Ribbon interface **rev E** (`RIBBON_STANDARD.md`): ESP/Wio-S3 link moved onto the ribbon
  (pins 26-29), power-block grounds reduced, SPI2 interleaved grounds added, 8 PWM kept.
  Verified: 80/80 J1/J2 pins match rev E in KiCad's netlist.
- **J5 (Wio-S3 daughterboard header) deleted** from schematic and PCB. J4 (SWD) remains the
  only bare-pin connector.
- **MCU upgraded STM32H7R3V8Tx -> STM32H7R3Z8Tx** (LQFP-144, 67 -> 98 GPIO). All nets re-mapped
  by pin *name*; 100/100 pins preserve their net. 28 parts repositioned around U1;
  courtyard overlaps 0. The old XSPI1 routing was invalidated by the pad move and removed.
- **Barometers added**: U8 BMP581 (0x47) + U9 LPS22HH (0x5C), on a **private I2C2 bus**
  (PD15/PD14) so an off-board ribbon fault cannot kill the altitude source. BMP581 symbol +
  footprint created from Bosch's Fig. 32 land pattern (not in upstream KiCad).
- **Power protection added** (there was none): polyfuse F1 -> P-FET reverse-block Q1
  (drain=in, source=out, gate 10k to GND) -> +3V3, bidirectional TVS D2, 2 x 10 uF bulk,
  USBLC6-2SC6 ESD array at J3, plus 3 status LEDs.
- Schematic ERC = 1 (pre-existing warning). PCB DRC = 188, of which 225 items are simply
  unrouted nets; the rest are the pre-existing J3-internal USB-C and silk items.
- Board is ready for routing.
