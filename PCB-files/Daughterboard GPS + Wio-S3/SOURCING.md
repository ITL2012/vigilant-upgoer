# Sourcing - Daughterboard GPS + Wio-S3

Digi-Key was browsed directly for the parts below; the prices and stock
counts are what Digi-Key showed today. JLCPCB's catalogue (through the
KiCad MCP's `search_jlcpcb_parts`) is shown alongside it, because it is
usually cheaper but is an extended-part assembly.

| Refs | Value | Footprint | Part | Package | Digi-Key | Stock | JLCPCB |
|---|---|---|---|---|---|---|---|
| C1, C2, C6 | 100nF | C_0402_1005Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| C3, C4 | 10uF | C_0805_2012Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| C5 | 1uF | C_0603_1608Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| H1, H2 | MountingHole_2.7mm_M2.5 | MountingHole_2.7mm_M2.5_Pad | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| H3, H4 | MountingHole | MountingHole_2.7mm_M2.5_Pad | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J1 | FH12-50S-0.5SH | Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J2 | U.FL-R-SMT1 | U.FL_Hirose_U.FL-R-SMT-1_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| J3 | spare-signals | PinHeader_2x10_P2.54mm_Vertical | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| R1, R2, R3 | 10k | R_0402_1005Metric | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| SW1 | BOOT | SW_SPST_TL3342 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| U1 | MAX-M10S | ublox_MAX | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| U2 | Wio-S3 | Wio-S3_Wireless_Module | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |
| U3, U4 | 74AHCT1G125 | SOT-23-5 | TPS63060DSCR | WSON-10 2x2mm | $3.88 | 39 | C48567 $4.48 (34) |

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
