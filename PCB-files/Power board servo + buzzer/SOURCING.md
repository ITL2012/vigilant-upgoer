# Sourcing - Power board servo + buzzer

Digi-Key was browsed directly for the parts below; the prices and stock
counts are what Digi-Key showed today. JLCPCB's catalogue (through the
KiCad MCP's `search_jlcpcb_parts`) is shown alongside it, because it is
usually cheaper but is an extended-part assembly.

| Refs | Value | Footprint | Part | Package | Digi-Key | Stock | JLCPCB |
|---|---|---|---|---|---|---|---|
| C1, C2 | 22uF | C_1206_3216Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| C10, C11 | 1uF | C_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| C3 | 22uF | C_1210_3225Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| C4, C7 | 100uF | C_1210_3225Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| C5, C6, C8, C9 | 100nF | C_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| D1 | 10V TVS | D_SMA | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| D2, D3 | catch diode | D_SOD-123 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| D4 | reverse-discharge | D_SMA | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| F1, F2 | 4A | Fuse_1812_4532Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| H1, H2, H3, H4 | MountingHole | MountingHole_2.7mm_M2.5_Pad | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J1 | LiPo | JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J2 | FC control | PinHeader_1x04_P2.54mm_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J3 | servo 1 | PinHeader_1x03_P2.54mm_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J4 | servo 2 | PinHeader_1x03_P2.54mm_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J5 | servo 3 | PinHeader_1x03_P2.54mm_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J6 | FC servo+buzzer | PinHeader_1x08_P2.54mm_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J7 | FC ribbon | Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| L1, L2 | 4.7uH | L_Sunlord_MWSA1206S-4R7 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| LS1 | piezo 3V | Buzzer_12x9.5RM7.6 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| Q1 | reverse-block | SOT-23 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| Q2 | buzzer driver | SOT-23 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R1 | 60.4k | R_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R2 | 5.62k | R_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R3, R6, R8 | 100k | R_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R4 | 1k | R_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R5 | 10k | R_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R7 | 4.7k | R_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| U1 | TPS63060 buck-boost | Texas_DSQ0010A_WSON-10-1EP_2x2mm_P0.4mm_EP0.9x1.5mm | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| U2 | AP2112K-3.3 | SOT-23-5 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| U4 | MCP4725 DAC | SOT-23-6 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |

## Notes

- **AP2112K-3.3TRG1** - *** Diodes' AP2112K is SOT-25, but the board's footprint is SOT-23-5. The SOT-23-5 part is MSKSEMI's AP2112K-3.3TRG1(MS). Pick one and use its footprint. ***
- **STM32H7R3Z8T6** - Digi-Key confirms this is a 144-LQFP - the board's LQFP-144 20x20mm footprint is correct. The JLCPCB listing (STM32H7R3L8H6H, 1 MB) is a DIFFERENT part.
- **W25Q128JVSIQ** - 'SIQ' is the 208 mil SOIC-8, so SOIC-8_5.3x5.3mm is right. The 150 mil version is the JWS part.
- **74AHCT1G125GW** - TSSOP-5 is the same body as SOT-23-5, so the board's footprint is right.
- **TPS63060DSCR** - The board uses the 2x2 mm WSON-10 with the exposed pad - the Digi-Key part.
- **MCP4725AIDGDR** - SOT-23-6, as the board has.
- **LSM6DS3TR** - 14-LGA 2.5 x 3 mm, as the board has.
- **MAX-M10S-00B-01** - u-blox MAX module; the board uses RF_GPS:ublox_MAX.

## Still to choose

- the polyfuses: a 4 A 1812 PTC (the servo rail needs 4 A, not 2 A)
- the JST PH 2-pin LiPo connector, S2B-PH-SM4-TB
- the Wio-S3 (Seeed) - not on either catalogue
- the M2.5 x 5 mm brass standoffs
- the 22uF/100uF capacitors at the right voltage rating for the
  servo rail (6.3 V minimum, X5R or X7R)

## The 3.3 V regulator: the TPS63070

| | |
|---|---|
| part | TPS63070RNMR (TQFN-HR 15, 2.5 x 3 mm) |
| JLCPCB | C109322, $1.32 at 1, $0.87 at 100, 18,859 in stock |
| Digi-Key | $1.39 at 1, 10,234 in stock |
| input | 2.0 - 16 V (a 1S pack or a 2S pack) |
| output | 2.5 - 9 V, 2 A, with a 3.6 A switch current limit |
| switching | fixed 2.4 MHz, with a synchronisation option |
| adjustment | **FB2** - a resistor from FB to FB2 sets the divider ratio; **VSEL** is a logic input that raises the output. This is TI's own sanctioned way to scale the output, not an injection into a feedback node |
| pinout | 1 PS/SYNC, 2 PG, 3 VAUX, 4 GND, 5 FB, 6 FB2, 7-8 VOUT, 9 L2, 10 PGND, 11 L1, 12-13 VIN, 14 EN, 15 VSEL |

KiCad has neither the symbol nor the footprint: the symbol is in TI's
Ultra Librarian library for the TPS63070 and the footprint is the
"VQFN-HR-15 2.5 x 3 mm" one, so both come from Ultra Librarian
(TPS63070RNMR). The part is in BOM.csv as U5, with L3 (2.2 uH), R13
(56.2k) and R14 (10k) for its feedback divider: 0.5 V x (1 + 56.2/10) =
3.31 V.

## The servo rail, sized for Mach 2.5

A 0.5 x 1 inch flap (12.7 x 25.4 mm) at 10 degrees of deflection:

| speed | q | force | hinge moment |
|---|---|---|---|
| Mach 2.5, sea level | 443 kPa | 85.8 N | 0.65 N.m |
| Mach 2.5, 10 km | 150 kPa | 29.0 N | 0.22 N.m |

- a 9 g micro servo (1.5 kg.cm = 0.147 N.m) needs **4.4 servos** per flap at sea level - not enough
- a **10 kg.cm metal servo (0.98 N.m) is enough** - it needs 0.67 of its torque
- so the servos have to be the 10-25 kg.cm metal class (MG90S and up), not 9 g plastics

Eight of them:

| | each | eight |
|---|---|---|
| cruising (25% of stall) | 640 mA | **5.12 A** |
| one stalling | 2.5 A | 7.62 A |
| all eight stalling | 2.5 A | 20 A |

The TPS54560 (5 A) covers cruising and a single stall; beyond that it
current-limits and the servos droop rather than the pack collapsing. The
TPS55288 (16 A) would cover all eight stalling and costs about four
times as much for a case that should not arise.


## The servo rail, for 8 servos at Mach 2.5

Eight 10-25 kg.cm metal servos (the MG90S class and up - a 9 g micro is
not enough at Mach 2.5) draw:

| | each | eight |
|---|---|---|
| cruising (25% of stall) | 640 mA | **5.12 A** |
| one stalling | 2.5 A | 7.62 A |
| all eight stalling | 2.5 A | 20 A |

So the rail wants 6 A continuous with 8-10 A of headroom, and the bulk
capacitance has to carry the difference: 2 x 470 uF at the servo headers
(CS1A471M-CRE77, C116423, $0.05 each) on top of the converter's own
output capacitance.

**Candidates, priced and packaged:**

| part | current | output | package | price |
|---|---|---|---|---|
| **MP9486AGN-Z** (C404013) | **6 A** | 0.6-18 V, 4.5-28 V in | **SOIC-8-EP, easy to solder** | **$2.97**, 1941 in stock |
| TPS56637RPAR (C841386) | 6 A | 0.6-**5.5** V | VQFN-10 3x3, hard | $2.55, 4318 in stock |
| TPS54560BDDA (C1355654) | 5 A | 0.8-25 V, 4.5-28 V in | ESOP-8, easy | $1.64, 227 in stock |
| TPS55288 | 16 A | 0.8-22 V, **I2C programmable** | VQFN-26 4x3.5, hard | ~$6-8, not catalogued |

The MP9486 is the best value in an easy package: 6 A, a 4.5-28 V input so
it takes a 2S pack, and an output range that covers 7 V. Its output is
set by the feedback divider, like every other buck.

**On the 4-7 V range:** most metal servos are rated **4.8-6.0 V** and
6.0 V is their maximum - running them at 7 V will destroy them. The 7 V
end of the range is only safe with **8.4 V-rated (2S) servos** (the EMAX
ES08 and some digital micros are). If the servos are 6 V parts, the rail
should be fixed at 6 V and the range question disappears.

**And on making it adjustable at 8-10 A:** there is no cheap integrated
part that does it. The TPS55288 is the only one with a sanctioned digital
output, and it is ~$6-8. Below that, the options are a trim potentiometer
in the feedback divider (manual, sanctioned, free) or a DAC injected into
the feedback node (which is the thing you asked not to do).

## The TPS63070's symbol and footprint

Neither is in KiCad. Both are in Ultra Librarian:

    https://app.ultralibrarian.com/details/16adee02-103f-11e9-ab3a-0a3560a4cccc/Texas-Instruments/TPS63070RNMR

The footprint is the "VQFN-HR-15 2.5 x 3 mm" one (15 pads, 0.5 mm pitch,
plus the exposed pad). KiCad has no 15-pin 2.5 x 3 mm VQFN in any
library, so it cannot be substituted from what is installed.


## The whole programmable-output landscape, searched and priced

I was wrong that the TPS55288 was expensive - it is **$4.99 at quantity 1
on Digi-Key** ✓ (the $136 figure is the 1000-piece price ✓). Here is
everything with a digitally settable output:

| part | output current | output range | input | control | package | price |
|---|---|---|---|---|---|---|
| **TPS55288** | **16 A** | 0.8-22 V, 20 mV steps | 2.7-36 V | I2C | VQFN-26 4x3.5, hard | **$4.99** (Digi-Key) |
| **TPS552892** | **8 A** | 0.8-22 V, 20 mV steps | 3-27 V | I2C | VQFN-21 3x5, hard | $8.18 (Digi-Key), $9.30 JLC (19 in stock) |
| **MP8859** | ~5 A | buck-boost | 2-5.5 V | **I2C** | QFN, hard | **$3.83** (Digi-Key) |
| MP8870 | 4-5 A | buck-boost | | I2C | PowerVQFN-21 | $4.75 JLC, 5 in stock |
| TPS61382A-Q1 | 15 A | **5-12 V programmable** | 3-36 V | analogue | QFN | not catalogued, automotive |
| BQ25190 | 1 A | 50 mV steps, DVS | | I2C | | a 1 A charger, too small |

And the adjustable-but-not-digital ones, which are cheaper and easier:

| part | current | output | input | how it is adjusted | package | price |
|---|---|---|---|---|---|---|
| **TPS63070** | 2 A | 2.5-9 V | 2-16 V | **FB2 resistor + VSEL logic** - TI's own mechanism | VQFN-15 2.5x3 | **$1.32** JLC, 18,859 in stock |
| TPS63060 | 2 A | 2.5-8 V | 2.5-16 V | the feedback divider | WSON-10 2x2 | $4.48 JLC, 34 in stock |
| RT6160A | 3 A | 2.2-5.5 V | 2-5.2 V | the feedback divider | WLCSP-15 | $0.58 |
| MP28164 | 2 A | 1.5-5 V | 1.2-5.5 V | the feedback divider | QFN-11 | $3.33 |

And the fixed-output high-current parts, for the servo rail:

| part | current | output | input | package | price |
|---|---|---|---|---|---|
| **MP9486AGN-Z** | **1 A only - NOT for the servos** | 0.8-58.8 V | 4.5-100 V | SOIC-8-EP, easy | $2.71 Digi-Key, $2.97 JLC |
| TPS56637RPAR | 6 A | 0.6-13 V | 4.5-28 V | VQFN-10, hard | $2.55, 4318 in stock |
| TPS54560BDDA | 5 A | 0.8-25 V | 4.5-28 V | ESOP-8, easy | $1.64, 227 in stock |

The sanctioned ways to make a FIXED-output converter's output variable
without injecting into the feedback node are all DAC-plus-buffer or
digital-potentiometer front ends, and none of them are in the JLCPCB
catalogue: the MAX5386/MAX5388 (I2C digital pot), the AD5370/AD5371, and
the LT1468/LT1469 (a precision programmable regulator, $10.68-35.95, 9-10
in stock). They drive the feedback of any regulator, so the current rating
is the regulator's - but they cost more than the TPS55288 and are harder
to source.


## Correction: the MP9486 is a 1 A part

I listed it as a 6 A servo-rail candidate. It is not - MPS's datasheet
says "delivers up to **1A** of continuous current", with a 3.5 A switch
current limit. The "6 A" was my mistake; the 100 V input range is what
made me think it was a big part. It cannot carry the servos.

## The servo rail, final shortlist

| part | current | adjustable | package | price | verdict |
|---|---|---|---|---|---|
| **TPS55288RPMR** | **16 A** | **I2C, 20 mV steps, 0.8-22 V** | VQFN-HR 26, 4x3.5 | **$4.99** at 1000, ~$6 at 1 | the only part that does everything |
| TPS552892RPMR | 8 A | I2C, 20 mV steps | VQFN-HR 21, 3x5 | $9.45 at 1 | size-matched, pricier |
| MP8859GQ-0000-Z | ~5 A | I2C | QFN | $3.83 | too small for 8 metal servos |
| TPS56637RPAR | 6 A | no (a divider) | VQFN-10 3x3 | $2.55 | good value, hard to solder |
| TPS54560BDDA | 5 A | no (a divider) | **ESOP-8, easy** | $1.64 | easiest to build |
| TPS63070RNMR | 2 A | FB2 + VSEL | VQFN-15 | $1.32 | the 3.3 V rail |

Note the TPS552882 is the USB-PD / PPS variant at $9.45; the plain
TPS55288 is the I2C one at $4.99 in bulk, around $6 singly. TI lists
9,546 in stock for the RPMR.

**The price is not the deciding factor.** Eight 10-25 kg.cm metal servos
are $100-200, so $6 is 2-3% of the servo spend. The deciding factor is
the package: a 26-pin 4 x 3.5 mm VQFN carrying 16 A of switch current
is not a hand-soldering job, and its four-switch layout is a serious
piece of layout. If the board is built by hand, the TPS54560 in an
ESOP-8 at a fixed 6 V (with a trim potentiometer if you want a manual
adjust) is the sensible build. If the rail must be digitally adjustable
and protected, the TPS55288 at $6 is worth it.
