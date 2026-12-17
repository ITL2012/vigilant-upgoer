# Daughterboard: u-blox MAX-M10S GNSS + Wio-S3

Companion to the Flight Controller v2 (main board). Plugs into the 50-pin
ribbon (J1/J2) and carries the GNSS receiver and the Wi-Fi MCU.

## 1. Interface to the main board

50-pin ribbon, identical on J1 and J2 (see the main board's netlist). This
board uses one of the two connectors; the other is available for a second
daughterboard.

| Ribbon pin | Signal | Use on this board |
|---|---|---|
| 2,3,4,5 | +3V3_RAW | 3.3 V in (4 conductors, >= 500 mA budget) |
| 1,6,9,11,14,17,20,25,30,41,44,50 | GND | return |
| 26 | USART3_TX | -> Wio-S3 RX (GNSS console) |
| 27 | USART3_RX | <- Wio-S3 TX |
| 28 | WIO_RST | -> Wio-S3 EN |
| 29 | WIO_BOOT | -> Wio-S3 IO0 (boot strap) |
| 33 | PWM1 | -> Wio-S3 PWM0 (optional LED / ESC passthrough) |

Unassigned ribbon signals (CAN, SPI2, I2C1, UART4/7/8, PWM2-8, GPIO_*) are
brought to a 2x? header so the board stays useful without a redesign.
Per the project rules, **no PWM pin is ever used as a ground**.

## 2. MAX-M10S GNSS receiver

- Part: u-blox MAX-M10S, 18-pad LCC, 9.7 x 10.1 x 2.5 mm
- Symbol: `RF_GPS:MAX-M10S` (KiCad 10)
- Footprint: `RF_GPS:ublox_MAX` — 18 pads, 1.1 mm pitch, 0.8 mm wide
  (0.7 mm at the 4 corner pads), matching u-blox's MAX-M10S integration
  manual Table 44.
- Supply: 2.7-3.6 V (MAX-M10S is a 3.3 V part) -> +3V3_RAW with a 100 nF
  decoupling close to VCC and a 10 uF bulk.
- Antenna: RF_IN pin -> U.FL / IPEX antenna connector, with a DC block and
  matching. The MAX-M10S has an internal DC block, so only the RF trace
  matters: 50 ohm coplanar, kept short, GND vias around it.
  **Current-board exception (2026-12-08):** the saved `GNSS_RF_IN` route does
  not yet meet this requirement. Independent geometry checks measured 16.878 mm,
  two signal vias, 14.308 mm on B.Cu, and incomplete opposite-layer GND coverage.
  Re-route and verify the launch against the real fab stackup before fabrication;
  see `../STATUS.md`.
  The controlling references are u-blox `UBX-20053088` R05 (2026-04-28),
  section 4.4, and Hirose's U.FL Series Catalog (2025-08-01), receptacle page 12.
  u-blox requires a 50 ohm coplanar waveguide with ground on the second layer,
  solid GND beneath all RF parts, the shortest practical route, and GND vias
  filling the surrounding plane. Keep digital currents and circuits out of the
  RF area, terminate plane stubs with vias, and review the specified 5 mm RF
  separation requirement. Hirose's recommended mounting pattern and its
  no-conductive-traces area govern J2; retain and verify `top_keepout` during
  the correction. The saved 1.51 mm FR4 / Er 4.5 / 35 um copper stackup is
  nominal metadata, not a manufacturer-qualified impedance stackup: obtain
  the fabricator's dielectric, copper, plating, and solder-mask data before
  fixing the final CPWG width and gap or claiming 50 ohm compliance.
- Backup supply: V_BCKP pin -> 100 nF to GND (or to a small supercap if the
  backup time matters). Datasheet says leave open if unused; we tie it to a
  100 nF. **It does not keep time across a power cycle**: the bridging time is
  `C·ΔV/I = 100 nF x 1.85 V / 3 uA ≈ 62 ms`. A supercap or a coin cell is needed for real
  backup; this arrangement just keeps the net ERC-clean and costs nothing.
- UART: TXD -> Wio-S3 UART RX, RXD <- Wio-S3 UART TX, **no level shifter**. The
  74AHCT1G125 that used to be here was removed: it needs **4.5–5.5 V**, and this board
  feeds it 3.3 V, so it was both broken *and* unnecessary — MAX-M10S's VCC_IO is tied to
  +3V3_RAW, so the module's I/O is 3.3 V CMOS and the Wio-S3 (ESP32-S3) is 3.3 V tolerant.
- I2C: GNSS_SCL / GNSS_SDA carry **R4 / R5, 4.7 kohm to +3V3_RAW**. The receiver's own
  pull-ups are only 8–40 kohm (at VIO_SEL open), which is workable at 100 kHz but is the
  weakest link on the bus.
- PPS: timepulse output -> header pin for timestamping.
- RESET and EXTINT: tied with a pull-up / brought to the header.

## 3. Wio-S3 module

- Part: Seeed **Wio-S3-IPEX, SKU 100020327** (ESP32-S3 + flash + PSRAM),
  castellated module. This variant carries onboard IPEX connectors for both
  Wi-Fi/BT and LoRa antennas. Do not substitute SKU 100079384 (-N): that version
  exposes bare RF pads on pins 18 and 37, which are no-connected here.
- Symbol + footprint: `FlightControllerV2:Wio-S3` /
  `FlightControllerV2:Wio-S3_Wireless_Module`.
- Supply: +3V3_RAW -> the module's **3.3 V pin**. There is no 5 V pin.
- Decoupling: 10 uF bulk + 100 nF at the module's 3V3 pin.
- EN: 10 k pull-up to 3.3 V + 1 uF to GND, plus WIO_RST from the ribbon and
  a BOOT button (IO0 to GND) with the WIO_BOOT strap.
- Antennas: attach both external antennas to the module's IPEX connectors and
  preserve cable/connector clearance away from the MAX-M10S antenna area.

## 4. Board outline

- **The main board's outline exactly**: a 66 mm circle with three flats, 65.02 x 58.79 mm,
  2-layer, 1.6 mm — byte-identical to the main board and the power board, so the three stack
  with the same drill file. (An earlier version of this document said 45 x 30 mm rounded
  rectangle with 2 holes; that was wrong.)
- MAX-M10S at the top-left with its antenna edge facing the board edge.
- Wio-S3 at the bottom-right with its antenna end facing the board edge.
- U.FL connector on the top edge, directly above the MAX-M10S RF_IN.
- 50-pin FFC receptacle on the bottom edge (mates the main board ribbon).
- Mounting holes: **4 x M2.5**, the main board's 40 x 40 mm pattern, all plated and on GND.
- GND pour on both layers; RF trace on F.Cu with GND via fence.

## 5. Parts list

| Ref | Part | Footprint |
|---|---|---|
| U1 | MAX-M10S | RF_GPS:ublox_MAX |
| U2 | Wio-S3 | FlightControllerV2:Wio-S3_Wireless_Module |
| R4, R5 | 4.7 kohm I2C pull-ups | `Resistor_SMD:R_0402_1005Metric` |
| J1 | 50-pin FFC receptacle | `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal` |
| J2 | U.FL antenna | `Connector_Coaxial:U.FL-R-SMT1_Vertical` |
| J3 | 2x10 header (spare signals) | Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical |
| C1, C2 | 100 nF | Capacitor_SMD:C_0402_1005Metric |
| C3, C4 | 10 uF | Capacitor_SMD:C_0805_2012Metric |
| C5 | 1 uF (Wio EN) | Capacitor_SMD:C_0603_1608Metric |
| C6 | 100 nF (V_BCKP) | Capacitor_SMD:C_0402_1005Metric |
| R1, R2, R3 | 10 k (Wio EN pull-up, GNSS reset pull-up, BOOT strap) | `Resistor_SMD:R_0402_1005Metric` |
| R4, R5 | 4.7 k (GNSS I2C pull-ups) | `Resistor_SMD:R_0402_1005Metric` |
| SW1 | BOOT button | Button_Switch_SMD:SW_SPST_TL3342 |
| L1 | 27 nH antenna matching (optional) | Inductor_SMD:L_0402_1005Metric |
| FB1 | ferrite on antenna feed (optional) | Inductor_SMD:L_0402_1005Metric |
| H1, H2 | M2.5 mounting hole | MountingHole:MountingHole_2.7mm_M2.5 |
