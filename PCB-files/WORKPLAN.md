# vigilant-upgoer — PCB workplan and running state

**Read this first on resume.** It carries the verified facts, the decisions and where the work stopped.

## 0. CURRENT STATE — snapshot, so nothing depends on remembering

**Measured 2026-11-17 with `kicad-cli` 10.0.6 and direct s-expression parsing.** The 2026-11-11
numbers below are kept where they still hold.

**Schematics (all three are the authority now; the PCBs follow them):**

| board | ERC | notes |
|---|---|---|
| `Flight controller v2/Flight controller v2.kicad_sch` | **0 errors, 1 warning** (benign `pin_to_pin`) | the 6 floating VDD pins and VCAP1 are fixed; the 3 stale no-connects on U1.104-106 and the orphan `LED:WS2812B` definition are gone |
| `Daughterboard GPS + Wio-S3/…kicad_sch` | **0 errors, 0 warnings** | the two 74AHCT1G125 buffers are REMOVED |
| `Power board servo + buzzer/Power board v4.kicad_sch` | **0 errors, 1 warning** | the pyro circuit was **electrically wrong** (Q5-Q7 drain/source swapped, Q8 a 3-pin symbol on an 8-pad land pattern, Q9/Q8 and four pull-downs unconnected) — all fixed; the one warning is `PYRO_ARM_MCU`, a one-node net by design (the arm needs a physical jumper) |

**PCBs — state and how each was verified:**

| board | in sync with its schematic? | DRC |
|---|---|---|
| Flight controller v2 | **yes — NET DIFFERENCES: 0** (101/101 refs, 525 pads) | **104 violations, 0 errors**: 100 silkscreen, 2 `lib_footprint_mismatch` on J1/J2, 1 dangling via + 1 isolated fill (the unrouted `+3V3` plane). **273 unconnected (unrouted)**. No shorts, no mask bridges, no courtyard or edge errors |
| Daughterboard | **yes — NET DIFFERENCES: 0** (21/21 refs) | 95 unconnected (four of them the new I2C pull-ups) · 5 silkscreen warnings · nothing else |
| Power board | **yes — NET DIFFERENCES: 0** (85/85 refs, 268 pads) | **138 violations, 0 errors** (all silkscreen) · **125 unconnected (unrouted)**. Netclasses sized for the real currents (Power 2.5 mm, Power33 1.0 mm), GND zones on F.Cu, B.Cu and In1.Cu |

**The power board has no room left.** Its free space is strips of 3.0–3.5 mm; the largest free
rectangle is 29.5 × 3.0 mm. The two 470 µF electrolytics, the buzzer, the inductor and the eight
servo headers are fixed by the mechanics and cannot move. That is why the squib connectors are
2.54 mm headers, the arm interlock is a solder link, and the arm FET is an SOT-23 — see
`Flight controller v2/REVIEW_2026-11-16.md` §8.

### 0.1 Routing — started, NOT finished

**The MCP `autoroute` is unusable here and DESTRUCTIVE. Do not re-run it without a backup.**
It exports a 1020-byte stub DSN containing **zero nets**, so FreeRouting runs four attempts in five
seconds each and returns `0 nets, 0 segments, 0 vias` — and importing that empty SES **wipes every
footprint off the board** (pad count went to 210 -> 0, twice; recovered only from backups). Always
check `board pads` after any autoroute.

`route_v4.py` (mine, grid A* over both layers) is the working path. It routes ~72 of the 92
connections: best of 6 seeded orderings gives **13 nets still unrouted** (all eight PWM buses, the
I2C pair, and U2's FB33/EN33/VAUX33/PG33). **It is not shippable as-is**: its `free_own` step forces
the pad-approach window passable over other nets' copper, which produced **23 `shorting_items` and 22
`clearance`** violations. The routed attempt is preserved as
`Power board v4.routed-attempt.kicad_pcb` for the next pass.

**The root cause is the placement, not the router.** Parts sit on a 0.6 mm gap, and at 0.15 mm
clearance with a 0.25 mm trace that leaves 0.6 - 2(0.15 + 0.125) = **0.05 mm of usable channel
between adjacent parts — impassable**. Nothing can route between neighbours, which is why the same
nets fail under every ordering. Raising the gap to 1.4 mm fixes the channels but then LS1 (12.59 mm)
and C16 no longer fit on the board at all.

**Recommended fixes, in order:** (1) make the power board **4-layer like the main board** — two
inner planes free both outer layers for routing and match the user's stated standard; (2) or lay the
board out by hand with deliberate routing channels instead of packing; (3) tighten `free_own` so the
approach window cannot cross another net's copper, before the router's output is trusted.

**The verify loop to reuse** (this is what caught every fault so far):
`diff_pads.py <board.kicad_pcb> <netlist>` → must read **NET DIFFERENCES: 0**;
`kicad-cli sch erc --severity-all`; `kicad-cli pcb drc --severity-all`.
**A DRC comparison is only valid against a baseline run with the SAME `.kicad_pro`** — a board copied
into the scratch dir has no project and silently falls back to default rules.

**Traps that have already bitten, and their fixes:**
- `K.labels()` in `kisch.py` returns **global** labels too — re-emitting a label set as local demotes
  every global power label (the FC sheet has 209). **Always preserve each label's `kind`.**
- `pcbnew.SaveBoard` writes the project design rules back from memory — **re-apply the four values
  (0.35 / 0.18 / 1 / 0.15) after every board save** and re-read them before trusting a DRC.  This
  one has now fired for real: a save reset them to 0.5 / 0.25 / 2 / 0.0, and because the defaults are
  STRICTER the DRC then showed a phantom `starved_thermal`, 14 `hole_clearance` and 13
  `copper_edge_clearance`.  `set_rules.py` rewrites and verifies them.
- Zones hold **stale fills**; adding parts then reading DRC reports phantom `clearance` and
  `solder_mask_bridge` items until `ZONE_FILLER.Fill()` is run.
- A part's position must be checked for **its own extent** against the board edge and against other
  **courtyards**, not just its centre against other pads.
- **Never** `python3 -c` or a shell heredoc in `terminal()` — both hang. Write a script file.
- `write_file` with a very large body times out the stream; **write in chunks and append with `patch`**.

**Immediate next actions, in order:** (1) power board PCB to v4 — it has 0 tracks and 0 zones, so the
cleanest route is to strip its footprints and place the v4 set against the netlist, keeping the
outline, holes and board setup; (2) route all three boards (nothing is routed anywhere); (3) close
the BOM gaps in §5 and the ribbon doc.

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
| **Power board v4** | **0 errors, 1 warning** ✓ (the warning is the one-node `PYRO_ARM_MCU` net, which is the point of the jumper interlock) | **85 parts, all netted**, 0 tracks, 3 zones; **the 26 pyro parts are on the board but not placed** | the pyro circuit was fixed in `v4_design.py` and the sheet regenerated (`build_power_v4.py`); `sync_schematic_to_board` added the 26 parts with 256 pads netted and moved nothing |
| **Flight controller v2** | 0 errors, 1 benign warning | 0 tracks, 32 vias, 4 zones; **not routed** | audit: `AUDIT_2026-11-11.md`; review + fixes: `REVIEW_2026-11-16.md` §8. Still open: the BUZZ_PWM pin decision, the HSE crystal, and U9's three internal clearance items |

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
   zones, and the main board's 32 vias and 4 zones were placed against an older layout, so re-fill
   and re-run DRC before believing any number.
7. **The power board's pyro parts are placed** (2026-11-17) — 85 parts, 268 pads, 0 net
   differences, 0 DRC errors. What the board's area forced: 2.54 mm squib headers instead of the
   2 A JST PH, a solder link for the arm interlock, an SOT-23 arm FET, and the buzzer back on
   ribbon pin 46. **If the JST PH is wanted, the power board needs a layout revision** — its area is
   exhausted.
8. **Decide the buzzer's pin** — done: ribbon 46, on/off only, active buzzer
   (`RIBBON_STANDARD.md` §3.4). Pin 49 (`GPIO_E`/`TIM4_CH1`) is free if a tone is ever wanted.
9. ~~**Decide the HSE crystal**~~ **DONE (2026-11-17).** X1 16 MHz, CL = 8 pF
   (`Crystal_SMD_3215-2Pin_3.2x1.5mm`) on U1's PH0/PH1 with C43/C44 10 pF
   (`CL = 10·10/20 + 3 pF = 8 pF`). The board had **no clock reference at all** and USB FS cannot
   run from the internal oscillator (HSI48 is ±1 %, USB needs ±0.25 %). Making room moved C2, R17
   and C22; R17 (the SPI1_NSS pull-up) is now 7 mm from U1.

11. **The power board's squib connectors are the specified 2 A JST PH again** (2026-11-18).
    The vertical PH is 6.99 x 5.59 mm and the old arrangement had no room for it, so the board was
    **re-laid-out by function**: battery input left, main buck centre, servo output bottom by the
    headers, 3.3 V rail top by the ribbon, buzzer left, and the whole pyro block on the right with
    its three connectors in a column on the right edge.  Two gains beyond the connector: the pyro
    electronics are one block instead of scattered, and the signal copper fell **332 mm, 22 %**
    (1485.2 -> 1153.1 mm).  `SERVO_EN` is the one net the re-layout made worse (+26.6 mm).
10. **All three boards re-placed** (2026-11-17): the signal-net copper came down by 120 mm on
   the flight controller (3486 → 3367), 46 mm on the daughterboard (858 → 812), and the power
   board's 19 movable parts were pulled out of the corners they landed in when they were first
   added. The connectors, mounting holes, modules and servo headers did not move - the mechanics
   fixes them.

## 5.1 New decisions, 2026-11-17

- **D5 — the pyro squib switches were rewired, not just relabelled.** Q5/Q6/Q7 (AO3400A, `1 = G,
  2 = S, 3 = D`) had the squib's low side on the *source* and the drain floating, so the switch
  could never have fired. The source now goes to ground and the drain carries the squib.
- **D6 — Q8 is an AO3401A in SOT-23** (`Transistor_FET:Q_PMOS_GSD`, 1 = G, 2 = S, 3 = D). It was an
  AO4407A on an 8-pad SO-8 land pattern with a 3-pin symbol — the gate was on a source pad and
  pads 4–8 floated. The SOIC-8 pattern also does not fit the board (7.49 × 5.49 mm, and the
  board's free space is strips of 3.0–3.5 mm).
- **D7 — the arm chain is closed through a real net.** Q8's gate is pulled up to the pack by R30
  (so the arm P-FET is OFF by default); Q9's drain pulls it down, and Q9's gate is driven from
  R32 behind the J24 link with R31 as the pull-down. `PYRO_ARM_ON` is the new net for it.
- **D8 — the node's own MCU interface is J25** (1x03: FIRE1, FIRE2, FIRE3). The fire commands had
  no source at all before, which is why ERC called them dangling.
- **D9 — the three squib connectors are 2.54 mm vertical headers**, not JST PH. The JST PH footprint
  is 6.9 × 5.5 mm and the board has no 6 × 5 mm hole. **This changes the harness.**
- **D10 — the arm interlock is a solder link** (J24, a 0603-sized footprint) rather than a header:
  the board has room for four headers and the design needed five, and a link that has to be soldered
  is harder to defeat by accident than a shunt that can be plugged and unplugged.
- **D13 — the daughterboard's GNSS I2C gets 4.7 kohm pull-ups** (R4, R5) to +3V3_RAW: the
  receiver's own pull-ups are only 8-40 kohm and the bus ran on them alone.
- **D12 — the flight controller gets an HSE crystal.** X1 16 MHz (CL = 8 pF) on PH0/PH1 with two
  10 pF load capacitors. USB FS cannot run from the internal oscillator, and FDCAN wants a real
  reference. The sheet also had leftover wires tying PH0/PH1 to GND, hidden by their no-connect
  flags.
- **D11 — the buzzer is back on ribbon pin 46** (`GPIO_B`), on/off only, active buzzer — the option
  `RIBBON_STANDARD.md` §3.4 always left open. It saves a header on a board whose area is
  exhausted, and pin 49 (`TIM4_CH1`) stays free for a future PWM buzzer.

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
