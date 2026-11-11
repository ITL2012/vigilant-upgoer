# Flight Controller v2 — Architecture Specification (Session 3)

Authoritative design spec. Read this first; PROJECT_LOG.md explains *how* we got here.

> ### ⚠ SESSION 4 SUPERSESSION NOTICE — read before using any table below
> Sections of this file were written before the design changed and are now **stale**. Where they conflict
> with the items below, **the items below win.**
>
> | Topic | Stale text in this file | Correct (Session 4, source-verified) |
> |---|---|---|
> | **USB** | §7 says "USB unused / VDD33USB → GND / DVDD → GND / PM0–PM6 NC" | **USB OTG_FS IS used**: J3 (GCT USB4105 USB-C), **PM11 = USB_DP (pin 87)**, **PM12 = USB_DM (pin 86)**, PM13 (89) = OTG_FS_ID → GND, PM14 (88) = VBUS sense via a 100 k/100 k divider. **VDD50USB (77) + VDD33USB (78) → +3V3**, DVDD (82) → GND. (AN5935 Rev 3 Table 4 + §3.4: with the internal USB regulator unused, VDD50USB *must* be tied to VDD33USB. ST's moderator confirms PM5/PM6 = OTG_HS_DM/DP, consistent with PM11/PM12 being the FS pair.) |
> | **Ribbon pinout** | §8 (rev A) | **rev B** — see `RIBBON_STANDARD.md`. SPI2 → 12–16, I2C → 18/19, UART4 → 21/22, UART7 → 23/24, GND → 1,3,5,7,11,17,20. |
> | **R4–R7** | §5/§6 "100 k pull-**down** on XSPI1_IO0–IO3" | **10 k pull-UP to +3V3.** AN4760 §3.2.1: in single-SPI mode IO2/IO3 are **High-Z** during the instruction phase, and the W25Q128 has **no internal pull-up** on `/WP`/`/HOLD` (active-low) — a pull-down asserts HOLD and the OS flash will not boot. |
> | **R13/R14** | §8/§5 "22 Ω series on D+/D−" | **0 Ω.** AN4879 §3.1 + FAQ: the FS driver impedance is internal; external series resistors push the driver outside the 40.5–49.5 Ω spec. |
> | **C26** | §5 "10 nF (U5 pin 4)" | **100 nF.** LIS3MDL DS9463 Rev 7 Table 1: "4 — C1 — Capacitor connection (C1 = 100 nF)". |
> | **Missing parts** | not listed | **C30** 1 µF on VBAT (AN5935 Table 4 wants 1 µF + 100 nF), **C31** 1 µF on VDD33USB (ditto), **C32** 1 µF on U5 Vdd (DS9463 §4.1), **R17** 10 k pull-up on U3 `/CS` (W25Q128 §4.1: `/CS` must track VCC at power-up), **R18** 10 k pull-up on WIO_RST (Seeed Wio-S3 wiki pin 15: "ensure CHIP_PU is not left floating"). |
> | **APS6404L clock** | §1.4/§6 "144 MHz" | **109 MHz at 3.3 V ±10 %** (133 MHz applies only at 3.0 V ±10 %). |
> | **SW1/SW2** | §5 `Button_Switch_SMD:SW_SPST_TL3342` symbol | That **symbol does not exist** in KiCad and neither did the `lib_symbols` entry — SW1/SW2 now use **`Switch:SW_Push`** with the (real) `Button_Switch_SMD:SW_SPST_TL3342` footprint. |
> | **U4 footprint** | §9 "copied into the project library" | It had not been copied. Now installed as `FlightControllerV2:Wio-S3_Wireless_Module` (39 pads). |
> | **U6 symbol** | §9 `FlightControllerV2:APS6404L_3SQN` | The `lib_symbols` entry was mis-named `APS6404L_3SQN` (unqualified), so U6 resolved to nothing. Fixed to the qualified name. |
>
> The finished schematic's connectivity has been **verified against KiCad's own netlister**: +3V3 = 67 nodes,
> GND = 87 nodes (separate), every signal net exactly as specified, no stray nets, **ERC = 0 errors**.

---

## 1. Scope
Build: MCU + OS flash (XSPI1) + PSRAM (XSPI1) + logging flash (SPI1) + LIS3MDL magnetometer (SPI3) + Wio-S3 (USART3) + 2× 30-pin standardized ribbon connectors (J1/J2) + full decoupling. 3.3 V supplied through ribbon (no on-board regulator).
Not built (design-around only): 6-DOF IMU (SPI5 reserved), MMC5983MA (SPI3 shared), WS2812B RGB (PA8 reserved), PCA9685 servo driver (I2C1 + ribbon PWM1-4 reserved).

---

## 2. Block diagram
```
3.3V via ribbon (4 lines) ───► VDD pins (U1) + VDDXSPI1 + VDDA + VREFP + VBAT

U1 STM32H7R3V8Tx (LQFP-100)
  XSPI1  ──► U2 W25Q128JVS (SOIC-8, OS flash, NCS1=PO0) [quad]
  XSPI1  ──► U6 APS6404L-3SQN-ZR (USON-8L 3×2mm, PSRAM, NCS2=PO1) [quad]
  SPI1   ──► U3 W25Q128JVS (SOIC-8, logging flash, CS=PC0) [x1, 10k WP/HOLD pull-up]
  SPI3   ──► U5 LIS3MDL (LGA-12 2×2mm, CS=PB1, INT=PB2, SCK=PC10, MISO=PC11, MOSI=PC12)
  FDCAN1──► J1/PA11(PA11=CAN1_RX) PA12=CAN1_TX → ribbon CAN1
  USART3──► U4 Wio-S3 (PB10=TX→GPIO44/UART0_RX, PB11=RX→GPIO43/UART0_TX, BOOT=PB12, RST=PB13)
  SPI2   ──► J1 instrument SPI (SCK=PA9, MISO=PB14, MOSI=PB15, CS1=PA4, CS2=PB0, software NSS)
  UART4 ──► J1 UART1 (PB9=TX, PB8=RX) [ribbon UART1]
  UART7 ──► J1 UART2 (PM9=TX, PM8=RX) [ribbon UART2]
  I2C1  ──► J1 I2C1 (SCL=PB6, SDA=PB7) + future PCA9685 servo driver
  TIM2  ──► J1 PWM1-4 (PA0=CH1, PA1=CH2, PA2=CH3, PA3=CH4) [PWM bank + ADC-capable]
  GPIO_ID──► PA15=GPIO_ID_A (ribbon 29), PA10=GPIO_ID_B (ribbon 30)
  SWD  ──► PA13/JTMS (SWDIO), PA14/JTCK (SWCLK), PB3 (SWO)
  NRST ──► 100nF+reset circuit; BOOT0 ──► 10k pull-down
```

---

## 3. MCU pin-by-pin (STM32H7R3V8Tx LQFP-100) — full
| Pin | Name | Net / Usage | Notes |
|---|---|---|---|
1 | VBAT | +3V3 | via ribbon |
2 | PC13 | NC | reserved |
3 | PC14 | NC | OSC32_IN reserved |
4 | PC15 | NC | reserved |
5 | PH0 | NC | OSC_IN reserved (no crystal) |
6 | PH1 | NC | OSC_OUT reserved |
7 | NRST | NRST | 100nF to GND (C29) |
8 | VSS | GND | |
9 | VDD | +3V3 | decoupling C1 (100nF) |
10 | PC0 | SPI1_NSS | U3 CS (x1) |
11 | PC1 | NC | reserved |
12 | VSSA | GND | analog ground |
13 | VREFM | GND | |
14 | VREFP | +3V3 | 100nF (C18) |
15 | VDDA | +3V3 | 100nF C7 + 1µF C8 |
16 | PA0 | PWM1 / ADC | J1 pin25 (TIM2_CH1) |
17 | PA1 | PWM2 / ADC | J1 pin26 |
18 | PA2 | PWM3 / ADC | J1 pin27 |
19 | PA3 | PWM4 / ADC | J1 pin28 |
20 | VSS | GND | |
21 | PA4 | SPI2_NSS1 | software CS1 (J1 pin22) |
22 | PA5 | SPI1_SCK | U3 SCK |
23 | VDD | +3V3 | C2 (100nF) |
24 | PA6 | SPI1_MISO | U3 MISO |
25 | PA7 | SPI1_MOSI | U3 MOSI |
26 | PB0 | SPI2_NSS2 | software CS2 (J1 pin23) |
27 | PB1 | SPI3_NSS | LIS3MDL CS |
28 | PB2 | LIS3_INT | local (mag sensor interrupt) |
29 | PO1 | XSPI1_NCS2 | U6 PSRAM CE# |
30 | VDDXSPI1 | +3V3 | C9 (100nF) |
31 | VSS | GND | |
32 | PP4 | NC | reserved (GPIO) |
33 | PP2 | XSPI1_IO2 | PSRAM IO2 |
34 | PP3 | XSPI1_IO3 | PSRAM IO3 |
35 | VSS | GND | |
36 | VDDXSPI1 | +3V3 | C10 (100nF) |
37 | PO5 | NC | XSPIM NCLK (unused) |
38 | PO4 | XSPI1_CLK | U2/U6 CLK |
39 | PP5 | NC | reserved |
40 | PP0 | XSPI1_IO0 | U2/U6 IO0 |
41 | VSS | GND | |
42 | VDDXSPI1 | +3V3 | C11 (100nF) |
43 | PP6 | NC | reserved |
44 | PO2 | NC | DQS0 (unused) |
45 | PP7 | NC | reserved |
46 | PP1 | XSPI1_IO1 | U2/U6 IO1 |
47 | VSS | GND | |
48 | VDDXSPI1 | +3V3 | C12 (100nF) |
49 | PO0 | XSPI1_NCS1 | U2 OS flash CE# |
50 | PB10 | USART3_TX | → Wio GPIO44/UART0_RX |
51 | PB11 | USART3_RX | → Wio GPIO43/UART0_TX |
52 | PB12 | BOOT | Wio BOOT (ribbon) |
53 | PB13 | RST | Wio RST |
54 | PB14 | SPI2_MISO | J1 MISO |
55 | PB15 | SPI2_MOSI | J1 MOSI |
56 | VCAP2 | +2.2µF C13 | to GND |
57 | VSS | GND | |
58 | VDD | +3V3 | C3 |
59 | PA8 | NC | reserved for WS2812B RGB |
60 | PA9 | SPI2_SCK | J1 SCK |
61 | PA10 | GPIO_ID_B | J1 pin30 |
62 | PA11 | FDCAN1_RX | J1 CAN RX (pin9) |
63 | PA12 | FDCAN1_TX | J1 CAN TX (pin10) |
64 | PA13 | SWDIO | debug |
65 | PA14 | SWCLK | debug |
66 | PA15 | GPIO_ID_A | J1 pin29 |
67 | VCAP3 | +2.2µF C14 | to GND |
68 | VSS | GND | |
69 | VDD | +3V3 | C4 |
70 | PC10 | SPI3_SCK | U5 |
71 | PC11 | SPI3_MISO | U5 |
72 | PC12 | SPI3_MOSI | U5 |
73 | PM0 | NC | VDD33USB powered (unused) |
74 | PM1 | NC | VDD33USB powered |
75 | PM2 | NC | VDD33USB powered |
76 | PM3 | NC | VDD33USB powered |
77 | VDD50USB | GND | (USB unused) |
78 | VDD33USB | GND | (USB unused) |
79 | VSSUSB | GND | (USB unused) |
80 | PM5 | NC | VDD33USB powered |
81 | PM6 | NC | VDD33USB powered |
82 | DVDD | GND | (USB HS PHY unused) |
83 | PM8 | UART7_RX | ribbon UART2 RX (J1 pin15) |
84 | PM9 | UART7_TX | ribbon UART2 TX (J1 pin14) |
85 | VDD | +3V3 | C5 |
86 | PM12 | NC | SPI5_NSS (IMU reserved) |
87 | PM11 | NC | SPI5_SCK |
88 | PM14 | NC | SPI5_MISO |
89 | PM13 | NC | SPI5_MOSI |
90 | BOOT0 | BOOT0 | 10k pull-down R8 |
91 | PB3 | SWO | debug |
92 | PB4 | NC | reserved |
93 | PB5 | NC | reserved |
94 | VCAP4 | +2.2µF C15 | to GND |
95 | VSS | GND | |
96 | VDD | +3V3 | C6 |
97 | PB6 | I2C1_SCL | J1 pin17 |
98 | PB7 | I2C1_SDA | J1 pin18 |
99 | PB8 | UART4_RX | ribbon UART1 RX (J1 pin13) |
100 | PB9 | UART4_TX | ribbon UART1 TX (J1 pin12) |

---

## 4. Net list
| Net | Devices / Pins | Notes |
|---|---|---|
+3V3 | All VDD/VDDXSPI1/VDDA/VREFP/U2/U3/U4/U5/U6/VBAT | 8 decoupling caps (C1-C6, C9-C12) |
GND | All VSS/VSSA/VREFM | |
XSPI1_NCS1 | U2 pin1 ← U1 pin49 (PO0/NCS1) | OS flash |
XSPI1_NCS2 | U6 pin1 ← U1 pin29 (PO1/NCS2) | PSRAM |
XSPI1_CLK | U2/U6 pin6 ← U1 pin38 (PO4) | |
XSPI1_IO0 | U2/U3/U6 pin5 ← U1 pin40 (PP0) | |
XSPI1_IO1 | U2/U6 pin2 ← U1 pin46 (PP1) | |
XSPI1_IO2 | U2/U3/U6 pin3 ← U1 pin33 (PP2) | |
XSPI1_IO3 | U2/U3/U6 pin7 ← U1 pin34 (PP3) | |
XSPI1_DQS0 | U2/U3/U6 pin2? No — DQS0 unused (PO2 NC) | |
SPI1_NSS | U3 pin1 ← U1 pin10 (PC0) | |
SPI1_SCK | U3 pin6 ← U1 pin22 (PA5) | |
SPI1_MISO | U3 pin2 ← U1 pin24 (PA6) | |
SPI1_MOSI | U3 pin5 ← U1 pin25 (PA7) | |
SPI3_SCK | U5 pin1 ← U1 pin70 (PC10) | |
SPI3_MISO | U5 pin11 ← U1 pin71 (PC11) | |
SPI3_MOSI | U5 pin9 ← U1 pin72 (PC12) | |
SPI3_NSS | U5 pin10 ← U1 pin27 (PB1) | |
LIS3MDL_INT | U5 pin7 ← U1 pin28 (PB2) | |
SPI2_SCK | J1 pin19 ← U1 pin60 (PA9) | |
SPI2_MOSI | J1 pin20 ← U1 pin55 (PB15) | |
SPI2_MISO | J1 pin21 ← U1 pin54 (PB14) | |
SPI2_CS1 | J1 pin22 ← U1 pin21 (PA4) | software |
SPI2_CS2 | J1 pin23 ← U1 pin26 (PB0) | software |
UART3_TX | U4 pin8 ← U1 pin50 (PB10) | |
UART3_RX | U4 pin7 ← U1 pin51 (PB11) | |
WIO_BOOT | U4 pin14 ← U1 pin52 (PB12) | |
WIO_RST | U4 pin15 ← U1 pin53 (PB13) | |
CAN1_TX | J1 pin9 ← U1 pin63 (PA12) | |
CAN1_RX | J1 pin10 ← U1 pin62 (PA11) | |
UART1_TX | J1 pin12 ← U1 pin100 (PB9) | |
UART1_RX | J1 pin13 ← U1 pin99 (PB8) | |
UART2_TX | J1 pin14 ← U1 pin84 (PM9) | |
UART2_RX | J1 pin15 ← U1 pin83 (PM8) | |
I2C1_SCL | J1 pin17 ← U1 pin97 (PB6) | |
I2C1_SDA | J1 pin18 ← U1 pin98 (PB7) | |
PWM1 | J1 pin25 ← U1 pin16 (PA0) | |
PWM2 | J1 pin26 ← U1 pin17 (PA1) | |
PWM3 | J1 pin27 ← U1 pin18 (PA2) | |
PWM4 | J1 pin28 ← U1 pin19 (PA3) | |
GPIO_ID_A | J1 pin29 ← U1 pin66 (PA15) | |
GPIO_ID_B | J1 pin30 ← U1 pin61 (PA10) | |
SWDIO | U1 pin64 (PA13) | |
SWCLK | U1 pin65 (PA14) | |
SWO | U1 pin91 (PB3) | |
NRST | U1 pin7 ← SW1 | |
BOOT0 | U1 pin90 ← SW2 (10k R8 to GND) | |
VCAP2 | U1 pin56 ← C13 2.2µF | |
VCAP3 | U1 pin67 ← C14 2.2µF | |
VCAP4 | U1 pin94 ← C15 2.2µF | |

---

## 5. Component / BOM list (reference designators)
| Ref | Value / Part | Footprint | Library / Notes |
|---|---|---|---|
| U1 | STM32H7R3V8Tx | Package_QFP:LQFP-100_14x14mm_P0.5mm | MCU_ST_STM32H7 |
| U2 | W25Q128JVS (16MB OS) | Package_SO:SOIC-8_5.3x5.3mm_P1.27mm | Memory_Flash |
| U3 | W25Q128JVS (16MB log) | Package_SO:SOIC-8_5.3x5.3mm_P1.27mm | Memory_Flash |
| U6 | APS6404L-3SQN-ZR (8MB PSRAM) | APMemory_USON-8L_3x2mm_P0.5mm (custom) | NEW footprint; 8 pads x=±1.25, y=[±0.75,±0.25] |
| U5 | LIS3MDL | Package_LGA:LGA-12_2x2mm_P0.5mm | Sensor_Magnetic |
| U4 | Wio-S3 | FlightControllerV2:Wio-S3_Wireless_Module (project .pretty) | Wio-S3_Wireless_Module_Kicad_File |
| J1 | 30-pin ribbon socket (left) | Connector_FFC-FPC:Hirose_FH12-30S-0.5SH_1x30-1MP_P0.50mm_Horizontal | rename from RibbonCable |
| J2 | 30-pin ribbon socket (right) | same as J1 | NEW |
| C1 | 100nF (VDD) | Capacitor_SMD:C_0603_1608Metric | |
| C2 | 100nF (VDD) | C_0603 | |
| C3 | 100nF (VDD) | C_0603 | |
| C4 | 100nF (VDD) | C_0603 | |
| C5 | 100nF (VDD) | C_0603 | |
| C6 | 100nF (VDD) | C_0603 | |
| C7 | 100nF (VDDA) | C_0603 | |
| C8 | 1µF (VDDA bulk) | C_0603 | |
| C9 | 100nF (VDDXSPI1) | C_0603 | |
| C10 | 100nF (VDDXSPI1) | C_0603 | |
| C11 | 100nF (VDDXSPI1) | C_0603 | |
| C12 | 100nF (VDDXSPI1) | C_0603 | |
| C13 | 2.2µF ±20% (VCAP2) | Capacitor_SMD:C_0603_1608Metric | X5R, ESR<100mΩ |
| C14 | 2.2µF (VCAP3) | C_0603 | |
| C15 | 2.2µF (VCAP4) | C_0603 | |
| C16 | 100nF (VDD33USB→GND) | C_0603 | (USB unused) |
| C17 | 100nF (VBAT) | C_0603 | |
| C18 | 100nF (VREFP) | C_0603 | |
| C19 | 10µF (bulk +3V3) | Capacitor_SMD:C_0805_2012Metric | |
| C20 | 100nF (U2 decoupling) | C_0603 | near SOIC |
| C21 | 100nF (U3 decoupling) | C_0603 | near SOIC |
| C22 | 1µF (U6 decoupling) | C_0603 | near USON |
| C23 | 100nF (U6 decoupling) | C_0603 | near USON |
| C24 | 100nF (U5 Vdd) | C_0603 | |
| C25 | 100nF (U5 Vdd_IO) | C_0603 | |
| C26 | 10nF (U5 C1 pin4) | C_0603 | |
| C27 | 100nF (U4 VCC decoupling) | C_0603 | |
| C28 | 10µF (U4 VCC bulk) | C_0805 | |
| C29 | 100nF (NRST) | C_0603 | |
| R1 | 10k (XSPI1_NCS1 pull-up) | Resistor_SMD:R_0603_1608Metric | PSRAM CE# must be high at power-up |
| R2 | 10k (XSPI1_NCS2 pull-up) | R_0603 | |
| R3 | 100k (XSPI1_CLK pull-down) | R_0603 | PSRAM CLK must be low at power-up |
| R4 | 100k (XSPI1_IO0 pull-down) | R_0603 | |
| R5 | 100k (XSPI1_IO1 pull-down) | R_0603 | |
| R6 | 100k (XSPI1_IO2 pull-down) | R_0603 | |
| R7 | 100k (XSPI1_IO3 pull-down) | R_0603 | |
| R8 | 10k (BOOT0 pull-down) | R_0603 | |
| R9 | 10k (U3 /WP# pull-up) | R_0603 | |
| R10 | 10k (U3 /HOLD# pull-up) | R_0603 | |
| SW1 | SPST push (reset) | Button_Switch_SMD:SW_SPST_TL3342 | |
| SW2 | SPST push (BOOT0) | SW_SPST_TL3342 | |

---

## 6. Memory bus assignment
- **XSPI1** (U2 + U6): shared quad bus — IO0-IO3 + CLK, hardware chip-selects NCS1 (U2) and NCS2 (U6). Memory-mapped by STM32. No pull-ups (U2): driven directly by MCU. Pull-downs on CLK + IO0-IO3 (R3-R7) and pull-ups on NCS (R1,R2): ensures PSRAM starts in standby with CE# high and CLK/IO low (per APM §7).
- **SPI1** (U3): PA5/PA6/PA7, software CS PC0. Plain SPI x1 mode for logging. 10k pull-ups on WP#/HOLD# (R9,R10) to prevent floating.

---

## 7. Power tree
- **Input**: 3.3V via ribbon (4 lines × J1, 4 lines × J2). Peak budget ≥500mA (Wio-S3 WiFi TX). No on-board regulator.
- **VDD** (6 pins): C1-C6 (100nF) local.
- **VDDA** (15): C7 (100nF) + C8 (1µF).
- **VDDXSPI1** (30,36,42,48): C9-C12 (100nF).
- **VCAP2/3/4** (56,67,94): C13-C15 (2.2µF ±20%, ESR<100mΩ). No VCAP1 on LQFP100.
- **VREFP/VREFM** (14/13): C18 (100nF), VREFM→GND.
- **VBAT** (1): C17 (100nF), tied to +3V3.
- **DVDD** (82): GND (no USB OTG HS PHY).
- **VDD33USB** (78): GND (USB unused). Consequence: PM0/PM1/PM2/PM3/PM5/PM6 unusable → NC.
- **VDD50USB** (77): GND.
- **VSSUSB** (79): GND.

---

## 8. Ribbon connector standard (identical J1 & J2, 30-pin) — **SUPERSEDED by rev B**
Connector: Hirose FH12-30S-0.5SH 1x30 FPC horizontal (0.5mm pitch, 3mm body length, 30 pins). Both connectors have identical pinout.

> **The table below is rev A and is OUT OF DATE.** The implemented standard is **rev B**, documented in
> full in **`RIBBON_STANDARD.md`** (pin table, rationale, SI caveats, revision history). Implemented
> mapping: GND = 1,3,5,7,11,17,20 · +3V3 = 2,4,6,8 · CAN1 = 9/10 · **SPI2 = 12–16** · **I2C1 = 18/19** ·
> **UART4 = 21/22** · **UART7 = 23/24** · PWM1–4 = 25–28 · GPIO_ID = 29/30.
> Reason for the change: rev A left SPI2 (the fastest bus) with **no adjacent ground** and put
> open-drain I2C directly beside SPI2_SCK. rev B grounds both sides of SPI2 and brackets I2C.

| Pin | Signal | Direction / Note |
|---|---|---|
1 | GND | |
2 | +3V3 | |
3 | GND | |
4 | +3V3 | |
5 | GND | |
6 | +3V3 | |
7 | GND | |
8 | +3V3 | |
9 | CAN1_TX | PA12 |
10 | CAN1_RX | PA11 |
11 | GND | |
12 | UART1_TX | PB9 |
13 | UART1_RX | PB8 |
14 | UART2_TX | PM9 |
15 | UART2_RX | PM8 |
16 | GND | |
17 | I2C1_SCL | PB6 |
18 | I2C1_SDA | PB7 |
19 | SPI2_SCK | PA9 |
20 | SPI2_MOSI | PB15 |
21 | SPI2_MISO | PB14 |
22 | SPI2_CS1 | PA4 (left instrument) |
23 | SPI2_CS2 | PB0 (right instrument) |
24 | GND | |
25 | PWM1 | PA0 (TIM2_CH1) |
26 | PWM2 | PA1 (TIM2_CH2) |
27 | PWM3 | PA2 (TIM2_CH3) |
28 | PWM4 | PA3 (TIM2_CH4) |
29 | GPIO_ID_A | PA15 |
30 | GPIO_ID_B | PA10 |

Total: 4×3V3, 7×GND, 19 signals. Peak ≥500mA.

---

## 9. Footprint / library plan
- Project symbol library: `FlightControllerV2/FlightControllerV2.kicad_sym` → register in project sym-lib-table.
- Project footprint library: `FlightControllerV2/FlightControllerV2.pretty` → register in project fp-lib-table.
- Custom footprint: `APMemory_USON-8L_3x2mm_P0.5mm.kicad_mod`. As built (rebuilds from this spec):
  8 SMD rect pads **0.80 × 0.25 mm at x = ±1.45 mm**, rows y = ±0.25 and ±0.75 mm (0.50 mm pitch) —
  the 0.25 mm dimension runs across the pitch, the 0.80 mm dimension along the lead. F.Fab outline =
  the exact 3.0 × 2.0 mm body; F.CrtYd = pads + 0.25 mm (±2.1 × ±1.25 mm); F.SilkS = two horizontal
  lines at y = ±1.2 mm (the pin-free edges) plus a pin-1 tick, deliberately **not** a closed box, so the
  silkscreen never crosses the pad copper. No exposed pad.
- Wio-S3 footprint copied into the project library (`FlightControllerV2:Wio-S3_Wireless_Module`) from `/Users/isaac/Downloads/Wio-S3_Wireless_Module_Kicad_File/Wio-S3 Wireless Module.kicad_mod`.

---

## 10. Deferred feature design-around (NOT built)
| Feature | Reserved pins/nets | Design note |
|---|---|---|
6-DOF IMU (ISM6HGK256X or MPU-6050) | SPI5 (PM11/PM12/PM13/PM14) + 1 extra CS | SPI5 currently NC; choose non-BGA alternative |
MMC5983MA magnetometer | SPI3 (same bus as LIS3MDL, different CS) | Same bus, different CS pin |
WS2812B RGB | PA8 (NC) + bulk cap | 3.3V dimming caveat |
8-10 servo outputs | Ribbon PWM1-4 (PA0-3) + PCA9685 (I2C1 PB6/7) | Separate instrument board |

---

## 11. Risk log (updated session 3)
| # | Status | Note |
|---|---|---|
R1 | **CLOSED** — USON-8L 3×2mm ZR has **NO exposed pad** (signal table 8 signals; POD bottom view shows 8 pads only; Micronix AN0159 refers to exposed metal area for WSON/flash variants, not this PSRAM) | Footprint built with 8 pads only |
R2 | **CLOSED** — U2 (quad) no pull-ups; U3 (plain SPI) 10k WP#/HOLD# pull-ups (R9,R10) |
R3 | **PENDING** — no crystal fitted (HSE reserved PH0/PH1); user to confirm |
R4 | **CLOSED** — ribbon pinout standardized, documented, identical J1/J2 |
R5 | **CLOSED** — LGA-12 2×2mm footprint (ST standard) accepted |

---

## 12. Footnote — pin-1 orientation
Per datasheet section 3.1 top-view ASCII: pin 1 (CE#) = top-left, 2 (SO/SIO1), 3 (SIO2), 4 (VSS) bottom-left; 5 (SI/SIO0) bottom-right, 6 (SCLK), 7 (SIO3), 8 (VDD) top-right. POD top-view dimple (red circle) at bottom-right is the package reference mark, NOT a pin-1 indicator in the standard convention; the 0.15x45° chamfer at the package bottom is the pin-1 identification feature. Footprint orientated accordingly: pin 1 at top-left of footprint, reference silkscreen at top-left.
