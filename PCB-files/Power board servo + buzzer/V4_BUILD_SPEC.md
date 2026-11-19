# Power board v4 — the build spec

**Deliverable of the 2026-11-11 session.** The schematic on disk is still **v2** (ERC-clean).
This file is the complete, reviewable build input for v4, written so the rebuild is mechanical.
Part choices and their evidence are in `DESIGN.md` §10 (decisions taken) — read that first.

Nothing here has been written to the `.kicad_sch` yet. The v2 schematic is deliberately left
working and ERC-clean while this is built out.

---

## 1. What v4 is, in one paragraph

The servo rail stops being a TPS63060 (2 A) and becomes a **TPS54560** non-synchronous buck
(5 A, ESOP-8). The 3.3 V logic rail stops being an **AP2112K LDO** and becomes the **TPS63060**
that used to be the servo converter — buck-boost, 2 A, correct for the 1093 mA stack maximum and
unchanged mechanically because the part is already on the board. The **3.3 V now leaves the board
on ribbon pins 2-5** as `+3V3_RAW`, which is what every other board already expects. Eight servo
headers replace three, the servo rail gets a high-current load switch and 2 x 470 uF, the I2C bus
gets two real pull-ups, J7's pin map is replaced with the main board's, and three parts that are
physically impossible (a 100 uF in an 0603, a 10 V TVS on a 2S pack, a 4 A fuse on a 6 A rail) are
corrected.

---

## 2. The parts (v4)

Reuse rule: **keep the v2 reference designator whenever the part itself survives**, so the PCB
change list stays small. New refs continue v2's numbering.

| Ref | Value | Part | Footprint | Status |
|---|---|---|---|---|
| J1 | LiPo 2S | JST PH S2B-PH-SM4-TB | `Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal` | keep |
| F1 | 6 A polyfuse | 1812 PTC | `Fuse:Fuse_1812_4532Metric` | **re-value** (was 4 A) |
| D1 | SMBJ15A | 15 V bidirectional TVS, SMB | `Diode_SMD:D_SMB` | **swap** (was a 10 V TVS in an SMA — a 2S pack clamps straight through it) |
| Q1 | AO4407A | -30 V P-FET, SOIC-8 | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | **re-footprint** (was SOT-23; it carries the whole servo current) |
| R1 | 100k | | `Resistor_SMD:R_0603_1608Metric` | keep (Q1 gate to GND) |
| C1, C2 | 22 uF 25 V | X5R/X7R | `Capacitor_SMD:C_1210_3225Metric` | **re-footprint** (was 1206) |
| C3 | 100 nF | | `Capacitor_SMD:C_0603_1608Metric` | keep |
| **U1** | **TPS54560BDDA** | 5 A buck | `Package_SO:Texas-R-PDSO-G8_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias` | **NEW** — symbol `Regulator_Switching:TPS54560BDDA`, both resolve in KiCad |
| L1 | 4.7 uH | >=5 A sat | `Inductor_SMD:L_Murata_LQH55DN_5.7x5.0mm` | **re-footprint** (a 1206 cannot carry 5 A) |
| D2 | SS310 | 10 A 40 V Schottky, SMA | `Diode_SMD:D_SMA` | **swap** (v2's catch diodes were SOD-123) |
| C4 | 100 nF | bootstrap | `Capacitor_SMD:C_0603_1608Metric` | NEW |
| C5 | 22 nF | COMP | `Capacitor_SMD:C_0805_2012Metric` | NEW (see §5, open item) |
| R2 | 200k | RT -> ~500 kHz | `Resistor_SMD:R_0603_1608Metric` | NEW |
| R3 | 60.4k | FB top | `Resistor_SMD:R_0603_1608Metric` | keep (v2's R1 value) |
| R4 | 9.53k | FB bottom | `Resistor_SMD:R_0603_1608Metric` | NEW value |
| R5 | 100k | DAC injection | `Resistor_SMD:R_0603_1608Metric` | NEW |
| C6, C7 | 22 uF 16 V | | `Capacitor_SMD:C_1210_3225Metric` | re-value (v2 had a **100 uF in an 0603**, which does not exist) |
| Q2 | AO4407A | P-FET load switch, SOIC-8 | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | NEW |
| Q3 | 2N7002 | N-FET, SOT-23 | `Package_TO_SOT_SMD:SOT-23` | NEW — symbol `Transistor_FET:Q_NMOS_GSD` (must be added to the sheet's `lib_symbols`) |
| R6 | 100k | Q2 gate pull-up | `Resistor_SMD:R_0603_1608Metric` | NEW |
| R7 | 100k | Q3 gate pull-down | `Resistor_SMD:R_0603_1608Metric` | NEW |
| C15, C16 | 470 uF 10 V | SMD electrolytic | `Capacitor_SMD:CP_Elec_8x10` | NEW |
| **U2** | **TPS63060** | 2 A buck-boost | `Package_DFN_QFN:Texas_DSQ0010A_WSON-10-1EP_2x2mm_P0.4mm_EP0.9x1.5mm` | **re-role**: v2's U1 becomes v2's U2. Symbol + footprint already embedded |
| L2 | 2.2 uH | >=1.5 A | `Inductor_SMD:L_Sunlord_MWSA1206S-2R2` | keep (v2's L1 position) |
| R13 | 56.2k | 3.3 V divider top | `Resistor_SMD:R_0603_1608Metric` | NEW |
| R14 | 10k | 3.3 V divider bottom | `Resistor_SMD:R_0603_1608Metric` | NEW (0.5 x (1+5.62) = 3.31 V — TPS63060 VFB = 0.5 V, datasheet SLVSA92C) |
| C10, C11 | 22 uF 10 V | | `Capacitor_SMD:C_1210_3225Metric` | NEW |
| C12 | 100 nF | | `Capacitor_SMD:C_0603_1608Metric` | NEW |
| C13 | 1 uF | VAUX | `Capacitor_SMD:C_0603_1608Metric` | NEW (VAUX needs its own capacitor) |
| R9 | 100k | EN pull-up to VIN | `Resistor_SMD:R_0603_1608Metric` | NEW |
| R8 | 100k | PG33 pull-up to +3V3_RAW | `Resistor_SMD:R_0603_1608Metric` | re-purpose |
| U4 | MCP4725A0T-E/CH | DAC, SOT-23-6 | `Package_TO_SOT_SMD:SOT-23-6` | keep — symbol `Analog_DAC:MCP4725xxx-xCH` |
| R10, R11 | 4.7k | I2C pull-ups to +3V3_RAW | `Resistor_SMD:R_0603_1608Metric` | **R7 splits into two** — v2's single R7 was one 4.7k **across** SDA and SCL: the bus was shorted and had no pull-ups at all |
| C14 | 100 nF | | `Capacitor_SMD:C_0603_1608Metric` | keep |
| Q4 | MMBT3904 | buzzer driver, SOT-23 | `Package_TO_SOT_SMD:SOT-23` | keep — symbol `Transistor_BJT:Q_NPN_BEC` (**not** `Q_NPN_CBE`, which puts the collector on the base pad) |
| R12 | 1k | | `Resistor_SMD:R_0603_1608Metric` | keep |
| LS1 | 12 mm buzzer | 3 V | `Buzzer_Beeper:Buzzer_12x9.5RM7.6` | keep |
| J13-J20 | servo 1-8 | 1x03 header | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | **5 new** (v2 had J3-J5 = three) |
| J7 | FC ribbon | 50-pin FFC | `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal` | keep |
| H1-H4 | M2.5 plated, GND | | `MountingHole:MountingHole_2.7mm_M2.5_Pad` | keep (40 x 40 mm) |

**Deleted from v2:** `U2` (AP2112K-3.3 LDO), `D3`, `D4`, `F2`, `J2` (the 1x04 "FC control" — the main
board has no mating header), `J3-J5` as servo 1-3 (they become J13-J20), `R1`/`R2` (the old servo
divider; one value survives as R3).

---

## 3. The nets — the whole board

`Q_PMOS_GDS` = 1 G, 2 D, 3 S. `Q_NMOS_GSD` = 1 G, 2 S, 3 D. `Q_NPN_CBE` = 1 C, 2 B, 3 E.
TPS54560 DDA pin numbers: 1 BOOT, 2 VIN, 3 EN, 4 RT/CLK, 5 FB, 6 COMP, 7 GND, 8 SW (**verify against
SLVSDV1 Fig. 6-1 before the build**).

```
the input
V_BAT             J1.1, F1.1
V_BAT_FUSED       F1.2, D1.1, Q1.3
Q1_GATE           Q1.1, R1.1              R1.2 -> GND   (a P-FET with its gate at GND is ON;
                                                          it exists only to block a reversed pack)
BATT_PROTECTED    Q1.2, C1.1, C2.1, C3.1, U1.VIN, U1.EN, U2.VIN, R9.1

the servo buck (U1 = TPS54560)
SW                U1.SW, D2.K, C4.2, L1.1
BOOT              U1.BOOT, C4.1
COMP              U1.COMP, C5.1
RT                U1.RT/CLK, R2.1          R2.2 -> GND
FB                U1.FB, R3.2, R4.1, R5.2
SERVO_RAIL_SW     L1.2, R3.1, C6.1, C7.1, Q2.3, R6.2
DAC_OUT           R5.1, U4.1
SERVO_EN          Q3.1, R7.1, J7.45
SW_GATE           Q3.3, Q2.1, R6.1
SERVO_RAIL        Q2.2, C15.1, C16.1, J13.2, J14.2, J15.2, J16.2, J17.2, J18.2, J19.2, J20.2
PG1               U1.PGOOD, R8.2          R8.1 -> +3V3_RAW
GND               D2.A, C5.2, R4.2, R2.2, Q3.2, R7.2, C6.2, C7.2, C15.2, C16.2,
                  J13.3, J14.3, J15.3, J16.3, J17.3, J18.3, J19.3, J20.3, U1.GND, J1.2

the 3.3 V buck-boost (U2 = TPS63060)  -- pin numbers are the ones already in this sheet's
                                         Regulator_Switching:TPS63060 symbol (L1, L2, VOUT, FB,
                                         PG, VAUX, EN, PS/SYNC, GND, PGND)
+3V3_RAW          U2.VOUT, R13.1, C10.1, C11.1, C12.1, U4.3, C14.1, R10.2, R11.2, R8.1,
                  LS1.1, J7.2, J7.3, J7.4, J7.5
SW_A              U2.L1, L2.1
SW_B              U2.L2, L2.2
FB33              U2.FB, R13.2, R14.1
BATT_PROTECTED    U2.VIN, U2.EN (via R9, 100k)     <-- the correction: v2's TPS63060 ran off the
                                                       battery, not off the ribbon
VAUX33            U2.VAUX, C13.1          C13.2 -> GND
EN33              U2.EN, R9.2
PS_SYNC33         U2.PS/SYNC -> GND       (forced PWM; better EMI behaviour than power-save)
GND               U2.GND, U2.PGND, R14.2, C10.2, C11.2, C12.2, C13.2, U4.2, U4.6, C14.2

the DAC and the bus  (named exactly as the ribbon names them)
DAC_OUT           U4.1, R5.1
I2C1_SDA          U4.4, R10.1, J7.19
I2C1_SCL          U4.5, R11.1, J7.18

the buzzer
GPIO_B            R12.1, J7.46            (BUZZ_PWM on the main board)
BUZZ_BASE         R12.2, Q4.2
BUZZ_N            Q4.1, LS1.2
GND               Q4.3

the servo signals  (named as the ribbon names them: PWM1..PWM8)
PWM1              J13.1, J7.33
PWM2              J14.1, J7.34
PWM3              J15.1, J7.35
PWM4              J16.1, J7.36
PWM5              J17.1, J7.37
PWM6              J18.1, J7.38
PWM7              J19.1, J7.39
PWM8              J20.1, J7.40

the mounting holes
GND               H1.1, H2.1, H3.1, H4.1
```

**One net, one name.** The board uses the ribbon's names (`PWM1`-`PWM8`, `GPIO_A`, `GPIO_B`,
`I2C1_SCL`, `I2C1_SDA`) everywhere, not its own (`SERVO1_SIG`, `SERVO_EN`, `BUZZ_PWM`). Two names on
one net is a broken net, and the ribbon's names are the contract. This board's *convention* — which
of the main board's five spare GPIOs means what — is:

| ribbon pin | ribbon net | meaning on the power board |
|---|---|---|
| 45 | GPIO_A | `SERVO_EN` — high turns the servo rail on (PD8, a static enable — correct) |
| 46 | GPIO_B | `BUZZ_PWM` — the buzzer drive (**PD9, which has NO timer output — see below**) |

That belongs in `RIBBON_STANDARD.md`, which does not currently say it.

> **Defect in this convention, verified against DS14360's AF table.** `GPIO_B` is **PD9**, whose
> only alternate functions are `USART3_RX / FMC_SDCLK / LCD_R1 / EVENTOUT` — **no timer**. So
> `BUZZ_PWM` on pin 46 cannot be a hardware PWM. `GPIO_E` is **PD12 = `TIM4_CH1`**, and TIM4 is
> otherwise unused on this board, so **moving the buzzer to ribbon pin 49** gives it a clean timer.
> (`GPIO_C`/PD10 has `TIM1_CH4`, but TIM1 is already the servo timer — PWM7 is PM5/TIM1_CH4N and
> PWM8 is PA8/TIM1_CH1 — so a buzzer there would be stuck at the servo PWM frequency. `GPIO_D`/PD11
> offers only `TIM1_ETR`, a trigger *input*.) See `Flight controller v2/AUDIT_2026-11-11.md` §3.5.
> **DECIDED 2026-11-17: the buzzer stays on pin 46 and is an ON/OFF signal only.** PD9 cannot
> make a tone, so **LS1 must be an ACTIVE (self-oscillating) buzzer** and the MCU only turns it on
> and off. Pin 49 (`GPIO_E`/`TIM4_CH1`) is therefore free for a PWM buzzer if one is ever wanted.
> The buzzer was briefly moved onto a local header for the node's future MCU, but the power
> board's area turned out to be exhausted (see below), and pin 46 was the one conductor that
> could carry it without another connector.

---

## 4. J7 — the main board's map, verbatim

```
 1 GND          14 GND           27 USART3_RX   40 PWM8
 2 +3V3_RAW     15 SPI2_CS1      28 WIO_RST     41 GND
 3 +3V3_RAW     16 SPI2_CS2      29 WIO_BOOT    42 UART8_TX
 4 +3V3_RAW     17 GND           30 GND         43 UART8_RX
 5 +3V3_RAW     18 I2C1_SCL      31 GPIO_ID_A   44 GND
 6 GND          19 I2C1_SDA      32 GPIO_ID_B   45 GPIO_A  (SERVO_EN)
 7 CAN1_TX      20 GND           33 PWM1        46 GPIO_B  (BUZZ_PWM)
 8 CAN1_RX      21 UART4_TX      34 PWM2        47 GPIO_C
 9 GND          22 UART4_RX      35 PWM3        48 GPIO_D
10 SPI2_SCK     23 UART7_TX      36 PWM4        49 GPIO_E
11 GND          24 UART7_RX      37 PWM5        50 GND
12 SPI2_MOSI    25 GND           38 PWM6
13 SPI2_MISO    26 USART3_TX     39 PWM7
```

Used here: 1-6 (power+GND), 18, 19, 33-40, 45, 46, and every GND.
**No-connect** (this board does not use them): 7, 8, 10, 12, 13, 15, 16, 21, 22, 23, 24, 26, 27,
28, 29, 31, 32, 42, 43, 47, 48, 49.

Pins 2-5 are an **output** on this board (see `DESIGN.md` §10.3) and an input everywhere else.
That asymmetry is worth a line in `RIBBON_STANDARD.md` too.

---

## 4a. RESOLVED 2026-11-11 — the compensation, the UVLO and the inductor

All three were open items. All three are now calculated from **TI SLVSF00 (TPS54560B data sheet,
January 2019)**, and the pinout is confirmed from its §5: **1 BOOT, 2 VIN, 3 EN, 4 RT/CLK, 5 FB,
6 COMP, 7 GND, 8 SW** — which is what the spec's net list already assumed.

### 4a.1 The COMP network (TI §8.2.2.11, Type 2A)

Design case: `VOUT = 6.0 V`, `VREF = 0.8 V`, `fSW = 500 kHz` (RT = 200k, TI's own table gives
450/500/550 kHz), `gmps = 17 A/V`, `gmea = 350 uA/V`, `RL = VOUT/IOUT(max) = 6/5 = 1.2 ohm`.
`COUT` is **C6 + C7 = 44 uF nominal, ~30 uF derated at 6 V DC bias** — and note that the 2 x 470 uF
bulk (C15, C16) is **outside the loop**, sitting after the load switch Q2.

```
fp(mod) = 1 / (2*pi*COUT*RL)                      -> 4421 Hz at 30 uF, 3014 Hz at 44 uF
fco     = fSW/10 = 50 kHz                          (conservative; TI's own mean-of-means method
                                                    lands at 139 kHz, and TI warns the real
                                                    crossover is lower still because slope
                                                    compensation is ignored)
Rcomp   = 2*pi*fco*COUT/(gmps*gmea) * (VOUT/VREF)  -> 12.1k at 30 uF, 17.4k at 44 uF
Ccomp_s = 1 / (2*pi*Rcomp*fp(mod))                 -> 3.0 nF   (INVARIANT: Rcomp is proportional
                                                    to COUT and fp(mod) inversely, so the
                                                    product Rcomp*fp(mod) is fixed)
Ccomp_p = 47 pF                                    (TI's own example value; the pole is optional)
```

| ref | value | note |
|---|---|---|
| **R15** | **15.0 kΩ** | NEW — the comp series resistor, between the mid-point and COMP. 15k sits between the 12.1k (30 uF) and 17.4k (44 uF) cases |
| **C5** | **3.0 nF** | re-value: `DESIGN.md` said 22 nF, which is ~7x too large, and had no series resistor at all |
| **C17** | **47 pF** | NEW — the optional parallel pole |

`Rcomp` is the one sensitive element (it scales with the derated `COUT`), so **put it on an 0603 and
expect to trim it against a bench load step.** `Ccomp_s = 3.0 nF` is robust to the derating.

### 4a.2 The UVLO divider (TI §7.3.7)

`VEN = 1.2 V`, internal pull-up `I1 = 1.2 uA`, hysteresis current `IHYS = 3.4 uA`. TI's Equation 4
and Equation 5:

```
R_UVLO1 = (V_start - V_stop) / IHYS
R_UVLO2 = VEN / ( (V_start - VEN)/R_UVLO1 + I1 )
```

Target **V_start ~ 5.5 V, V_stop ~ 5.1 V** — low enough that the servos keep working while the
converter can still hold 6 V (TI's own example computes a 5.71 V dropout floor), and high enough not
to over-discharge a 2S pack.

| ref | value | note |
|---|---|---|
| **R16** | **118 kΩ** | NEW — `(5.5-5.1)/3.4u = 117.6k` |
| **R17** | **31.6 kΩ** | NEW — `1.2 / ((5.5-1.2)/118k + 1.2u) = 31.9k` |

**This replaces tying `U1.EN` to `VIN`.** That matters: **the EN absolute maximum is 8.4 V**, and a
2S pack reaches exactly 8.4 V — a direct tie sits permanently on the limit. U1.EN goes to the
divider's mid-point. `U2` (the logic rail) deliberately keeps its own `R9` 100k to VIN and no UVLO,
so the 3.3 V rail stays alive as the pack sags and the flight controller does not brown out.

### 4a.3 L1 — the footprint in `DESIGN.md` cannot carry the current

`DESIGN.md` names `Inductor_SMD:L_Murata_LQH55DN_5.7x5.0mm`, a small-signal part. Checked
arithmetically: at 5 A out, `L = 4.7 uH`, `fSW = 500 kHz`:

| VIN | duty | ripple ΔIL | peak IL |
|---|---|---|---|
| 8.4 V (2S full) | 0.714 | 0.730 A | **5.37 A** |
| 7.4 V (2S nominal) | 0.811 | 0.483 A | 5.24 A |
| 6.5 V | 0.923 | 0.197 A | 5.10 A |

so the inductor needs **Isat ≥ 6.3 A** (the high-side switch current limit, 6.3 A min / 7.9 A typ at
VIN = 12 V) and **Irms ≥ 5.5 A**. Replaced with:

| ref | value | footprint | part |
|---|---|---|---|
| **L1** | **4.7 uH** | `Inductor_SMD:L_Bourns_SRP1050WA` | **Bourns SRP1050WA-4R7M** |

Bourns' own SRP1050WA data sheet gives the 4R7M row as `4.7 | 20 | 20 | 15 | 9 | 10 | 14.5 | 17`,
whose **smallest current figure is 9 A — above the 6.3 A requirement under either column reading**
(the extracted column order is ambiguous, Isat/Irms are the candidates, so the conclusion is
deliberately drawn from the minimum). Record the exact Isat/Irms from the distributor page at BOM
time.

**Verified alongside:** the TPS54560B's high-side switch current limit is 6.3 A min / 7.9 A typ at
VIN = 12 V, so 5.37 A peak leaves ~17 % margin and the 5 A rating is deliverable.

## 5. Open items still to settle

Resolved by §4a: the COMP network, the UVLO, and L1's saturation current. Still open:

1. **Servo voltage.** Cap the firmware rail at 6.0 V unless 2S-rated (8.4 V) servos are bought.
2. **The main board's F1 is 1 A and the stack can draw 1093 mA** — 9 % margin. Change it to 1.5 A
   when the main board is edited.
3. **The 470 uF electrolytics' ESR and the 6 V rail's ripple at 5 A.** The ESR also sets how much
   the post-load-switch bulk can help with a servo's turn-on transient.
4. **`Rcomp` needs a bench check** (see §4a.1) — one 0603 value, against a real load step.


---

## 9. The pyro subsystem as built (2026-11-17)

The pyro block was added to this spec after the sheet was first generated, and the
implementation corrected several things in it. **What the board actually carries:**

| Ref | Part | Footprint | Notes |
|---|---|---|---|
| Q5, Q6, Q7 | AO3400A | `Package_TO_SOT_SMD:SOT-23` | the three squib switches. **The drain carries the squib and the source goes to ground.** The first version had them the other way round, so the switch could never have fired. |
| Q8 | **AO3401A** | `Package_TO_SOT_SMD:SOT-23` | the high-side arm P-FET. It was an AO4407A in an SOIC-8: the 3-pin symbol put the gate on a source pad and pads 4-8 floated, and the SOIC-8 land pattern (7.49 x 5.49 mm) does not fit the board. AO3401A is -30 V / -4.1 A with the standard G-S-D map (`Transistor_FET:Q_PMOS_GSD`). |
| Q9 | 2N7002 | `Package_TO_SOT_SMD:SOT-23` | the arm interlock switch: source to ground, drain to Q8's gate. |
| J21, J22, J23 | squib outputs | **`Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical`** | **2.54 mm headers, not JST PH.** The JST PH footprint is 6.9 x 5.5 mm and the board has **no 6 x 5 mm hole** - its free space is strips of 3.0-3.5 mm, and the two 470 uF electrolytics, the buzzer, the inductor and the eight servo headers are all fixed by the mechanics. A 1-2 A squib pulse for a couple of milliseconds does not load a 2.54 mm contact thermally, but **the harness changes**: if the JST PH is wanted, this board needs a layout revision. |
| J24 | **arm link** | **`Capacitor_SMD:C_0603_1608Metric`** | the physical interlock is a **solder link** on a 0603-sized footprint, not a header: a link that has to be soldered is harder to defeat by accident than a shunt that can be plugged and unplugged. |
| J25 | fire commands | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | FIRE1, FIRE2, FIRE3 to the node's own MCU, which is not in this design yet. |
| R18, R19, R20 | 100 ohm | `Resistor_SMD:R_0603_1608Metric` | the three fire commands, in series with the gates |
| R21, R22, R23 | 100 kohm | `Resistor_SMD:R_0603_1608Metric` | gate pull-downs **to ground** |
| R24, R25, R26 | 100 kohm | `Resistor_SMD:R_0603_1608Metric` | the continuity-sense dividers |
| R27, R28, R29 | 1 Mohm | `Resistor_SMD:R_0603_1608Metric` | the continuity-sense bleeds |
| R30, R31, R32 | 100 k, 100 k, 10 k | `Resistor_SMD:R_0603_1608Metric` | the arm pull-up, the arm pull-down and the link divider |
| C18 | 100 uF 25 V | `Capacitor_SMD:C_1210_3225Metric` | the pyro bus reservoir, to ground |

**The arm chain, as built:** Q8's gate is pulled up to the pack by R30, so the arm
P-FET is **OFF** by default; Q9's drain pulls that gate down to turn it **ON**;
Q9's gate is driven from R32 behind the J24 link, with R31 pulling it down.
Nothing fires unless a person has soldered the link.

**The whole pyro block is spread across the board's remaining strips** rather than
clustered, because the board has no contiguous free area left. It deserves its
own board on a later revision.


---

## 10. The re-layout of 2026-11-18 (the JST PH comes back)

The three squib connectors were fitted with 2.54 mm headers because the
vertical JST PH would not fit: the footprint is 6.99 x 5.59 mm and the board's
top side was full of 3.0-3.5 mm strips. The board was then **re-laid-out by
function**, and the specified connector is back:

| block | where it now sits | parts |
|---|---|---|
| battery input | left | J1 (fixed), F1, Q1, R1, C16 |
| main buck | centre | U1, L1, D2, C17, C4, C5, R3, R4, R5, R2 |
| servo output | bottom, by the servo headers | Q2, C2, C11, C10, C1, C12, R16, D1, C6, C7, Q3, R7, R6, R17, C15 |
| 3.3 V rail | top, by the ribbon | U2, L2, R8, R9, R13, R14, C13, U4, R10, R11 |
| buzzer | left | LS1, Q4, R12 |
| **pyro** | **right, with the squib connectors** | **J21, J22, J23 (JST PH), Q5-Q9, R18-R32, C18, J24, J25** |

The three squib connectors are a column on the **right edge** at x = 60
(courtyards 57.51..64.50, inside the board's 65.04 mm right flat), where the
squib harness leaves the board.

Two things this fixed besides the connector:

* **the pyro electronics are together.** They were scattered from the bottom
  left to the top right; they are now one block next to their connectors.
* **the signal copper fell by 332 mm, 22 %** (1485.2 -> 1153.1 mm). The
  biggest wins: `SERVO_RAIL` -51.5 mm, `FIRE2_MCU` -36.3, `EN_SERVO` -35.8,
  `FIRE1_MCU` -35.6, `PG33` -31.3, `I2C1_SDA` -25.4. `SERVO_EN` went the other
  way (+26.6 mm), which is the one net the re-layout made worse.

The board is still **0 tracks**; this is the placement only.
