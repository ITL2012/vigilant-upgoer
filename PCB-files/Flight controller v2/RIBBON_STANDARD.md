# Flight Controller v2 — Ribbon Interface Standard (rev G)

**This file is the interface contract.** Any board that plugs into J1 or J2 must match it exactly.
**J1 and J2 are electrically identical** — all 50 nets are the same on the same pin numbers — so a
daughterboard works in either.

> **rev G adds the power board's pyro control interface.** Pin 42 (`UART8_TX`) carries
> `PYRO_ARM_MCU`, pin 43 (`UART8_RX`) carries `FIRE3_MCU`, pin 47 (`GPIO_C`) carries
> `FIRE1_MCU`, and pin 48 (`GPIO_D`) carries `FIRE2_MCU`. Pin 49 (`GPIO_E`/`TIM4_CH1`)
> remains free for a future PWM buzzer. These assignments leave the main-board net names
> unchanged; the power board labels the signals by their local functions.
>
> The 50-pin map below was read back out of the design with `kicad-cli sch export netlist`.
> Earlier revisions are retained for history at the end of this document.

## 1. Connector

| Item | Value |
|---|---|
| Part | **Hirose FH12-50S-0.5SH** — 50 position, 0.5 mm pitch, 1 row, horizontal FPC/FFC receptacle |
| Footprint | `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal` (50 signal pads + 2 mechanical) |
| Refs on this board | **J1** at (45.000, 19.52), rotation 180 — the top edge · **J2** at (45.000, 70.5), rotation 0 — the bottom edge. Both lie on the board's vertical centre line |
| Mating cable | 50-way FPC/FFC, 0.5 mm pitch. **Check the contact-side against the FH12 drawing** — same-side vs opposite-side contacts decides whether the cable needs a twist |
| Contact rating | **0.5 A per contact** (Hirose FH12 series). See §4.1 for what that means for power |
| Board outline | both connectors sit ~3.9 mm inside the 66 mm circle's top and bottom flats |

## 2. Pinout — identical on J1 and J2 (rev F)

The MCU column is the pin on this board's STM32H7R3Z8T6 (U1) that the net reaches; it is what a
daughterboard has to be compatible with, not a suggestion.

| Pin | Signal | MCU pin | Note |
|---|---|---|---|
| 1 | GND | (VSS) | return / end guard |
| 2 | **+3V3_RAW** | — | **power in** to every board except the power board |
| 3 | **+3V3_RAW** | — | power in |
| 4 | **+3V3_RAW** | — | power in |
| 5 | **+3V3_RAW** | — | power in |
| 6 | GND | (VSS) | return |
| 7 | CAN1_TX | **PA12** (U1.94) | 3.3 V **logic** — the transceiver and the 120 Ω termination must be on the far board |
| 8 | CAN1_RX | **PA11** (U1.93) | 3.3 V logic |
| 9 | GND | (VSS) | guard |
| 10 | SPI2_SCK | **PA9** (U1.91) | keep ≤ 10–25 MHz — see §5.1 |
| 11 | GND | (VSS) | guard — SCK is guarded on both sides |
| 12 | SPI2_MOSI | **PB15** (U1.78) | |
| 13 | SPI2_MISO | **PB14** (U1.77) | |
| 14 | GND | (VSS) | guard between MISO and CS |
| 15 | SPI2_CS1 | **PA4** (U1.32) | software NSS — "primary" instrument |
| 16 | SPI2_CS2 | **PB0** (U1.38) | software NSS — "secondary" instrument |
| 17 | GND | (VSS) | guard |
| 18 | I2C1_SCL | **PB6** (U1.143) | 3.3 V, open-drain — **pull-ups live on the far board**, ≤ 400 kHz |
| 19 | I2C1_SDA | **PB7** (U1.144) | ditto |
| 20 | GND | (VSS) | guard |
| 21 | UART4_TX | **PB9** (U1.2) | ribbon "UART1" |
| 22 | UART4_RX | **PB8** (U1.1) | |
| 23 | UART7_TX | **PM9** (U1.122) | ribbon "UART2" |
| 24 | UART7_RX | **PM8** (U1.121) | |
| 25 | GND | (VSS) | guard |
| 26 | USART3_TX | **PB10** (U1.73) | ESP/Wio-S3 console — **rev F correction**: rev E said "U1 pad 50" |
| 27 | USART3_RX | **PB11** (U1.74) | ESP console — rev E said "U1 pad 51" |
| 28 | WIO_RST | **PB13** (U1.76) | ESP reset; the pull-up is on this board — rev E said "U1 pad 53" |
| 29 | WIO_BOOT | **PB12** (U1.75) | ESP boot strap — rev E said "U1 pad 52" |
| 30 | GND | (VSS) | guard |
| 31 | GPIO_ID_A | **PA15/JTDI** (U1.97) | board-sense strap |
| 32 | GPIO_ID_B | **PA10** (U1.92) | board-sense strap |
| 33 | PWM1 | **PA0** / TIM2_CH1 (U1.26) | servo 1 (on the power board) |
| 34 | PWM2 | **PA1** / TIM2_CH2 (U1.27) | servo 2 |
| 35 | PWM3 | **PA2** / TIM2_CH3 (U1.28) | servo 3 |
| 36 | PWM4 | **PA3** / TIM2_CH4 (U1.29) | servo 4 |
| 37 | PWM5 | **PB4** / TIM3_CH1 (U1.135) | servo 5 |
| 38 | PWM6 | **PB5** / TIM3_CH2 (U1.136) | servo 6 |
| 39 | PWM7 | **PM5** / TIM1_CH4N (U1.118) | servo 7 |
| 40 | PWM8 | **PA8** / TIM1_CH1 (U1.90) | servo 8 |
| 41 | GND | (VSS) | **rev F**: rev E stopped its ground list at 30 and had nothing here |
| 42 | UART8_TX | **PE1** (U1.141) | **`PYRO_ARM_MCU`** on the power board |
| 43 | UART8_RX | **PE0** (U1.140) | **`FIRE3_MCU`** on the power board |
| 44 | GND | (VSS) | guard |
| 45 | GPIO_A | **PD8** (U1.65) | **`SERVO_EN`** on the power board — high turns the servo rail on |
| 46 | GPIO_B | **PD9** (U1.66) | **`BUZZ_PWM`** on the power board — **this pin has no timer, see §3.4** |
| 47 | GPIO_C | **PD10** (U1.67) | **`FIRE1_MCU`** on the power board |
| 48 | GPIO_D | **PD11** (U1.68) | **`FIRE2_MCU`** on the power board |
| 49 | GPIO_E | **PD12** (U1.71) | spare, and the only one of these five with a free timer (TIM4_CH1) |
| 50 | GND | (VSS) | end guard |

**Totals: 4 × +3V3_RAW (2–5), 12 × GND (1, 6, 9, 11, 14, 17, 20, 25, 30, 41, 44, 50), 34 signals.**
4 + 12 + 34 = 50. (Rev E said 4 + 9 + 27 = 40.)

## 3. Power — where the 3.3 V actually comes from

This is the part rev E got structurally wrong, and it matters because two boards depend on it.

### 3.1 The ribbon carries a regulated 3.3 V, sourced by the POWER BOARD

Nothing on the flight controller produces 3.3 V. Its power path is:

```
J1/J2 pins 2,3,4,5   +3V3_RAW
   -> F1  polyfuse 1.5 A (Eaton PTSLR06036V150)
   -> +3V3_FUSED   with D2 (PESD5V0S2BA, bidirectional TVS) to GND
   -> Q1  P-FET reverse block, gate through R21 to GND
   -> +3V3         the board's one rail
```

**There is no regulator anywhere in that chain**, so pins 2–5 must already be 3.3 V. The board that
supplies it is the **servo power board**, whose `TPS63070RNMR` buck-boost regulates its own 2S pack
up to 3.3 V and drives exactly these four conductors (see
`Power board servo + buzzer/V4_BUILD_SPEC.md` §10.3 and `DESIGN.md` §10.3).

**The consequence to accept knowingly: the flight controller and the daughterboard cannot run
without the power board.** USB-C on this board is *sense only* — VBUS reaches R15/R16 (a 100 k/100 k
divider into PM14) and is never tied to the rail — so there is no USB bring-up path.

The alternative, if that is unacceptable, is a buck on this board fed from a *raw* rail instead,
which then also needs a regulator on the daughterboard.

### 3.2 Current, and why four conductors is enough

The whole stack's 3.3 V budget is **536 mA typical / 1093 mA maximum** (the flight controller alone
is 408 / 698 mA; the daughterboard 128 / 395 mA). Four conductors share that:

**1093 mA ÷ 4 = 273 mA per conductor, against the FH12's 0.5 A per contact — 55 % of rating.**

The twelve ground conductors carry the return between them, which is far more than the return needs.

### 3.3 Do not back-feed

Never tie a board's own supply into pins 2–5 while another board is driving it. On this board that
would forward-bias past F1 and Q1 into the power board's output.

All ribbon logic is **3.3 V** and **none of these signals is 5 V tolerant**.

### 3.4 **`GPIO_B` (pin 46) has no timer — the buzzer is on/off only**  (decided 2026-11-17)

`GPIO_A`..`GPIO_E` are **PD8, PD9, PD10, PD11, PD12**, and the alternate-function table in DS14360
gives them:

| ribbon pin | net | MCU pin | timer-capable alternate functions |
|---|---|---|---|
| 45 | GPIO_A | PD8 | — (`SERVO_EN` is a static enable, so this is fine) |
| **46** | **GPIO_B** | **PD9** | **none.** `USART3_RX, FMC_SDCLK, LCD_R1, EVENTOUT` only |
| 47 | GPIO_C | PD10 | `TIM1_CH4` — but TIM1 already carries PWM7 (PM5/TIM1_CH4N) and PWM8 (PA8/TIM1_CH1), so a buzzer here would be locked to the servo frame rate |
| 48 | GPIO_D | PD11 | `TIM1_ETR` — a trigger **input**, not an output |
| **49** | **GPIO_E** | **PD12** | **`TIM4_CH1`** — TIM4 is otherwise unused on this board |

**The decision: the buzzer stays on pin 46 and is an ON/OFF signal only.** PD9 cannot make a tone,
so **LS1 on the power board must be an ACTIVE (self-oscillating) buzzer** — it makes its own
noise and the MCU only turns it on and off. Pin 49 (`GPIO_E`/`TIM4_CH1`) is therefore free for a
future PWM buzzer, and pin 46 carries `BUZZ_PWM` on the power board.

Why pin 46 and not pin 49: the power board's pyro subsystem needed every free header slot it could
get, and pin 46 was the one conductor that could carry the buzzer without adding a connector. The
alternative (moving the buzzer to pin 49) is still open if a tone is ever wanted.

## 4. Which boards use which conductors

The ribbon is a **shared bus**: every board sees all 50 conductors, and most conductors are simply
not connected on a given board. Verified per board from each schematic's exported netlist.

| Board | connects | leaves no-connect |
|---|---|---|
| **Flight controller v2** | all 50 (it is the hub) | none |
| **Daughterboard GPS + Wio-S3** | GND 1, 6, 9, 11, 14, 17, 20, 25, 30, 41, 44, 50 · power 2–5 (in) · **26, 27, 28, 29** (USART3 + WIO_RST/BOOT) · **33** (PWM1 → Wio) · and to its 2×10 spare header: 7, 8, 10, 12, 13, 15, 16, 18, 19, 21, 22, 23, 24, 31, 32 | **34, 35, 36, 37, 38, 39, 40, 42, 43, 45, 46, 47, 48, 49** — 14 conductors |
| **Power board (v4)** | GND 1, 6, 9, 11, 14, 17, 20, 25, 30, 41, 44, 50 · **power 2–5 (OUT — this board drives them)** · 18, 19 (I2C1 to its DAC and pull-ups) · **33–40** (the eight servo signals) · **42** (`PYRO_ARM_MCU`) · **43** (`FIRE3_MCU`) · **45** (`SERVO_EN`) · **46** (`BUZZ_PWM`) · **47** (`FIRE1_MCU`) · **48** (`FIRE2_MCU`) | 7, 8, 10, 12, 13, 15, 16, 21, 22, 23, 24, 26, 27, 28, 29, 31, 32, 49 — 18 conductors |

A fresh netlist readback on 2026-12-15 found zero pin-map mismatches: flight J1
and J2 are identical on all 50 pins, and daughterboard J1 and power J7 match the
table above. On the power board, `SERVO_EN` and `BUZZ_PWM` are the local
functions of the nets named `GPIO_A` and `GPIO_B`.

**Pins 2–5 are an OUTPUT on exactly one board.** The power board drives them; every other board
takes them as an input. That asymmetry is the single most important thing in this document — getting
it backwards means two boards driving one rail into each other.

## 5. Signal-integrity notes

### 5.1 J1 and J2 are identical, so high-speed nets present two stubs

SPI2 (and the UARTs) form a **T-junction** at each connector. Use **one** SPI instrument at a time
and keep `SPI2_SCK` at or below **10–25 MHz**. If two SPI boards must run together, revisit the
shared-connector decision rather than pushing the clock.

### 5.2 CAN is not differential on this cable

Pins 7 and 8 carry the MCU's **FDCAN TX/RX logic**, single-ended, from the MCU to the ribbon. The
CAN transceiver and the 120 Ω termination must live on the far board. If a transceiver is ever added
here, repurpose 7/8 for CAN_H/CAN_L.

### 5.3 PWM1–8 are contiguous with no interleaved grounds

Deliberate: push-pull, low-impedance, 50–400 Hz. If **DShot** (up to ~1.2 Mbit/s) is ever wanted,
prefer the servo-board approach (a PCA9685 on I2C1) over putting DShot on these conductors.

### 5.4 Grounds are distributed, not clustered

They are placed to guard the high-speed groups (SCK at 10 is guarded by 9 and 11; MISO at 13 by 14)
rather than being bunched at the power block. A shared net needs no adjacent return, and the signal
grounds carry the supply return for the whole ribbon.

### 5.5 I2C1 and the pull-ups

I2C1 is reserved for a servo driver (a PCA9685) and for the power board's MCP4725 DAC — the ribbon
already carries it. The power board has R10/R11 and the daughterboard has R4/R5, all 4.7 k to 3.3 V;
with both boards connected the effective pull-up is 2.35 k.

## 6. Cable egress

J1 sits on the **top** flat and J2 on the **bottom** flat, both on the board's vertical centre line
at x = 45.000, each about 3.9 mm inside the edge. This footprint's pads and its cable mouth are on
the same face, so the rotation that keeps the pads on the board also decides which way the cable
leaves — and the two connectors therefore face opposite ways in board coordinates.

**Confirm the mouth direction against the enclosure before ordering**, and check it in a render: the
footprints are placed at rotation 180 (J1) and 0 (J2) for exactly that reason, and an FFC that has
to double back will not fit between two stacked boards on M2.5 standoffs.

## 7. Revisions

| Rev | Change |
|---|---|
| rev A | Initial invented pinout (SPI2 at 19–23, I2C at 17/18, GND at 16/24). |
| rev B | Grounds interleaved for SPI2 and I2C; SPI2 → 12–16; I2C → 18/19; UART4 → 21/22; UART7 → 23/24; GND → 1,3,5,7,11,17,20. |
| rev C | Expanded to 40 pins (FH12-40S-0.5SH); 8 PWM; grounds interleaved between all high-speed groups. |
| rev D (draft, superseded) | Moved the ESP signals onto the ribbon by trimming PWM to four. |
| rev E | ESP link on the ribbon: USART3 → 26/27, WIO_RST → 28, WIO_BOOT → 29. **Written for a 40-pin connector that the board no longer has.** |
| **rev F** | **The board is 50-pin.** Rewritten from the design: 50-pin `FH12-50S`, the full 50-row map with a verified MCU pin per signal, 12 grounds (rev E listed 9), UART8 on 42/43 and GPIO_A–E on 45–49 (rev E had neither), WIO_RST/BOOT corrected from "U1 pad 53/52" to **PB13/PB12**, USART3 corrected to **PB10/PB11**, the 3.3 V source stated explicitly (the power board drives pins 2–5) with the per-conductor current worked out, the `SERVO_EN`/`BUZZ_PWM` convention added, and the **`GPIO_B` has-no-timer** defect recorded. |
| **rev G** | Assigned the power-board pyro interface: pin 42 `PYRO_ARM_MCU`, pin 43 `FIRE3_MCU`, pin 47 `FIRE1_MCU`, and pin 48 `FIRE2_MCU`. Pin 49 remains free as `GPIO_E`/`TIM4_CH1`. |
