# Sourcing - Flight controller v2

**Regenerated 2026-11-17 from the schematic's own BOM** (`kicad-cli sch export bom`),
so every row matches what is on the board. The part-number column is filled only
where the part is actually named; the passives are ordered by value, footprint and
the notes at the bottom.

The earlier version of this file listed the same part (TPS63060DSCR) on all 98 rows;
that table was a placeholder and has been replaced.

| Refs | Value | Footprint | Part number |
|---|---|---|---|
| C1, C2, C3, C4, C5, +22 more | 100nF | `Capacitor_SMD:C_0603_1608Metric` | see notes |
| C8, C22, C30, C31, C32 | 1uF | `Capacitor_SMD:C_0603_1608Metric` | see notes |
| C13, C14, C15, C42 | 2.2uF | `Capacitor_SMD:C_0603_1608Metric` | see notes |
| C19 | 10uF | `Capacitor_SMD:C_0805_2012Metric` | see notes |
| C39, C40, C41 | 10uF | `Capacitor_SMD:C_0603_1608Metric` | see notes |
| D1 | RGB LED common anode | `LED_SMD:LED_Cree-PLCC4_3.2x2.8mm_CCW` | still to choose |
| D2 | PESD5V0S2BA | `Diode_SMD:D_SOD-323` | Diodes PESD5V0S2BA, SOD-323 |
| D3 | LED_GREEN | `LED_SMD:LED_0603_1608Metric` | still to choose |
| D4 | LED_AMBER | `LED_SMD:LED_0603_1608Metric` | still to choose |
| D5 | LED_RED | `LED_SMD:LED_0603_1608Metric` | still to choose |
| F1 | Polyfuse 1.5A PTSLR06036V150 | `Fuse:Fuse_0603_1608Metric` | Eaton PTSLR06036V150, 0603, 1.5 A hold |
| H1, H2, H3, H4 | MountingHole_2.7mm_M2.5 | `MountingHole:MountingHole_2.7mm_M2.5_Pad` | still to choose |
| J1 | 50-pin ribbon (left) | `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal` | Hirose FH12-50S-0.5SH, 50 pos, 0.5 mm, horizontal |
| J2 | 50-pin ribbon (right) | `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal` | Hirose FH12-50S-0.5SH, 50 pos, 0.5 mm, horizontal |
| J3 | USB-C GCT USB4105 | `Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal` | GCT USB4105-xx-A, USB-C receptacle, 16 pos |
| J4 | SWD debug | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | still to choose |
| J11 | microSD_HC_Hirose_DM3D-SF | `Connector_Card:microSD_HC_Hirose_DM3D-SF` | Hirose DM3D-SF, microSD, push-push |
| Q1 | DMP2035U | `Package_TO_SOT_SMD:SOT-23` | DMP2035U, P-channel MOSFET, SOT-23 |
| R1, R2, R4, R5, R6, +11 more | 10k | `Resistor_SMD:R_0603_1608Metric` | see notes |
| R3, R15, R16 | 100k | `Resistor_SMD:R_0603_1608Metric` | see notes |
| R11, R12 | 5.1k | `Resistor_SMD:R_0603_1608Metric` | see notes |
| R13, R14 | 0 | `Resistor_SMD:R_0603_1608Metric` | still to choose |
| R19, R20 | 4.7k | `Resistor_SMD:R_0603_1608Metric` | see notes |
| R22, R23, R24 | 1k | `Resistor_SMD:R_0603_1608Metric` | see notes |
| R29 | 130 | `Resistor_SMD:R_0603_1608Metric` | see notes |
| R30, R31 | 120 | `Resistor_SMD:R_0603_1608Metric` | see notes |
| SW1 | Reset | `Button_Switch_SMD:SW_SPST_TL3342` | TL3342, SMD tact switch |
| SW2 | BOOT0 | `Button_Switch_SMD:SW_SPST_TL3342` | TL3342, SMD tact switch |
| U1 | STM32H7R3Z8T6 | `Package_QFP:LQFP-144_20x20mm_P0.5mm` | ST STM32H7R3Z8T6, LQFP-144 20x20 mm |
| U2, U3 | W25Q128JVS | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` | Winbond W25Q128JVSIQ, SOIC-8 208 mil |
| U5 | LIS3MDL | `Package_LGA:LGA-12_2x2mm_P0.5mm` | OBSOLETE on the board: LIS3MDL -> LIS2MDLTR (same LGA 2x2 12-lead) |
| U6 | APS6404L-3SQN-ZR | `FlightControllerV2:APMemory_USON-8L_3x2mm_P0.5mm` | APMemory APS6404L-3SQN-ZR, USON-8 3x2 mm |
| U7 | LSM6DS3 | `Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y` | OBSOLETE on the board: LSM6DS3TR -> LSM6DSOTR or LSM6DS3TR-C (same LGA-14) |
| U8 | BMP581 | `FlightControllerV2:Bosch_LGA-10_2x2mm_P0.5mm_LayoutBorder3x2y` | Bosch BMP581, LGA-10 2x2 mm |
| U9 | LPS22HH | `Package_LGA:ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y` | ST LPS22HH, HLGA-10 2x2 mm |
| U10 | USBLC6-2SC6 | `Package_TO_SOT_SMD:SOT-23-6` | ST USBLC6-2SC6, SOT-23-6 |

## Notes

- **Passives.** Order by value and footprint: 0603 X7R 16 V for the 100 nF and 1 uF
  parts, 0603 X5R 10 V for the 2.2 uF VCAP capacitors, 0805 X5R 10 V for the 10 uF
  bulk caps. The 100 nF decoupling capacitors are 27 parts of the 98 - they dominate
  the bill of materials and are worth buying from one supplier.
- **C42** is the VCAP1 capacitor (U1 pin 43) and **C13/C14/C15** are VCAP2/3/4.
  DS14360 gives each VCAP pin its own capacitor; a 2.2 uF 0603 X5R 6.3 V is the
  usual choice.
- **U5 and U7 are marked obsolete** on the BOM and need a substitution decision:
  LIS3MDL -> LIS2MDLTR and LSM6DS3TR -> LSM6DSOTR (or LSM6DS3TR-C). All three
  are the same land pattern, so no PCB change.
- **U1 (STM32H7R3Z8T6)** has a long lead time at DigiKey; ST's own eStore has had it
  in stock.
- **U8 (BMP581)** and **U9 (LPS22HH)** are not in the JLCPCB catalogue in any
  quantity worth having; they come from Mouser/DigiKey/Arrow.
- **J1/J2's mechanical (MP) pad** is currently unconnected on both the schematic and
  the board. Hirose's drawing leaves it optional; tying it to GND is the usual
  choice and would need a pin added to the `Conn_01x50` symbol.

## Still to choose

- the RGB LED on D1 (a low-Vf common-anode part; the board's footprint is
  `LED_Cree-PLCC4_3.2x2.8mm_CCW`) and the three discrete LEDs D3/D4/D5
- the value and part for J4's 2.54 mm header and for the M2.5 standoffs
- the buzzer on the power board must be an ACTIVE (self-oscillating) type unless
  the buzzer moves to ribbon pin 49 - see `RIBBON_STANDARD.md` §3.4
- an HSE crystal for the flight controller, if one is fitted: DS14360 allows
  4-50 MHz, and ST's worked example is a 16 MHz crystal with CL = 8 pF and two
  10 pF C0G load capacitors (CL = (C1*C2)/(C1+C2) + 3 pF = 5 + 3 = 8 pF)

