# Power board v3 - servo and buzzer

Sized for EIGHT micro servos. Replaces the v2 design, whose TPS63060 was
a 2 A part and whose AP2112K LDO fed the logic from the servo rail.

## What changed and why

| v2 | v3 | why |
|---|---|---|
| TPS63060 buck-boost, 2 A | TPS54560 buck, 5 A (SOIC-8-EP) | eight micro servos stall at 700 mA each; the TPS63060 folds back at 2 A |
| AP2112K-3.3 LDO for the 3.3 V | AP63203 buck off the battery | an LDO dissipates (Vin-3.3) x I; at 6 V in and 500 mA that is 1.4 W in a SOT-23-5 |
| 3.3 V came from the servo rail | 3.3 V comes from the protected battery | a servo stall can no longer brown out the flight controller, and the DAC is no longer powered by the rail it controls |
| 1 A input fuse, 10 V TVS | 6 A polyfuse, SMBJ15A | the peak input current is ~4.3 A from a 2S pack; a 10 V TVS cannot clamp a 2S pack |
| the servo rail fed the headers directly | a P-FET load switch + 2 x 470 uF | the servos can be switched off, and the bulk capacitance absorbs their transients |
| R7 was one 4.7 k strap across I2C | two 4.7 k pull-ups to 3.3 V | the old R7 shorted SDA to SCL and there were no pull-ups at all |
| J7's pins 2-5 were servo signals | J7's pin map is the MAIN board's | on the main board pins 2-5 are +3V3_RAW - the old map was a dead short |
| three servo headers | eight | |

## The nets

    V_BAT          J1.1 -> F1.1
    V_BAT_FUSED    F1.2, D1.1, Q1.3
    BATT_PROTECTED Q1.2, C1.1, C2.1, C3.1, U1.2 (VIN), U1.3 (EN),
                   U2.3 (IN), U2.2 (EN), PF4.1
    Q1_GATE        Q1.1, R1.1              R1.2 -> GND turns the FET on
    SW             U1.8, D2.1 (K), C4.2, L1.1
    BOOT           U1.1, C4.1
    COMP           U1.6, C5.1
    RT             U1.4, R2.1              200 k -> 500 kHz
    FB             U1.5, R3.2, R4.1, R5.2
    SERVO_RAIL_SW  L1.2, R3.1, C6.1, C7.1, Q2.2 (S), R6.2
    DAC_OUT        R5.1, U4.1
    SERVO_EN       Q3.1 (G), R7.1, J7.45, J2.3
    SW_GATE        Q3.2 (D), Q2.1 (G), R6.1
    SERVO_RAIL     Q2.3 (D), C15.1, C16.1, J13-J20 pin 2
    SW33           U2.5, L2.1, C13.2
    BST33          U2.6, C13.1
    FB33           U2.1, R8.2, R9.1
    +3V3           L2.2, R8.1, C10-C12.1, C14.1, U4.3, R10.2, R11.2,
                   LS1.1, J2.1, PF1.1
    I2C_SDA        U4.4, R10.1, J7.19, J2.4
    I2C_SCL        U4.5, R11.1, J7.18
    BUZZ_PWM       R12.1, J7.46
    BUZZ_BASE      R12.2, Q4.2
    BUZZ_N         Q4.1, LS1.2
    SERVO1-8_SIG   J13-J20 pin 1, J7 pins 33-40
    GND            everything else

## The servo rail's voltage

    R1 60.4k (out to FB), R2 9.53k (FB to GND), R3 100k (DAC to FB)

With R5 (the DAC injection) in place the MCP4725 sets the rail:

    6.35 V at DAC_OUT = 0 V
    4.36 V at DAC_OUT = 3.3 V

Remove R5 and the rail is fixed at 5.87 V. The DAC is on the I2C bus
that already goes to the flight controller (J7 pins 18 and 19), so no
firmware beyond one I2C write is needed.

## The parts

| Ref | Part | Package | Source |
|---|---|---|---|
| U1 | TPS54560 5 A buck | SOIC-8-EP | C31966, $1.10, 29k stock |
| U2 | AP63203 2 A buck | TSOT-23-6 | C780769, $1.27 |
| U4 | MCP4725 DAC | SOT-23-6 | C144198, $0.95 |
| Q1, Q2 | AO4407A P-FET | SOIC-8 | C16072, $0.35 |
| Q3 | 2N7002 | SOT-23 | |
| Q4 | MMBT3904 | SOT-23 | C111113 |
| L1 | 4.7 uH, 5 A | 5.7 x 5.0 mm | LQH55DN |
| L2 | 2.2 uH, 1 A | 1206 | C108287 family |
| D1 | SMBJ15A TVS | SMB | C113988, $0.06 |
| D2 | catch Schottky, 10 A | SMA | SS310 |
| F1 | 6 A polyfuse | 1812 | |
| C15, C16 | 470 uF 10 V | 8 x 10 mm SMD | C116423, $0.05 |

## The ribbon

J7's pin map is the main board's exactly:

    1, 6, 9, 11, 14, 17, 20, 25, 30, 41, 44, 50   GND
    18, 19                                          I2C1_SCL, I2C1_SDA
    33 - 40                                         PWM1 - PWM8
    45                                              SERVO_EN
    46                                              BUZZ_PWM
    the rest                                        no connect

Pins 2-5 are +3V3_RAW on the main board and are left unconnected here:
the servo current is far too much to push through a ribbon, so the power
board keeps its own pack on J1.

## What is not done

The PCB still carries the v2 layout. It has to be rebuilt from this
schematic: the parts, their values and their nets are all here, and
`update_all_pcbs2.py` plus `apply_power_layout.py` do the rest once the
netlist exports.

The netlist exporter currently refuses this file ("Failed to load
schematic") even though KiCad's ERC reads it and reports 0 errors and 1
warning - a GND / SERVO_RAIL name conflict, not yet traced. The MCP's
`add_schematic_component` also hands back the wrong reference for one
part now and then, which `fix_refs.py` puts right by pairing on the
library and the position.
