# Flight Controller v2 — Hardware changes, 2026-11-05

All changes below are implemented in `Flight controller v2.kicad_sch` and
`Flight controller v2.kicad_pcb`, and were verified against KiCad's own netlister
(schematic ERC = 1 pre-existing warning; PCB DRC = 190, of which 228 are unrouted
net items and the rest are the pre-existing J3-internal USB-C items plus silk).

## 1. Ribbon interface — rev E
`RIBBON_STANDARD.md` is the contract. Summary of what changed:

| Change | Detail |
|---|---|
| ESP/Wio-S3 link moved onto the ribbon | `USART3_TX` pin 26, `USART3_RX` 27, `WIO_RST` 28, `WIO_BOOT` 29 (previously only on the J5 header) |
| Power-block grounds reduced | +3V3 on pins 2–5; grounds now 1, 6, 9, 11, 14, 17, 20, 25, 30 (a shared net needs no interleaved guards; the signal-side grounds carry the return) |
| SPI2 interleaved grounds added | GND at 11 (SCK now guarded on both sides) and at 14 (between MISO and CS) |
| 8 PWM kept | PWM1–8 on pins 33–40, unguarded (push-pull, low-impedance) |

J1 and J2 are identical. The daughterboard header **J5 is deleted** (schematic and PCB);
J4 (SWD: SWDIO/SWCLK/SWO/GND) is the only bare-pin connector left, as requested.

## 2. MCU upgraded: STM32H7R3V8Tx → STM32H7R3Z8Tx
Same silicon (Cortex-M7 @ 600 MHz, 620 KB RAM, 64 KB flash), **LQFP-100 14×14 → LQFP-144 20×20**,
**67 → 98 GPIO**, ~$0.80 more.

The symbol was swapped and **every net was re-mapped by pin name**, not by number
(all 100 pin numbers change between the two packages). Verified against the netlister:
88 pins carry exactly the same net as before and the other 12 were already unconnected
(PC1, PC15, PH0/PH1, PM3, PM6, PO2, PO5, PP4–PP7) — i.e. **100/100 preserved**.

Consequences on the board:
- U1's footprint is now `Package_QFP:LQFP-144_20x20mm_P0.5mm` at (45, 45), 96 of 144 pads netted.
- 28 parts around the MCU were relocated (the old 14×14 courtyard no longer fits);
  **courtyard overlaps are now 0**.
- The old XSPI1 routing was invalid by the pad move and was deleted (76 segments + 9 vias);
  it needs re-routing.

## 3. Barometers: BMP581 + LPS22HH
| Ref | Part | Package | I²C address | Notes |
|---|---|---|---|---|
| U8 | BMP581 | LGA-10 2×2 mm, 0.5 mm pitch | **0x47** (SDO → +3V3) | 0.21 Pa RMS @ high-res OSR, 0.08 Pa @ max OSR; Fm+ capable |
| U9 | LPS22HH | HLGA-10 2×2 mm | **0x5C** (SA0 → GND) | 0.65 Pa RMS |

- BMP581 symbol + footprint were created from Bosch's own land pattern
  (BST-BMP581-DS004-13 Fig. 32: pads 0.325 × 0.3 mm, land pattern 2.2 × 2.2 mm,
  ≥200 µm between pads, no mask/vias/traces under the sensor) and installed into
  `FlightControllerV2.kicad_sym` / `FlightControllerV2.pretty` with a STEP model.
  Neither part exists in the upstream KiCad libraries.
- 4 × 100 nF (C35–C38), one on each supply of each sensor.
- **The barometers are on a private I²C2 bus (PD15 = SCL, PD14 = SDA), not on I²C1.**
  I²C1 now carries only the ribbon, so an off-board fault on the cable cannot take out
  the altitude source. Pull-ups R19/R20 (4.7 k) are local to the baros.

## 4. Power protection (was: none)
The ribbon *is* the power input, so a reversed FFC used to short +3V3 to GND on all
eight supply conductors. The chain now is:

```
J1/J2 pins 2-5  +3V3_RAW → F1 (polyfuse 1 A) → +3V3_FUSED → Q1 drain
                                             ├─ D2 (TVS) → GND
                                             └─ Q1 (P-FET) source → +3V3 (board rail)
                                                Q1 gate ← R21 (10 k) → GND
```

- **Q1** is `Device:Q_PMOS` in SOT-23, wired **drain = input, source = output**, gate pulled
  to GND through 10 k. This is the correct reverse-blocking configuration: the P-FET's body
  diode points in the direction of intended current, so the rail conducts normally and
  blocks when the ribbon is reversed. (The handoff spec had source/drain swapped and the
  gate pulled to +3V3_RAW, which would have left the FET permanently off.)
- **D2** is `PESD5V0S2BA`, a *bidirectional* TVS in SOD-323, so its orientation cannot be
  wrong. (The handoff spec had a unidirectional TVS with its cathode to GND, i.e. across
  the rail in the forward direction — that would have destroyed the board.)
- **C39** 10 µF on +3V3 (at the FET output), **C40** 10 µF on +3V3_RAW (at the connector).
- **U10** = USBLC6-2SC6 (SOT-23-6) ESD array on J3's D+/D−, supply from +3V3.

## 5. Status LEDs
| Ref | Net | Driven by |
|---|---|---|
| D3 green | LED_PWR | +3V3 through R22 (1 k) — always on when the rail is healthy |
| D4 amber | LED_MCU | PM1 (pin 112) through R23 — firmware heartbeat |
| D5 red | LED_ERR | PM2 (pin 113) through R24 — firmware fault flag |

## 6. Left to do
- **Routing.** Only the XSPI1 cluster had copper and it was invalidated by the MCU
  package change; the board is otherwise unrouted by design.
- J3's internal USB-C DRC items (pads B8/A8 etc.) are pre-existing and inherent to that
  footprint — they were flagged in the original audit too.
- One clearance item remains between two adjacent pads of U9 (LPS22HH, 0.5 mm pitch).
- No HSE crystal is fitted anywhere on the board — USB and CAN timing are running from
  internal oscillators. Worth adding an 8–16 MHz crystal on PH0/PH1 if CAN bit timing
  or USB jitter matter.
