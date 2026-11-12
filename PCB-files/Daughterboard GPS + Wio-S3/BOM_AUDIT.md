# Daughterboard GPS + Wio-S3 — BOM audit, 2026-11-11

Same method as the power board's `SOURCING_v4.md`: every part's package and ratings checked against
its own manufacturer data, not against the previous notes. Prices/stock are what DigiKey showed on
**2026-11-11** and they move.

## 1. Findings

### 1.1 **The two level shifters could not work, and were not needed — removed**  (fixed)

`U3` and `U4` were 74AHCT1G125 buffers powered from the 3.3 V rail. **The 74AHCT1G125 needs
4.5–5.5 V.**

| source | says |
|---|---|
| TI, SN74AHCT1G125DBVR product page | `4.5V~5.5V` |
| Nexperia product table, 74AHCT1G125GW | `4.5 - 5.5` |

On a 3.3 V supply the part is outside its operating range, so the GNSS↔Wio UART was never going to
pass through it reliably. `DESIGN.md` §3 chose them believing "TSSOP-5 is the same body as SOT-23-5"
— **it is not**: Nexperia's own package data gives TSSOP5 (SOT353-1) as **2 mm × 1.25 mm at
0.65 mm pitch**, where SOT-23-5 is 2.9 × 1.6 mm at 0.95 mm pitch. So the footprint was wrong for a
`-GW` part as well as the supply being wrong.

But the shifters were never required. u-blox UBX-20035208: *"All the PIOs are supplied by V_IO. So
all voltage levels of the PIOs are related to V_IO supply voltage"* — and this board ties **V_IO
(U1 pin 7) to the 3.3 V rail**, so the receiver's I/O is **3.3 V CMOS**: `V_ih = 0.68 × V_IO =
2.24 V`, `V_oh = V_IO − 0.4 = 2.9 V` minimum. The ESP32-S3 is 3.3 V too, with `V_ih ≈ 0.75 × 3.3 =
2.475 V`, so 2.9 V of drive clears it with **~425 mV of margin**. `DESIGN.md` §2's claim that the
receiver's I/O is "1.8 V CMOS" regardless of VCC_IO is what put the buffers there.

**Both removed and the UART wired straight through.** Verified in the exported netlist:
`GNSS_TXD = U1.2 (TXD) + U2.8 (GPIO44/UART0_RX)` and `GNSS_RXD = U1.3 (RXD) + U2.7
(GPIO43/UART0_TX)`; the `WIO_TX`/`WIO_RX` nets are gone. **ERC 0 errors, 0 warnings** afterwards,
and the BOM drops from 13 lines to 12. This also removes the U3 output-enable polarity bug
(`REVIEW_2026-11-11.md` §1.3) that the buffers had.

### 1.2 If a buffer is ever wanted back, the part must be named

The `74xGxx:74AHCT1G125` KiCad symbol has an **empty Footprint field**, which is why nothing caught
the mismatch — my cross-check could not compare it against a library pairing. Two orderable options:

| part | package | fits which footprint |
|---|---|---|
| **SN74AHCT1G125DBVR** (Texas Instruments) | **SOT-23-5** | the SOT-23-5 footprint this board already carried |
| 74AHCT1G125GW (Nexperia) | TSSOP5 / SOT353-1, 2 × 1.25 mm, 0.65 mm pitch | `Package_TO_SOT_SMD:SOT-353_SC-70-5` |

DigiKey: TI **SN74AHCT1G125DBVR** at `/products/detail/texas-instruments/SN74AHCT1G125DBVR/376028`,
SOT-23-5. Mouser showed 87,520 in stock. **Not fitted** — recorded only in case a level shift is
wanted for margin.

## 2. Checked and correct

| ref | part | checked |
|---|---|---|
| U1 | MAX-M10S | 18-pad LCC; footprint `RF_GPS:ublox_MAX` is KiCad's own pairing for the `RF_GPS:MAX-M10S` symbol, and both are 18 pads. **Supply 3.0–3.6 V** (Seeed/u-blox), so `+3V3_RAW` at 3.3 V is right |
| U2 | Wio-S3 | 39 pins / 39 pads. 38-pin SMT module, 21.6 × 16.5 × 3.3 mm; pin 39 is an extra GND pad. **Feed is 3.0–3.6 V — there is NO 5 V pin**, so `DESIGN.md` §3's "the Wio-S3 accepts 5 V on its 5 V pin" describes something that does not exist (the wiring implemented is correct) |
| J1 | FH12-50S-0.5SH | 50 contacts + 2 mounting pads = 52, so the pad count matches |
| J2 | U.FL-R-SMT-1 | 2 + 1 shield |
| J3 | 2×10 header | 20/20 |
| SW1 | TL3342 | 4 pads for 2 nodes, as the part has |
| C3, C4 | 10 µF **0805** | on the 3.3 V rail — any 10 V+ X5R/X7R works ✓ |
| C1, C2, C6 | 100 nF **0402** | ✓ |
| C5 | 1 µF 0603 | the Wio's EN RC, per the ESP32-S3 requirement of 10 k + 1 µF ✓ |
| R1–R3 | 10 k 0402 | EN pull-up / level-shifter / BOOT pull-up ✓ |
| H1–H4 | M2.5 plated | on GND, 40 × 40 mm, identical to the other two boards |

## 3. Still to source

**U2 must be the no-IPEX variant — Seeed SKU 100079384 "Wio-S3-N"** (or the board has no antennas,
since pins 18 and 37 are its antenna pads and are deliberately no-connected here). Seeed direct; not
on DigiKey or JLCPCB.

Not yet sourced on DigiKey: **U1 MAX-M10S-00B-01** (u-blox), J1 FH12-50S-0.5SH, J2 U.FL-R-SMT-1,
J3 2×10 header, SW1 TL3342, and the passives.

## 4. Remaining open items (unchanged from `REVIEW_2026-11-11.md` §3)

`VCC_RF` shorting its internal ferrite bead; `LNA_EN` wired to a GPIO; the GNSS I²C having no
pull-ups of its own; `V_BCKP` giving only ~62 ms of backup; and the Wio-S3 variant. Plus the
readability pass (§2a there) — J1's label column still collides with U1's pin column.
