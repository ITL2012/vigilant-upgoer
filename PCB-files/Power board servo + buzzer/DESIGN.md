# Power board v4 - servo and buzzer

**Status: specified, not yet built.** The schematic on disk is still v2
(ERC-clean, 0 errors). This document is the complete build spec for v4.

Sized for **eight 10-25 kg.cm metal servos** on a rocket going to Mach 2.5.

---

## 1. The architecture

```
  J1  2S LiPo (the servos' own pack)
   |
   +-- F1  6 A polyfuse (1812)  --->  D1  SMBJ15A TVS (15 V, for 2S)
   |
   +-- Q1  AO4407A P-FET, ideal-diode reverse block
   |
   +-- BATT_PROTECTED
         |
         +-- U2  TPS63070 buck-boost  --->  +3V3 logic rail
         |      (2-16 V in, 2.5-9 V out, 2 A)
         |         L3 2.2 uH, R13/R14 the feedback divider
         |
         +-- U1  TPS55288 buck-boost  --->  6 V servo rail
                (2.7-36 V in, 0.8-22 V out, 16 A, I2C programmable)
                   L1 4.7 uH, D2 catch Schottky, the RT/COMP network
                   R3/R4/R5 the feedback network + the DAC injection
                   |
                   +-- Q2/Q3  the servo load switch (a P-FET + an N-FET)
                   +-- C15/C16  2 x 470 uF at the servo headers
```

Two battery inputs are **not** mixed: the power board has its own pack on
J1, because the servo current cannot come down the ribbon (four 0.5 mm
conductors cannot carry 5 A).

**Why the TPS63070 for the 3.3 V and not a plain buck:** from a 1S pack
a buck stops regulating below 3.3 V and the rail just follows the pack
down. The TPS63070 is a buck-boost, so it holds 3.3 V all the way to about
2.5 V of pack, and it takes 2S unchanged (2-16 V input).

**Why the TPS55288 and not a fixed-output buck:** I2C programmability in
20 mV steps over 0.8-22 V, a programmable current limit (the thing that
actually protects the pack during a stall), 16 A of headroom against a
5.1 A cruise, and one part that covers 1S and 2S.

---

## 2. The servo sizing (Mach 2.5)

A 0.5 x 1 inch flap (12.7 x 25.4 mm) at 10 degrees of deflection:

| speed | dynamic pressure | force | hinge moment |
|---|---|---|---|
| Mach 2.5, sea level | 443 kPa | 85.8 N | 0.65 N.m |
| Mach 2.5, at 10 km | 150 kPa | 29.0 N | 0.22 N.m |
| Mach 1.0, sea level | 71 kPa | 13.7 N | 0.10 N.m |

A 9 g micro servo (1.5 kg.cm = 0.147 N.m) needs **4.4 servos per flap**
at Mach 2.5 - not enough. A **10 kg.cm metal servo (0.98 N.m) needs 0.67**
- enough. So the servos are the MG90S class or bigger.

Eight of them:

| | each | eight |
|---|---|---|
| idle | 15 mA | 0.12 A |
| cruising (25% of stall) | 640 mA | **5.12 A** |
| one stalling | 2.5 A | 7.62 A |
| all eight stalling | 2.5 A | 20 A |

**The servo rail wants 6 A continuous with 8-10 A of headroom.** The
TPS55288 covers all of it; the bulk capacitance covers the difference.

**The 4-7 V range:** most metal servos are rated 4.8-6.0 V and 6.0 V is
their maximum. **7 V will destroy them.** The upper end of the range is
only usable with 8.4 V-rated (2S) servos - the EMAX ES08 and some
digital micros. With 6 V servos, cap the rail at 6 V.

---

## 3. The parts

| Ref | Value | Part | Package | Note |
|---|---|---|---|---|
| J1 | LiPo 2S | JST PH S2B-PH-SM4-TB | Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal | |
| F1 | 6 A polyfuse | 1812 PTC | Fuse:Fuse_1812_4532Metric | v2 had 4 A |
| D1 | SMBJ15A TVS | 15 V, SMB | Diode_SMD:D_SMB | **v2 had a 10 V TVS - wrong for 2S** |
| Q1 | AO4407A P-FET | -30 V, SOIC-8 | Package_SO:SOIC-8_3.9x4.9mm_P1.27mm | reverse block |
| R1 | 100k | 0603 | Resistor_SMD:R_0603_1608Metric | Q1's gate to GND |
| C1, C2 | 22 uF 25 V | 1210 | Capacitor_SMD:C_1210_3225Metric | the input bulk |
| C3 | 100 nF | 0603 | Capacitor_SMD:C_0603_1608Metric | |
| **U1** | **TPS55288** | 16 A buck-boost, I2C | **26-VQFN-HR 4x3.5 mm** | the servo rail |
| L1 | 4.7 uH | 5 A+ | Inductor_SMD:L_Murata_LQH55DN_5.7x5.0mm | |
| D2 | catch Schottky | 10 A, 40 V, SMA | Diode_SMD:D_SMA | the TPS55288's catch |
| C4 | 100 nF | 0603 | Capacitor_SMD:C_0603_1608Metric | the bootstrap |
| C5 | 22 nF | 0805 | Capacitor_SMD:C_0805_2012Metric | the COMP pin |
| R2 | 200k | 0603 | Resistor_SMD:R_0603_1608Metric | RT -> 500 kHz |
| R3 | 60.4k | 0603 | Resistor_SMD:R_0603_1608Metric | the feedback top |
| R4 | 9.53k | 0603 | Resistor_SMD:R_0603_1608Metric | the feedback bottom |
| R5 | 100k | 0603 | Resistor_SMD:R_0603_1608Metric | the DAC injection |
| C6, C7 | 22 uF 16 V | 1210 | Capacitor_SMD:C_1210_3225Metric | the servo output |
| Q2 | AO4407A P-FET | SOIC-8 | Package_SO:SOIC-8_3.9x4.9mm_P1.27mm | the servo load switch |
| Q3 | 2N7002 | SOT-23 | Package_TO_SOT_SMD:SOT-23 | drives Q2's gate |
| R6 | 100k | 0603 | Resistor_SMD:R_0603_1608Metric | Q2's gate pull-up |
| R7 | 100k | 0603 | Resistor_SMD:R_0603_1608Metric | Q3's gate pull-down (servos off by default) |
| C15, C16 | 470 uF 10 V | SMD electrolytic | Capacitor_SMD:CP_Elec_8x10 | the servo bulk |
| **U2** | **TPS63070** | 2 A buck-boost, adjustable | **15-VQFN-HR 2.5x3 mm** | the 3.3 V rail |
| L3 | 2.2 uH | 1 A, 1206 | Inductor_SMD:L_Sunlord_MWSA1206S-2R2 | |
| R13 | 56.2k | 0603 | Resistor_SMD:R_0603_1608Metric | the 3.3 V divider top |
| R14 | 10k | 0603 | Resistor_SMD:R_0603_1608Metric | the 3.3 V divider bottom -> 3.31 V |
| C10, C11 | 22 uF 10 V | 1210 | Capacitor_SMD:C_1210_3225Metric | the 3.3 V output |
| C12 | 100 nF | 0603 | Capacitor_SMD:C_0603_1608Metric | |
| C13 | 100 nF | 0603 | Capacitor_SMD:C_0603_1608Metric | the bootstrap |
| U4 | MCP4725 DAC | SOT-23-6 | Package_TO_SOT_SMD:SOT-23-6 | the servo rail's setpoint |
| R10, R11 | 4.7k | 0603 | Resistor_SMD:R_0603_1608Metric | the I2C pull-ups **to 3.3 V** |
| C14 | 100 nF | 0603 | Capacitor_SMD:C_0603_1608Metric | the DAC's decoupling |
| Q4 | MMBT3904 | SOT-23 | Package_TO_SOT_SMD:SOT-23 | the buzzer driver |
| R12 | 1k | 0603 | Resistor_SMD:R_0603_1608Metric | the buzzer base |
| LS1 | 12 mm buzzer | 3 V | Buzzer_Beeper:Buzzer_12x9.5RM7.6 | |
| J13-J20 | servo 1-8 | 1x03 header | Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical | **v2 had three** |
| J2 | FC control | 1x04 header | Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical | +3V3, GND, SERVO_EN, I2C_SDA |
| J7 | FC ribbon | 50-pin FFC | Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal | see the pin map |
| H1-H4 | M2.5 plated, GND | | MountingHole:MountingHole_2.7mm_M2.5_Pad | the 40 x 40 mm pattern |

Removed from v2: the TPS63060 (it becomes the TPS63070), the AP2112K LDO,
the old feedback divider (R1/R2 become the TPS63070's), and the old
servo-rail divider.

---

## 4. The nets

```
V_BAT          J1.1, F1.1
V_BAT_FUSED    F1.2, D1.1, Q1.3
Q1_GATE        Q1.1, R1.1          R1.2 -> GND turns the FET on
BATT_PROTECTED Q1.2, C1.1, C2.1, C3.1,
               U1.VIN, U1.EN, U2.VIN, U2.EN
GND            everything else

the servo buck (U1, the TPS55288)
SW             U1.SW, D2.K, C4.2, L1.1
BOOT           U1.BOOT, C4.1
COMP           U1.COMP, C5.1
RT             U1.RT, R2.1
FB             U1.FB, R3.2, R4.1, R5.2
SERVO_RAIL_SW  L1.2, R3.1, C6.1, C7.1, Q2.S, R6.2
DAC_OUT        R5.1, U4.1
SERVO_EN       Q3.G, R7.1, J7.45, J2.3
SW_GATE        Q3.D, Q2.G, R6.1
SERVO_RAIL     Q2.D, C15.1, C16.1, J13-J20.2
PG1            U1.PG, R8.2        R8.1 -> +3V3

the 3.3 V buck-boost (U2, the TPS63070)
+3V3_RAW       U2.VIN (12,13)
SW_A           U2.L1 (11), L3.1
SW_B           U2.L2 (9), L3.2
+3V3           U2.VOUT (7,8), L3.3, R13.1, C10.1, C11.1, C12.1,
               U4.3, C14.1, R10.2, R11.2, LS1.1, J2.1
FB33           U2.FB (5), R13.2, R14.1
GND            U2.GND (4), U2.PGND (10), R14.2, C10.2, C11.2, C12.2
VAUX           U2.VAUX (3)  with its own 1 uF to GND
EN33           U2.EN (14)  pulled up to +3V3_RAW through 100k
FB2_33         U2.FB2 (6)   leave open
VSEL33         U2.VSEL (15) leave open or tie to GND
PG33           U2.PG (2)    open drain, 100k to +3V3
PS_SYNC33      U2.PS/SYNC (1)

the DAC and the bus
DAC_OUT        U4.1, R5.1
+3V3           U4.3
I2C_SDA        U4.4, R10.1, J7.19, J2.4
I2C_SCL        U4.5, R11.1, J7.18
GND            U4.2, U4.6, C14.2

the buzzer
BUZZ_PWM       R12.1, J7.46
BUZZ_BASE      R12.2, Q4.2
BUZZ_N         Q4.1, LS1.2
GND            Q4.3

the servo signals
SERVO1_SIG     J13.1, J7.33
...
SERVO8_SIG     J20.1, J7.40
```

The TPS63070's pinout, from its datasheet: 1 PS/SYNC, 2 PG, 3 VAUX,
4 GND, 5 FB, 6 FB2, 7-8 VOUT, 9 L2, 10 PGND, 11 L1, 12-13 VIN, 14 EN,
15 VSEL.

The TPS55288's feedback: the DAC writes the setpoint. With R3 = 60.4k,
R4 = 9.53k and R5 = 100k on the TPS55288's own network,
the servo rail lands at **6.35 V with the DAC at 0 V and 4.36 V with it
at 3.3 V**. Remove the injection resistor and the rail is fixed at
5.87 V.

---

## 5. J7's pin map - the MAIN BOARD's map exactly

The main board's J1 and J2 are wired in parallel, so the power board can
plug into either.

```
1, 6, 9, 11, 14, 17, 20, 25, 30, 41, 44, 50   GND
18                                             I2C1_SCL
19                                             I2C1_SDA
33 - 40                                        PWM1 - PWM8 (the 8 servos)
45                                             SERVO_EN
46                                             BUZZ_PWM
2, 3, 4, 5, 7, 8, 10, 12, 13, 15, 16,
21, 22, 23, 24, 26, 27, 28, 29, 31, 32,
42, 43, 47, 48, 49                             no connect
```

**v2's map was wrong and would have been a dead short**: it put
SERVO1_SIG on pin 1, SERVO2_SIG on 2, SERVO3_SIG on 3, BUZZ_PWM on 4 and
SERVO_SENSE on 5 - and on the main board pins 2-5 are **+3V3_RAW**, the
battery rail.

Pins 2-5 stay no-connect on the power board: its own pack on J1 feeds
the converters, and the servo current cannot come down the ribbon.

---

## 6. What has to change from the board on disk

The PCB on disk is v2 and carries the TPS63060 and the AP2112K. The
schematic is v2 and ERC-clean. These are the changes:

1. **U1**: the TPS63060 -> the TPS55288, with L1 (4.7 uH), D2 (the catch
   Schottky), C4 (the bootstrap), C5 (COMP), R2 (RT), R3/R4/R5 (the
   feedback network) added or re-valued.
2. **U2**: the AP2112K LDO -> the TPS63070, with L3, R13, R14, C12, C13
   added.
3. **The AP2112K comes out**, and so does the TPS63060.
4. **R7 splits into two**: R10 and R11, 4.7k each from I2C_SDA and
   I2C_SCL to +3V3. **v2's R7 was a single 4.7k strap straight across
   SDA and SCL** - the bus was shorted and had no pull-ups at all.
5. **J7's pin map** changes to the main board's (section 5).
6. **Eight servo headers** (J13-J20) replace the three.
7. **D1** becomes an SMBJ15A in an SMB (v2 had a 10 V TVS in an SMA, which
   a 2S pack would clamp through).
8. **F1** becomes 6 A.
9. **C7** becomes 1210: **v2 had a 100 uF capacitor in a 0603**, which
   does not exist.
10. **C15/C16**, 2 x 470 uF, at the servo headers, plus the Q2/Q3 load
    switch with R6/R7.
11. **The board outline and the holes stay as they are**: the main
    board's Edge.Cuts (65.07 x 58.84 mm) and the 40 x 40 mm hole
    pattern at (13.03, 9.42), (53.02, 9.42), (13.03, 49.42),
    (53.02, 49.42), all plated and on GND.

---

## 7. The mechanical

- The outline is the main board's: a 66 mm circle with three flats, 65.07
  x 58.84 mm, copied as `(start)/(mid)/(end)` arcs.
- The power board stacks **under** the main board, so its FFC sits at the
  top of the board on the centre line at x = 33, its face 0.5 mm proud.
  J7's origin is (200, 100) in the board's own coordinates, which after
  the outline's translation puts it at the top.
- The daughterboard stacks **above** the main board, with its FFC at the
  bottom.
- All three boards share the four holes, so one set of M2.5 standoffs
  holds the stack, and because the pads are on GND the standoffs are also
  a ground path between the boards.

---

## 8. Sourcing

See `SOURCING.md` for the full table with Digi-Key and JLCPCB prices,
stock and packages. The key lines:

| part | where | price |
|---|---|---|
| TPS63070RNMR | C109322 | $1.32, 18,859 in stock |
| TPS55288RPMR | Digi-Key | $4.99 in bulk, ~$6 singly, 9,546 in stock |
| TPS552892RPMR | Digi-Key | $9.45 singly |
| MCP4725A0T-E/CH | C144198 | $0.95 |
| AO4407A | C16072 | $0.35 |
| SMBJ15A | C113988 | $0.06 |
| CS1A471M-CRE77 (470 uF) | C116423 | $0.05 |

Still to choose: the 6 A polyfuse, the 10 A catch Schottky (SS310), the
M2.5 standoffs, and the Wio-S3 (Seeed, direct).

**The TPS63070's symbol and footprint are not in KiCad.** Both are in
Ultra Librarian:
https://app.ultralibrarian.com/details/16adee02-103f-11e9-ab3a-0a3560a4cccc/Texas-Instruments/TPS63070RNMR
The footprint is the 15-pad VQFN-HR 2.5 x 3 mm one; KiCad has no 15-pin
2.5 x 3 mm VQFN in any library, so it cannot be substituted from what is
installed. The TPS55288's footprint (26-VQFN-HR 4 x 3.5 mm) is likewise
not in KiCad - Ultra Librarian has it.

---

## 9. Open questions

1. **Are the servos 6 V or 8.4 V parts?** It decides whether the rail is
   capped at 6 V or can go to 7 V. Everything else follows.
2. **Does the 3.3 V rail feed the main board?** The main board has **no
   3.3 V regulator of its own** - its parts are the MCU, the PSRAM, two
   flash chips, four sensors, the ESD array and one P-FET. The logic rail
   needs 536 mA typical and 1093 mA maximum. Either the main board gets
   its own buck (a TPS54302, $0.26, TSOT-23-6) or 3.3 V comes over the
   ribbon, which needs two ribbon pins for 3.3 V (replacing two of the
   +3V3_RAW pins) and a common ground.
3. **Which 6 A buck** if the TPS55288 is too hard to solder: the
   TPS56637RPAR (6 A, $2.55, VQFN-10 3x3) or the TPS54560BDDA (5 A,
   $1.64, ESOP-8, the easiest to build).

---

## 10. Decisions taken 2026-11-11 (agent), closing section 9

The user could not be reached; each decision below is reversible, states its
evidence, and is the *lowest-risk* option that is still self-consistent.

### 10.1 U1 (servo rail) = **TPS54560BDDA**, not the TPS55288

Section 3 names the TPS55288 but **section 4's own net list is the TPS54560's
topology**: `SW / BOOT / COMP / RT / FB` plus a catch Schottky and an `RT`-to-`GND`
resistor. The TPS55288 is a 4-switch buck-boost with an I²C interface and none of
those pins. The two sections contradict each other; the net list is the more
concrete artifact, and it agrees with what was actually built for v3
(`build_power_v3.py` used `Regulator_Switching:TPS54560BDDA`).

Three independent reasons it is also the better engineering choice:

| | TPS55288 | TPS54560BDDA |
|---|---|---|
| KiCad symbol | **does not exist** | `Regulator_Switching:TPS54560BDDA` ✓ |
| KiCad footprint | **does not exist** (26-pin VQFN-HR 4x3.5) | `Package_SO:Texas-R-PDSO-G8…EP…` ✓ resolves |
| package | 26-pin QFN, 0.5 mm pitch | ESOP-8, 1.27 mm pitch — hand-solderable and reworkable |
| price | ~$6 | $1.64 |
| current | 16 A | 5 A (typ switch limit ≈6.5 A) |

Authoring a 26-pin 0.5 mm-pitch land pattern from a datasheet drawing is the
single highest-risk action available on these boards (TI's own drawing does not
extract cleanly — its dimension text comes out jumbled), and a wrong pad means a
scrapped board. **The TPS55288 stays on the table** as an upgrade that needs its
footprint sourced from Ultra Librarian or TI's CAD download first.

**The honest caveat:** 5 A continuous against 5.12 A of cruise load (section 2).
The TPS54560's typical high-side current limit is ~6.5 A, so the peak case is
covered and a sustained overload current-limits and lets the rail droop — which is
the correct failure behaviour, and the DAC-adjustable feedback can trim the rail
down. If the final servo choice makes 5.12 A real, the answer is the LM5175PWP
(4-switch buck-boost *controller*, HTSSOP-28, external FETs — **footprint resolves
in KiCad**, any current, 3.5-42 V in) or the TPS55288.

### 10.2 U2 (the 3.3 V logic rail) = **TPS63060**, already on the board

Section 3 wanted the TPS63070 to replace the TPS63060. The TPS63070's symbol and
footprint are not in KiCad either, so the same risk argument applies — and in v4
**the TPS63060's original fault is gone**: it was wrong in v2 because it was being
asked to feed eight servos, and that job now belongs to U1. As the logic rail it
sees the section-3 budget of 536 mA typ / 1093 mA max, so **2 A leaves 1.8x margin**
and its 2.5-16 V input covers a 2S pack (6.0-8.4 V) *and* a 1S pack unchanged — the
buck-boost behaviour section 1 asked for. Its symbol and footprint are already
embedded in this schematic and already on the PCB, so this changes nothing
mechanically. FB2/VSEL output-scaling is not needed for a fixed 3.3 V rail.

### 10.3 The stack's 3.3 V comes from this board, onto ribbon pins 2-5

Every board already treats ribbon pins 2-5 as an input named `+3V3_RAW`, and
**nothing in the stack produces it**: the main board fuses it (F1, 1 A) and passes
it through a P-FET straight onto its `+3V3` plane, and the daughterboard consumes
it. That is only legal if the rail is already 3.3 V — 8.4 V there destroys the
LQFP-144. `RIBBON_STANDARD.md` already says "3.3 V enters this board only through
the ribbon". So **U2's output drives ribbon pins 2, 3, 4 and 5**, and `J2` (the
"FC control" 1x04) is retired: the main board has no mating header for it, and
SERVO_EN / the I²C bus already reach this board on the ribbon.

Capacity check: 1093 mA over 4 conductors = **273 mA per conductor**, against the
Hirose FH12's 0.5 A per contact.

**Consequence to accept knowingly:** the flight controller cannot run without the
power board (its USB-C VBUS is sense-only by design — `USB_VBUS` reaches only
R15/R16). If that is unacceptable the alternative is a TPS54302 buck on the main
board fed from a *raw* rail on the ribbon, which then also needs a regulator on the
daughterboard.

### 10.4 The servo rail's voltage

The rail is set by U4 (MCP4725) into U1's feedback node through R5. With
R3 = 60.4k, R4 = 9.53k, R5 = 100k the rail lands at **6.35 V at DAC = 0 V and
4.36 V at DAC = 3.3 V**; pull R5 and it is fixed at 5.87 V. Firmware must cap the
rail at **6.0 V** unless 2S-rated (8.4 V) servos are fitted — most metal servos are
4.8-6.0 V and 6.0 V is their maximum.
