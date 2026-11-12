# vigilant-upgoer — workplan and running state

**Read this first on resume.** It carries the verified facts, the decisions and where the work stopped.

Last worked: 2026-11-11. Task owner's brief: finish the three schematics to spec, then the BOM,
then route all three boards.

---

## 1. Verified mechanical standard (measured from the files, not from the notes)

Both other boards' notes are stale — `RIBBON_STANDARD.md` says 40-pin, `PCB_4LAYER_DESIGN.md` says
LQFP-100 / 78x64 mm / 40-pin. Those are being corrected against this table, not the reverse.

| Item | Value |
|---|---|
| Outline | circle **r = 33.00 mm** (66 mm dia), centre **(45.000, 45.000)** on the main board, with three chord flats: top y = 15.6061 (x 30→60), bottom y = 74.3939 (x 30→60), right x = 77.0156 (y 37→53). **Bounding box 65.0156 x 58.7878 mm.** Arcs are `(start)(mid)(end)` on that circle: (30,74.3939)-(12,45)-(30,15.6061); (60,15.6061)-(70.8271,24.4584)-(77.0156,37); (77.0156,53)-(70.8271,65.5416)-(60,74.3939) |
| Other boards | the same outline **translated by exactly (-11.975, -15.5811)**; circle centre (33.025, 29.4189) |
| Mounting holes | 4 x `MountingHole:MountingHole_2.7mm_M2.5_Pad`, **40.00 x 40.00 mm**, plated and on GND. Main board (25,25) (65,25) (25,65) (65,65) |
| Ribbon | **2 x 50-pin** `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal`, **all 50 nets identical on both** — a daughterboard plugs into either |
| Stack order | daughterboard above (its FFC at its bottom edge, y = 53.91), power board below (its FFC at its top edge, y = 4.9) |

**Verified 2026-11-11** with `check_standard.py`: all three outlines **IDENTICAL** and all three hole
patterns identical at 40.00 x 40.00 mm. The daughterboard's holes were 0.03 mm out (13.0 / 9.39) and
the power board's 0.005 mm out (13.03 / 9.42); both are now the exact translated values
(13.025 / 9.4189 etc.) so the three drill files register. Backups: `*.20261111-holefix.bak`.

## 2. The 50-pin ribbon map — the interface contract

From the main board's exported netlist; J1 and J2 verified identical pin-for-pin.

```
 1 GND          14 GND           27 USART3_RX   40 PWM8
 2 +3V3_RAW     15 SPI2_CS1      28 WIO_RST     41 GND
 3 +3V3_RAW     16 SPI2_CS2      29 WIO_BOOT    42 UART8_TX
 4 +3V3_RAW     17 GND           30 GND         43 UART8_RX
 5 +3V3_RAW     18 I2C1_SCL      31 GPIO_ID_A   44 GND
 6 GND          19 I2C1_SDA      32 GPIO_ID_B   45 GPIO_A
 7 CAN1_TX      20 GND           33 PWM1        46 GPIO_B
 8 CAN1_RX      21 UART4_TX      34 PWM2        47 GPIO_C
 9 GND          22 UART4_RX      35 PWM3        48 GPIO_D
10 SPI2_SCK     23 UART7_TX      36 PWM4        49 GPIO_E
11 GND          24 UART7_RX      37 PWM5        50 GND
12 SPI2_MOSI    25 GND           38 PWM6
13 SPI2_MISO    26 USART3_TX     39 PWM7
```

4 x +3V3_RAW (2-5, each ~273 mA at the 1093 mA stack max — inside the FH12's 0.5 A/contact),
12 x GND (1, 6, 9, 11, 14, 17, 20, 25, 30, 41, 44, 50), 34 signals.

## 3. Decisions taken (user unreachable at session start; each reversible, each with its evidence)

- **D1 — the ribbon carries a regulated 3.3 V.** The power board's U2 output drives ribbon pins 2-5
  as `+3V3_RAW`. Nothing else in the stack produces that rail, and the main board's chain
  (`F1` 1 A fuse → `Q1` P-FET → `+3V3` plane) is only legal for a rail already at 3.3 V — 8.4 V there
  destroys the LQFP-144. Already true on the main board; the power board's v4 spec now matches.
  **Open for the user:** the FC therefore cannot run without the power board — its USB-C VBUS is
  sense-only by design.
- **D2 — the servo rail uses the TPS54560BDDA**, not the TPS55288 that `DESIGN.md` §3 names but §4's
  net list contradicts (`SW/BOOT/COMP/RT/FB` + catch Schottky + an RT/COMP network is the TPS54560's
  topology, and that is what `build_power_v3.py` actually built). KiCad ships a resolving symbol
  **and** footprint for the TPS54560; the TPS55288 has neither, and authoring a 26-pin 0.5 mm land
  pattern is the highest-risk action available on these boards. Reasoning + the 5 A vs 5.12 A caveat:
  `Power board.../DESIGN.md` §10.1.
- **D3 — the 3.3 V rail stays on the TPS63060**, already on the board and already in KiCad. Its v2
  fault (feeding eight servos) is gone because the TPS54560 now does that; as the logic rail it sees
  536 mA typ / 1093 mA max, so 2 A is 1.8x margin. `DESIGN.md` §10.2.
- **D4 — the servo rail's firmware cap is 6.0 V** unless 8.4 V-rated servos are fitted; the divider
  (R3 60.4k / R4 9.53k / R5 100k + U4) gives 6.35 V at DAC = 0 V and 4.36 V at DAC = 3.3 V.

## 4. Where the work stands

| board | schematic | PCB | notes |
|---|---|---|---|
| **Daughterboard GPS + Wio-S3** | **0 errors, 0 warnings** ✓ (was 42 / 15) | 0 tracks; holes aligned; outline identical | netlist verified node-by-node against the ribbon map (50/50). Fixes and 8 remaining findings: `REVIEW_2026-11-11.md` |
| **Power board v4** | **0 errors, 0 warnings** ✓ — `Power board v4.kicad_sch` is BUILT | PCB still **v2**, 0 tracks, 0 zones | 61 instances, 173 labels, 22 no-connects. **37/37 intended nets verified node-by-node, J7 50/50, 0 label-box clashes**, and the render was read back and agrees. v2 is untouched. Spec: `V4_BUILD_SPEC.md` |
| **Flight controller v2** | 0 errors, 1 benign warning | 0 tracks, 32 vias, 6 zones; **not routed** | audit: `AUDIT_2026-11-11.md`. Needs: mounting-hole symbols (**the schematic has none, the PCB has four**), 2 unprefixed footprint strings, F1 1 A → 1.5 A, and the BUZZ_PWM pin decision |

## 5. Next steps, in order

1. ~~Build power v4~~ **DONE.** `Power board v4.kicad_sch` exists: 0 errors, 0 warnings, netlist
   verified node-by-node. Regenerate any time with
   `/usr/bin/python3 scratch/upgoer/build_power_v4.py` (input: `scratch/upgoer/v4_design.py`).
   The two `lib_symbols` it needed (`Regulator_Switching:TPS54560BDDA`, `Transistor_FET:Q_NMOS_GSD`)
   are copied straight out of KiCad's libraries with the **parent** name fully library-qualified and
   the `_0_1` / `_1_1` sub-units left bare. **Still to do on this board: nothing in the schematic —
   its PCB is still the v2 and must be brought up to v4** (different converter, 8 servo headers,
   the load switch, the bulk caps). The COMP network, the UVLO divider and L1 are all now settled in
   `V4_BUILD_SPEC.md` §4a from TI SLVSF00.
2. ~~Main board fixes~~ **DONE.** H1-H4 added on GND (global labels — this sheet uses global
   power labels), the two unqualified footprint strings repaired, F1 → 1.5 A. Re-run with
   `/usr/bin/python3 scratch/upgoer/fix_fc.py`. **Still open on this board:** (a) **decide the
   BUZZ_PWM pin** — ribbon 46 is PD9, which has **no timer output**; `GPIO_E`/PD12/`TIM4_CH1` does;
   (b) choose an F1 part with a ≥1.5 A hold current in the 0603 body; (c) `WIO-S3` / shield items.
   ERC is 0 errors, 1 warning — the same pre-existing benign one.
3. ~~Rewrite `RIBBON_STANDARD.md`~~ **DONE as rev F.** It is now the 50-pin `FH12-50S` map with a
   verified MCU pin per signal (read back from each net via the schematic's own symbol placements),
   12 grounds, UART8 and GPIO_A–E (rev E had neither), WIO_RST/BOOT corrected from "U1 pad 53/52" to
   PB13/PB12, the 3.3 V source stated explicitly, and the `GPIO_B`-has-no-timer defect recorded.
   **Also done: the daughterboard PCB is synchronised** — U3/U4 removed and every pad net reconciled
   against the schematic (**NET DIFFERENCES: 0**, DRC shows only the unrouted ratsnest).
4. **Bring the flight controller's and the power board's PCBs up to their schematics** (the next
   job). The FC board needs U9's footprint swapped to `Package_LGA:ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y`
   (pad gap tightens to 0.15 mm — re-run DRC), D1 replaced by the RGB LED, the new **R29/R30/R31**
   and **C42** placed, and the eight loosened pads re-netted (6 × VDD, VCAP1, PC13). The power
   board's PCB is still the **v2** and needs the v4 part set. Use `pcbnew`, never a text edit of a
   footprint header, and diff every pad's net against the netlist with `diff_pads.py` afterwards.
5. **BOM / sourcing — started, NOT finished.** The **power board v4 has been fully audited
   line-by-line** and five real faults fixed: a 2 A JST PH on the 6 A pack feed; a **3-pin symbol on
   an 8-pad SO-8** putting the gate on a source pad; the **MMBT3904's base and collector swapped**;
   a **2 x 2 mm land pattern for a 3 x 3 mm TPS63060** (leads miss by ~0.46 mm per side — fatal);
   and an SS310/SMA catch diode below TI's stated peak-current rule. All detail, with citations and
   the verified DigiKey data, in `Power board servo + buzzer/SOURCING_v4.md`.
   **BLOCKER RESOLVED** — the 3.3 V rail is now the **TPS63070RNMR** (DigiKey 296-44874-1-ND, $3.37,
   **30,218 in stock**) instead of the TPS63060DSCR (0 stock, 20-week lead). Switching dies caught a
   **rail-killing fault**: the TPS63070's feedback reference is **0.8 V**, not the TPS63060's 0.5 V,
   so the inherited 56.2k/10k divider would have produced **5.30 V** on the logic rail of all three
   boards. R13 is now **31.6 kΩ** → `0.8 x (1+3.16) = 3.328 V`. L2 became TI's own XFL4020-152ME
   (1.5 µH, 4 x 4 mm, replacing a 13.45 x 12.6 mm part) and C13 became 100 nF per TI's BOM.
   KiCad has neither the symbol nor a VQFN-HR-15 footprint and TI's only CAD route (Ultra Librarian)
   is now login-gated, so both live in the project's own `PowerBoard.kicad_sym` / `PowerBoard.pretty`;
   the footprint is TI's RNM0015A geometry cross-checked against the drawing's stated dimensions.
   v4 is back to **0 errors, 0 warnings, 37/37 nets, J7 50/50**.
   **The main board and daughterboard are now audited too** — `Flight controller v2/BOM_AUDIT.md`
   and `Daughterboard GPS + Wio-S3/BOM_AUDIT.md`. Those turned up a **third won't-work fault**: the
   two 74AHCT1G125 level shifters need **4.5-5.5 V** and the daughterboard feeds them 3.3 V, so they
   were both broken *and* unnecessary (V_IO = 3.3 V makes the GNSS's I/O 3.3 V CMOS) — **removed,
   UART wired straight through**. Also: **D1 (WS2812B) marked DNP** (3.5-5.3 V part on a 3.3 V rail),
   **U9 switched to ST's own HLGA-10 land pattern**, and **F1's value now names the part**
   (Eaton PTSLR06036V150).
   **Two parts are OBSOLETE and need a substitution decision — same package, so no PCB change:**
   **LIS3MDL → LIS2MDLTR** (both `LGA 2x2 12 leads`) and **LSM6DS3TR → LSM6DSOTR or LSM6DS3TR-C**
   (all `LGA-14L 2.5x3`). Neither replacement is comfortably in stock — general MEMS shortage.
   **U1 STM32H7R3Z8T6** has a 52-week DigiKey lead; **ST's own eStore has it in stock at $8.61**.
   **Still to source:** ~30 power-board lines, and on the main board U6 APS6404L, U8 BMP581,
   J3 GCT USB4105, J11 DM3D-SF, D2 PESD5V0S2BA, Q1 DMP2035U, F1, plus the passives. Also still to
   settle: the 6 A polyfuse, the M2.5 standoffs, the Wio-S3 (**must be the -N variant, SKU
   100079384**, or the board has no antennas), and the servos (6 V or 8.4 V — decides the rail cap).
   Sourcing method: a browser and `curl` are both Cloudflare-walled, but **`web_extract` reads
   DigiKey SEARCH pages** (`/en/products/result?keywords=…`) as well as product-detail URLs — so
   five parts resolve per call and the DigiKey part number, package and price come back directly.
   Its *filter* pages are the ones that return 100 KB of navigation.
6. **Route all three boards.** Nothing is routed anywhere: **0 track segments on all three**.
   Freerouting **is now installed** (`~/.kicad-mcp/freerouting.jar`, 64 MB, Java 25 present), so
   `export_dsn` → route → `import_ses` is available — but the daughterboard and power board have no
   zones, and the main board's 32 vias and 6 zones were placed against an older layout, so re-fill
   and re-run DRC before believing any number.

## 6. Tools, scratch and traps

- Scratch: `/Users/isaac/.hermes/cache/scratch/upgoer/`
  - `kisch.py` — reads a `.kicad_sch`: symbols, pins resolved to sheet coordinates (rotation- and
    mirror-aware), labels, no-connects; writes label / no-connect blocks. **A `.kicad_sch` is one big
    root group, so every real object is one level DOWN — a scan from offset 0 finds only the root and
    silently returns zero symbols.**
  - `dump_board.py`, `check_standard.py`, `parse_net.py` / `net_report.py` (kicadsexpr netlists),
    `sch_check.py` (labels vs pins vs the ribbon map), `pdfgrep.py` (PDF text + regex windows),
    `fix_holes.py`, `daughter_fix_sym.py` / `daughter_fix_labels.py` / `daughter_add_flg04.py`,
    `sym_info.py`, `wio_pins.py`, `pins_of.py`, `verify_daughter.py`.
- `kicad-cli` is the authority: `sch erc --severity-all`, `sch export netlist --format kicadsexpr`
  (a **s-expression**, not XML), `pcb drc --severity-all`, `pcb render`.
- Use `/usr/bin/python3` — the system python has pandas, PIL and pypdf.
- **Never use a shell heredoc, and never a multi-line `python3 -c`** — both hang the terminal tool
  here and surface as a denied/timed-out command. Write a script file instead.
- Downloaded and cached: `ds14360.pdf/.txt` (STM32H7R3, with the AF table), `m10s_ds.pdf`,
  `m10s_im.pdf` (u-blox), `tps63070.pdf`, `tps63060.pdf`, `tps55288.pdf` (TI).
