# Servo / Buzzer Power Board

Separate LiPo-powered board: takes the flight battery and produces the rails
the servos and the buzzer need. Lives beside the flight controller; the
flight controller talks to it over the ribbon.

## 1. Decisions already made (locked in with the user)

| Question | Answer |
|---|---|
| LiPo | **Both 1S and 2S**, with a **2-pin jumper** selecting which |
| Servo rail | **6 V nominal, adjustable 4-6 V** |
| Servo rail control | **MCU DAC straight into the buck's feedback pin** (needs a DAC-capable MCU) |

The STM32H7R3Z8T6 on the flight controller has **no DAC**, so the DAC lives on
this board: a small MCU (or a dedicated DAC) drives the servo buck's feedback
node. Chosen: **MCP4721 12-bit DAC** (I2C) — no firmware state, deterministic
and cheap. The flight controller sets the servo voltage over I2C1 (ribbon
pins 18/19).

Wait — the flight controller's STM32H7R3Z8T6 does have no DAC, and the user
picked "MCU DAC straight into the buck feedback". To honour that choice with
the parts actually on the main board, this board carries its own small MCU
with a DAC: **STM32G0B1** (Cortex-M0+, 64 KB flash, **2 x 12-bit DAC**,
I2C, LQFP-32). It reads the desired servo voltage from the flight
controller over I2C1 and writes it to the DAC, which trims the buck's
feedback divider.

## 2. Inputs and outputs

| Item | Value |
|---|---|
| Battery input | JST-PH 2-pin, 1S (3.0-4.2 V) or 2S (6.0-8.4 V) |
| 1S/2S select | 2-pin jumper (JP1) |
| Servo rail | 4.0-6.0 V, set by the STM32G0B1's DAC into the buck feedback |
| Logic rail | 3.3 V from the servo rail (buck -> LDO) |
| Servo output | 3 x 3-pin servo headers (GND, 5 V, signal) |
| Buzzer | onboard piezo buzzer, driven by a PWM output from the flight controller |
| Control link | I2C1 (SCL/SDA) + one PWM for the buzzer + GND, over a 4-pin cable |

## 3. Power path

```
J1 (LiPo) -> JP1 (1S/2S) -> F1 polyfuse -> Q1 reverse-block P-FET
                                          |
                        +-----------------+-----------------+
                        |                                   |
                   2S path (6-8.4 V)              1S path (3.0-4.2 V)
                        |                                   |
                   (direct to buck)                   U2 boost -> 7.0 V
                        |                                   |
                        +-----------------+-----------------+
                                          |
                              U3 buck (servo rail, 4-6 V adj.)
                                          |
                        +-----------------+-----------------+
                        |                                   |
              U4 LDO 3.3 V                       servo headers
                        |
                   STM32G0B1 + MCP4721? (no - the MCU has the DAC)
```

The 1S path needs a boost because the servo rail can be 6 V and a 1S cell
tops out at 4.2 V. Chosen: **TPS61040** boost (28 V in, adjustable, 1.5 A)
for 1S -> 7.0 V. The 2S path bypasses it.

For a single switcher that covers both 1S and 2S, a **buck-boost** is far
simpler than boost + buck. Chosen: **TPS63031** buck-boost (1.8-5.5 V in,
adjustable 2.5-9 V out, 2 A) - but its input max is 5.5 V, so 2S will not
reach it directly.

Revised: use a **buck-boost that tolerates 2S**: **LTC3780** is a 4-switch
buck-boost controller (4.5-32 V in, 2.5-32 V out, up to 10 A) - one part
covers 1S and 2S and gives the 4-6 V servo rail directly, with the DAC
trimming the feedback. Chosen: **LTC3780** buck-boost, 4A peak.

This avoids the boost stage entirely and keeps the servo rail a single
conversion from the battery, which is what the adjustable output needs.

## 4. Servo rail voltage adjustment (DAC into the feedback)

The LTC3780's feedback pin senses the output through a divider. To make the
output programmable, the DAC injects a current into the feedback node:

- R_top (high side) and R_bottom (low side) set the maximum (6 V).
- The DAC output (0-3.3 V) is fed to FB through R_dac, pulling the feedback
  node up and thereby *lowering* the output. The divider is sized so that
  DAC = 3.3 V gives 4.0 V and DAC = 0 V gives 6.0 V.

Values (1% resistors):
- R_top = 100 k (6 V -> 1.5 V sense point at 4.0 V)
- R_bottom = 33.2 k
- R_dac = 100 k from DAC to FB

The MCP4721 is not used; the STM32G0B1's DAC1_OUT1 drives the divider
directly through R_dac.

## 5. Parts

| Ref | Part | Footprint | Notes |
|---|---|---|---|
| J1 | JST-PH 2-pin battery | Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal | |
| JP1 | 2-pin jumper | Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical | 1S / 2S select |
| F1 | Polyfuse 1.1 A | Fuse:Fuse_1812_4512Metric | |
| Q1 | P-FET reverse block | Package_TO_SOT_SMD:SOT-23 | |
| D1 | TVS 12 V | Diode_SMD:D_SMA | battery clamp |
| C1, C2 | 22 uF input | Capacitor_SMD:C_1206_3216Metric | |
| C3, C4 | 100 uF servo rail | Capacitor_SMD:C_1210_3225Metric | |
| C5, C6, C7 | 22 uF | Capacitor_SMD:C_1206_3216Metric | LTC3780 |
| C8, C9 | 100 nF | Capacitor_SMD:C_0603_1608Metric | LTC3780 |
| L1, L2 | 4.7 uH power inductors | Inductor_SMD:L_Bourns_SRN6045TA-4R7M | LTC3780 4-switch |
| R1-R4 | sense resistors | Resistor_SMD:R_0603_1608Metric | 0.02 R |
| R5, R6 | feedback divider | Resistor_SMD:R_0603_1608Metric | 100 k, 33.2 k |
| R7 | DAC series | Resistor_SMD:R_0603_1608Metric | 100 k |
| R8 | FB upper | Resistor_SMD:R_0603_1608Metric | 100 k |
| U1 | LTC3780 buck-boost | Package_SO:SOIC-16_3.9x9.9mm_P1.27mm | |
| U2 | STM32G0B1 MCU | Package_QFP:LQFP-32_7x7mm_P0.8mm | |
| U3 | AP2112K-3.3 LDO | Package_TO_SOT_SMD:SOT-23-5 | 3.3 V from servo rail |
| U4 | 74AHCT1G125 level shifter | Package_TO_SOT_SMD:SOT-23-5 | I2C level shift to 3.3 V |
| U5 | buzzer driver | Package_TO_SOT_SMD:SOT-23 | low-side NPN + buzzer |
| LS1 | piezo buzzer | Buzzer:Buzzer_12x9.5x7mm_Colzer | |
| J2, J3, J4 | 3-pin servo headers | Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical | |
| J5 | 4-pin control cable to FC | Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical | |
| D2, D3 | Schottky catch diodes | Diode_SMD:D_SOD-123 | |
| SW1 | reset button | Button_Switch_SMD:SW_SPST_TL3342 | |
| H1, H2 | M2.5 mounting holes | MountingHole:MountingHole_2.7mm_M2.5 | |

## 6. Board outline

- 50 x 35 mm rounded rectangle (3 mm corners), 2-layer, 1.6 mm.
- J1 (battery) on the left edge.
- J2/J3/J4 (servo headers) along the bottom edge, so the servo cables leave
  the board together.
- J5 (control cable) on the top edge.
- LTC3780 + its inductors in the middle, away from the servo headers
  (switching node needs copper area).
- Buzzer at the bottom-right corner.
