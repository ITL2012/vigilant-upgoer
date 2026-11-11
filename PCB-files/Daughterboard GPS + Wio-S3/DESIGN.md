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
- Backup supply: V_BCKP pin -> 100 nF to GND (or to a small supercap if the
  backup time matters). Datasheet says leave open if unused; we tie it to a
  100 nF so the module keeps time over short power cycles.
- UART: TXD -> Wio-S3 UART RX, RXD <- Wio-S3 UART TX, 1.8 V logic level
  shifting needed: MAX-M10S VCC_IO is 1.65-3.6 V but the I/O is 1.8 V
  CMOS. The Wio-S3 (ESP32-S3) is 3.3 V CMOS and *is* 3.3 V tolerant, so the
  1.8 V output from the module is the problem. Use a 2-transistor level
  shifter (or 74AHCT1G125, which accepts 1.8 V in and drives 3.3 V out).
  Chosen: **74AHCT1G125** level shifter, 3.3 V supply, 1.8 V-tolerant input.
- PPS: timepulse output -> header pin for timestamping.
- RESET and EXTINT: tied with a pull-up / brought to the header.

## 3. Wio-S3 module

- Part: Seeed Wio-S3 (ESP32-S3 + 2 MB flash + 8 MB PSRAM), castellated
  module, 2.54 mm pitch, 18+18 pins.
- Symbol + footprint: already in the project as
  `FlightControllerV2:Wio-S3` / `FlightControllerV2:Wio-S3_Wireless_Module`.
- Supply: +3V3_RAW -> Wio-S3 5V/VCC pin (the Wio-S3 accepts 5 V on its
  5 V pin; its 3V3 pin is the output of its own regulator). We feed the
  module's **3.3 V pin** from our +3V3_RAW and leave the 5 V pin unconnected
  so the module's on-board regulator is not back-fed.
- Decoupling: 10 uF bulk + 100 nF at the module's 3V3 pin.
- EN: 10 k pull-up to 3.3 V + 1 uF to GND, plus WIO_RST from the ribbon and
  a BOOT button (IO0 to GND) with the WIO_BOOT strap.
- Antenna: the Wio-S3 has a certified PCB antenna; keep the antenna-end
  region clear of copper and keep it away from the MAX-M10S antenna area.

## 4. Board outline

- 45 x 30 mm rounded rectangle (4 mm corner radius), 2-layer, 1.6 mm.
- MAX-M10S at the top-left with its antenna edge facing the board edge.
- Wio-S3 at the bottom-right with its antenna end facing the board edge.
- U.FL connector on the top edge, directly above the MAX-M10S RF_IN.
- 50-pin FFC receptacle on the bottom edge (mates the main board ribbon).
- Mounting holes: 2 x M2.5 at the remaining corners.
- GND pour on both layers; RF trace on F.Cu with GND via fence.

## 5. Parts list

| Ref | Part | Footprint |
|---|---|---|
| U1 | MAX-M10S | RF_GPS:ublox_MAX |
| U2 | Wio-S3 | FlightControllerV2:Wio-S3_Wireless_Module |
| U3 | 74AHCT1G125 level shifter | Package_TO_SOT_SMD:SOT-23-5 |
| J1 | 50-pin FFC receptacle | Connector_Hirose:FH12-50S-0.5SH |
| J2 | U.FL antenna | Connector_Coaxial:U.FL-R-SMT1_Vertical |
| J3 | 2x10 header (spare signals) | Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical |
| C1, C2 | 100 nF | Capacitor_SMD:C_0402_1005Metric |
| C3, C4 | 10 uF | Capacitor_SMD:C_0805_2012Metric |
| C5 | 1 uF (Wio EN) | Capacitor_SMD:C_0603_1608Metric |
| C6 | 100 nF (V_BCKP) | Capacitor_SMD:C_0402_1005Metric |
| R1, R2 | 10 k (EN pull-up, level shifter) | Resistor_SMD:R_0402_1005Metric |
| R3 | 10 k (BOOT pull-up) | Resistor_SMD:R_0402_1005Metric |
| SW1 | BOOT button | Button_Switch_SMD:SW_SPST_TL3342 |
| L1 | 27 nH antenna matching (optional) | Inductor_SMD:L_0402_1005Metric |
| FB1 | ferrite on antenna feed (optional) | Inductor_SMD:L_0402_1005Metric |
| H1, H2 | M2.5 mounting hole | MountingHole:MountingHole_2.7mm_M2.5 |
