# Sourcing - Daughterboard GPS + Wio-S3

**Regenerated 2026-11-18 from the schematic's own BOM** (`kicad-cli sch export bom`), so
every row matches what is on the board. The part-number column is filled only where the
part is actually named; the passives are ordered by value and footprint.

The previous version of this file listed the same part (TPS63060DSCR) on every row — it
was a placeholder table, not real sourcing data.

| Refs | Value | Footprint | Part number |
|---|---|---|---|
| C1, C2, C6 | 100nF | `Capacitor_SMD:C_0402_1005Metric` | passives — see notes |
| C3, C4 | 10uF | `Capacitor_SMD:C_0805_2012Metric` | passives — see notes |
| C5 | 1uF | `Capacitor_SMD:C_0603_1608Metric` | **1 uF** — Wio-S3 EN RC |
| H1, H2, H3, H4 | MountingHole_2.7mm_M2.5 | `MountingHole:MountingHole_2.7mm_M2.5_Pad` | passives — see notes |
| J1 | FH12-50S-0.5SH | `Connector_FFC-FPC:Hirose_FH12-50S-0.5SH_1x50-1MP_P0.50mm_Horizontal` | **FH12-50S-0.5SH** — Hirose 50-pin FFC receptacle, 0.5 mm |
| J2 | U.FL-R-SMT1 | `Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical` | **U.FL-R-SMT1** — Hirose U.FL antenna connector |
| J3 | spare-signals | `Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical` | **2x10 2.54 mm** — spare-signals header |
| R1, R2, R3 | 10k | `Resistor_SMD:R_0402_1005Metric` | passives — see notes |
| R4, R5 | 4.7k | `Resistor_SMD:R_0402_1005Metric` | passives — see notes |
| SW1 | BOOT | `Button_Switch_SMD:SW_SPST_TL3342` | **BOOT button** — Wio-S3 IO0 to GND |
| U1 | MAX-M10S | `RF_GPS:ublox_MAX` | **MAX-M10S** — u-blox GNSS, 18-pad LCC |
| U2 | Wio-S3-IPEX | `FlightControllerV2:Wio-S3_Wireless_Module` | **Wio-S3 (IPEX)** — Seeed SKU 100020327, with Wi-Fi/BT and LoRa IPEX connectors |

## Notes

- **The level shifters are gone.** U3 and U4 were 74AHCT1G125 buffers, which need
  **4.5–5.5 V**; this board only has 3.3 V, so they could never have worked, and
  they were not needed either — MAX-M10S's VCC_IO is tied to +3V3_RAW, so the module's
  I/O is 3.3 V CMOS and the Wio-S3 (ESP32-S3) is 3.3 V tolerant.
- **R4 and R5 (4.7 kohm) are new** — the pull-ups on GNSS_SCL and GNSS_SDA. The
  receiver's own pull-ups are only 8–40 kohm (at VIO_SEL open), which is workable at
  100 kHz but is the weakest link on the bus.
- **U2 must be the IPEX variant, Seeed SKU 100020327.** It carries both Wi-Fi/BT
  and LoRa antenna connectors. The older note selected the -N variant by mistake:
  SKU 100079384 has no PCB antennas; it exposes bare RF pads on U2 pins 18 and 37,
  which are intentionally no-connected on this board. The -N variant therefore
  would leave both radios without antennas unless an external RF front end were added.
- **V_BCKP (C6) does not keep time across a power cycle.** The bridging time is
  `C·ΔV/I = 100 nF x 1.85 V / 3 uA ≈ 62 ms`; a supercap or a coin cell is needed for
  real backup. u-blox's own guidance is to leave the pin open if unused.
- The GNSS is a 3.3 V part and the board's only rail is +3V3_RAW from the ribbon.
- **J1's mounting pads:** the footprint has 50 contacts + 2 mounting pads; the schematic
  uses the generic 50-pin symbol, so the two mechanical pads are unconnected (a normal
  choice for an FFC receptacle).

