# Flight Controller v2 — Ribbon Interface Standard (rev E)

**This file is the interface contract.** Any other board that plugs into J1 or J2 must match it exactly.
Both connectors are **electrically identical**.

**rev E change:** the ESP/Wio-S3 link is carried on the ribbon. USART3 (console/telemetry), WIO_RST and
WIO_BOOT move onto it from the J5 header. To pay for those 4 signals the ground conductors interleaved
between the power pins are given up — a GND conductor serves the whole net, so the grounds placed among
the signals already carry the supply return. PWM1–8 are kept (no intra-group grounds: push-pull,
low-impedance). SPI2 gains interleaved grounds so SCK is guarded on both sides.

## 1. Connector
| Item | Value |
|---|---|
| Part | **Hirose FH12-40S-0.5SH** (40-position, 0.5 mm pitch, 1-row, horizontal FPC/FFC receptacle) |
| Ref on this board | J1 and J2, both on the fore edge, stacked |
| Mating cable | 40-way FPC/FFC, 0.5 mm pitch, same-side contacts (verify against the FH12 drawing) |
| Contact rating | 0.5 A per contact (Hirose FH12 series) |
| Orientation | Pin 1 is at the **left** end of J1 and the **right** end of J2 as drawn |
| Cable egress | At the rotation that keeps the pads on the board, both receptacles' mouths face inboard/aft — see §5. |

## 2. Pinout (identical on J1 and J2) — **rev E**
| Pin | Signal | MCU pin | Type / note |
|---|---|---|---|
| 1 | GND | — | return / end guard |
| 2 | +3V3 | — | **power in** to this board |
| 3 | +3V3 | — | power in |
| 4 | +3V3 | — | power in |
| 5 | +3V3 | — | power in |
| 6 | GND | — | return |
| 7 | CAN1_TX | PA12 | 3.3 V **logic** — transceiver must be on the far board |
| 8 | CAN1_RX | PA11 | 3.3 V logic |
| 9 | GND | — | guard |
| 10 | SPI2_SCK | PA9 | ≤ 25 MHz recommended (see §4) |
| 11 | GND | — | guard — SCK now has grounds on both sides |
| 12 | SPI2_MOSI | PB15 | |
| 13 | SPI2_MISO | PB14 | |
| 14 | GND | — | guard between MISO and CS |
| 15 | SPI2_CS1 | PA4 | software NSS — "primary" instrument |
| 16 | SPI2_CS2 | PB0 | software NSS — "secondary" instrument |
| 17 | GND | — | guard |
| 18 | I2C1_SCL | PB6 | 3.3 V, open-drain — pull-ups on the far board, ≤ 400 kHz |
| 19 | I2C1_SDA | PB7 | ditto |
| 20 | GND | — | guard |
| 21 | UART4_TX | PB9 | ribbon "UART1" |
| 22 | UART4_RX | PB8 | |
| 23 | UART7_TX | PM9 | ribbon "UART2" |
| 24 | UART7_RX | PM8 | |
| 25 | GND | — | guard |
| 26 | USART3_TX | U1 pad 50 | **ESP/Wio-S3 console — moved off J5** |
| 27 | USART3_RX | U1 pad 51 | ESP console |
| 28 | WIO_RST | U1 pad 53 | ESP reset (R18 pull is on this board) |
| 29 | WIO_BOOT | U1 pad 52 | ESP boot strap |
| 30 | GND | — | guard |
| 31 | GPIO_ID_A | PA15 | board-sense strap |
| 32 | GPIO_ID_B | PA10 | board-sense strap |
| 33 | PWM1 | PA0 / TIM2_CH1 | ESC bank 1 |
| 34 | PWM2 | PA1 / TIM2_CH2 | ESC bank 2 |
| 35 | PWM3 | PA2 / TIM2_CH3 | ESC bank 3 |
| 36 | PWM4 | PA3 / TIM2_CH4 | ESC bank 4 |
| 37 | PWM5 | PB4 / TIM3_CH1 | |
| 38 | PWM6 | PB5 / TIM3_CH2 | |
| 39 | PWM7 | PM5 / TIM1_CH4N | |
| 40 | PWM8 | PA8 / TIM1_CH1 | |

Totals: **4 × +3V3** (2,3,4,5), **9 × GND** (1,6,9,11,14,17,20,25,30), **27 signals**
(2× CAN, 5× SPI2, 2× I²C, 2× UART4, 2× UART7, 2× USART3, WIO_RST, WIO_BOOT, 2× GPIO_ID, 8× PWM).
4 + 9 + 27 = 40.

## 3. Power
- **3.3 V enters this board only through the ribbon** (4 conductors per connector). There is **no
  on-board regulator**; the board cannot power itself.
- Peak budget: **≥ 500 mA** (Wio-S3 Wi-Fi TX measured up to 349 mA at 3.3 V, plus the MCU and memories).
  Four supply conductors carry it; the interleaved signal grounds share the return path.
- **Do not back-feed:** USB-C VBUS on this board is sensed only (100 k/100 k divider to PM14) and is never
  tied to +3V3.
- All ribbon logic is **3.3 V**. None of these signals are 5 V tolerant.

## 4. Signal-integrity notes / caveats
1. **J1 and J2 are identical**, so SPI2 (and the UARTs) present **two stubs** — a T-junction. Use only one
   SPI instrument at a time, and keep SPI2_SCK ≤ ~10–25 MHz. If two SPI boards must run simultaneously,
   reconsider the shared-connector decision.
2. **CAN is not differential on this cable.** Pins 7/8 carry the MCU's FDCAN TX/RX logic; the CAN
   transceiver and the 120 Ω termination must live on the far board, and the stub from MCU to ribbon is
   single-ended. If a CAN transceiver is ever added on this board, repurpose pins 7/8 for CAN_H/CAN_L.
3. PWM1–8 are contiguous with **no interleaved grounds** (deliberate: push-pull, low-impedance, 50–400 Hz).
   If **DShot** (up to ~1.2 Mbit/s) is used, prefer the servo-board approach (PCA9685 on I2C1).
4. Grounds are deliberately distributed among the signals rather than clustered at the power pins.
5. I2C1 is reserved for a future PCA9685 servo driver (8–10 servo outputs); the ribbon already carries it.

## 5. Cable egress
Both FH12 receptacles mount at the fore edge with the contact/mouth face on the inboard side (this
footprint's pads and opening are on the same face, so the rotation that keeps the pads on the board puts
the mouth aft). Each ribbon therefore needs a designed turn shortly after leaving its connector — J1's
within the ~3.4 mm slot between the two shells, J2's before U1's north pad row. Confirm the enclosure
allows those bends; the alternative considered was one ribbon per edge.

## 6. Revisions
| Rev | Change |
|---|---|
| rev A | Initial invented pinout (SPI2 at 19–23, I2C at 17/18, GND at 16/24). |
| rev B | Grounds interleaved for SPI2 and I2C; SPI2 → 12–16; I2C → 18/19; UART4 → 21/22; UART7 → 23/24; GND → 1,3,5,7,11,17,20. |
| rev C | Expanded to 40 pins (FH12-40S-0.5SH); 8 PWM; grounds interleaved between all high-speed groups; CAN → 10/11; SPI2 → 13–17; I2C → 19/20; UART4 → 22/23; UART7 → 25/26; PWM1–4 → 28/29/31/32; PWM5–8 → 34/35/37/38; GPIO_ID → 39/40. |
| rev D (draft, superseded) | Moved the ESP signals onto the ribbon by trimming PWM to four. |
| **rev E** | ESP link on the ribbon: USART3 → 26/27, WIO_RST → 28, WIO_BOOT → 29. Power-block grounds given up to pay for them; SPI2 re-spaced with grounds at 11 and 14 (SCK guarded both sides). +3V3 → 2–5; GND → 1,6,9,11,14,17,20,25,30; GPIO_ID → 31/32; PWM1–8 → 33–40. Implemented in `Flight controller v2.kicad_sch`; verified — KiCad's netlister reads all 80 J1/J2 pins as rev E and ERC stays at its single benign warning. |
