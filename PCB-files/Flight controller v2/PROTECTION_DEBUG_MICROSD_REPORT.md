# Power protection, debug access, spare pins and microSD — findings

All numbers below come from the exported netlist, U1's symbol pin table, and the STM32H7R3V8
datasheet (DS14360 Rev 6) — not from memory.

---

## 1. Power protection — there is none

The board's **only** non-resistor/capacitor part is **D1, the WS2812B LED**. There is no TVS, no
fuse, no PTC, no ferrite, no Schottky, no MOSFET, no reverse-polarity device. Nothing.

That matters more than usual here, because **the ribbon connectors are the power input**. +3V3
enters on J1 pins 2, 4, 6, 8 and J2 pins 2, 4, 6, 8, and the GND pins are interleaved between them
(1, 3, 5, 7, 9, 12, 18, 21, 24, 27, 30, 33, 36). Consequences:

- **Reversed ribbon** (a 40-pin FFC can be inserted the wrong way on a non-keyed socket) maps
  +3V3 onto GND and GND onto +3V3 on every one of those 8 conductors, and swaps every signal.
  With no protection this is a dead short across the rail through both boards. Instant damage.
- **Overvoltage on the rail** — nothing clamps it. Everything on +3V3 (MCU, two flashes, PSRAM,
  both sensors, the Wio module) is rated 3.6 V absolute max. A mis-set supply kills the lot.
- **USB VBUS** — J3's VBUS pins (A4, A9, B4, B9) tie to R15/R16 sense divider only. No ESD array,
  no VBUS isolation.
- **No inrush limiting** on a rail feeding a Wi-Fi module.

Recommended fix (about 5 parts, ~25 mm², and the board has 43% free area so they fit):

| Part | Purpose |
|---|---|
| P-channel MOSFET in series with the +3V3 feed (SOT-23, e.g. DMP2035U) + gate resistor | reverse-polarity / wrong-way-ribbon block, ~20 mV drop vs ~300 mV for a Schottky |
| TVS diode on the +3V3 input (SOD-323, e.g. SMF5.0A) | clamp overvoltage transients |
| Polyfuse / PTC (0805) or an e-fuse (TPS2595) in the feed | overcurrent + inrush |
| USBLC6-2SC6 at J3 | USB D+/D− ESD (already flagged as missing) |
| 10 µF + 100 nF at the point of entry | input bulk/damping |

This is the one gap I'd call **urgent**: it is the difference between "plugged in wrong" costing a
re-seat and costing the whole board.

---

## 2. Debug access

Current debug provision is **J4, a 4-pin 2.54 mm header** on the right of the board:

| J4 pin | net | U1 pin |
|---|---|---|
| 1 | SWDIO | 64 (right side) |
| 2 | SWCLK | 65 (right side) |
| 3 | SWO | 91 (top side) |
| 4 | GND | — |

Plus **SW1** (NRST, U1 pin 7) and **SW2** (BOOT0, U1 pin 90) as buttons, and R8 as the BOOT0 pull.

Assessment:
- SWD is **not** brought out on the ribbons (J1/J2 carry SPI2, CAN, UART, PWM, I2C, GPIO_ID — no
  SWDIO/SWCLK), so J4 is the **only** debug path. If J4 is unpopulated on a flight unit there is no
  way in except the bootloader over USB.
- A 2.54 mm header is bulky for a Ø66 tube board. For a flying board, **1.27 mm SWD pads are the
  usual choice** — a footprint of ~5 × 2 mm using soldering-castellated or simple 5-pad patterns,
  saves ~35 mm² and never snags.
- **No SWD pads, only the header.** Worth adding a bare pad pattern (SWDIO/SWCLK/GND/3V3/NRST) on
  the back side, which is completely empty.
- SWO is on U1's *top* edge (pin 91) while SWDIO/SWCLK are on the *right* (64/65), so J4 sits at
  the corner between them — placement is correct.
- **PA13/PA14 are PA13(JTMS)/PA14(JTCK)** — JTAG is available if needed, and PB3/PB4 are JTDO/NJTRST.

---

## 3. Unused STM32 pins — 14 flagged, only 4 usable

The schematic marks 14 U1 pins as no-connect. The datasheet reclassifies most of them, and this is
the important part:

| Pad | Name | What it really is | Usable as I/O? |
|---|---|---|---|
| 11 | PC1 | real GPIO — AFs include **SDMMC2_CK**, **SPI2_MOSI/I2S2_SDO**, FMC_A0/A16 | **yes** |
| 74 | PM1 | GPIO on the VDD33USB domain | yes (no useful AF) |
| 75 | PM2 | GPIO on VDD33USB | yes (no useful AF) |
| 76 | PM3 | GPIO on VDD33USB | yes (no useful AF) |
| 81 | PM6 | GPIO on VDD33USB | yes (no useful AF) |
| 5 | PH0 | **HSE OSC_IN** — crystal pin | no |
| 6 | PH1 | **HSE OSC_OUT** — crystal pin | no |
| 4 | PC15 | **OSC32_OUT** (32 kHz LSE), 3 mA drive, not 5 V tolerant | no |
| 32 | PP4 | **XSPIM_P1_IO4** — 2nd OctoSPI/Hyperbus data line | no (memory-only) |
| 39 | PP5 | **XSPIM_P1_IO5** | no |
| 43 | PP6 | **XSPIM_P1_IO6** | no |
| 45 | PP7 | **XSPIM_P1_IO7** | no |
| 44 | PO2 | **XSPIM_P1_DQS0** | no |
| 37 | PO5 | **XSPIM_P1_NCLK** | no |

So: **6 pins are a complete second XSPI memory port** (XSPIM_P1 — data IO4–IO7, DQS0, NCLK) that
the schematic has left unconnected. That is a genuine capability sitting idle: it would take a
second HyperRAM/OctoFlash at up to 200 MHz. Note the pin *names* PP4/PO5 look like GPIO in the
symbol but they are not.

**The spare I/O is really: PC1 + PM1 + PM2 + PM3 + PM6.** Five pins, of which PC1 is the valuable one.

---

## 4. microSD card holder — research report (not implemented)

### 4.1 Can the MCU do it? Yes — but not with the pins you have free

The STM32H7R3V8 datasheet lists **"2x SD/SDIO/MMC interfaces"**, plus SDMMC1 and SDMMC2 as full
peripherals with their own DMA and a delay block (DLYB) for tuning. So the silicon is ideal for a
microSD — 4-bit SDMMC at up to 200 MHz kernel clock.

**But**: the datasheet's alternate-function table puts SDMMC1/SDMMC2 on **PB and PG pins**
(e.g. PB9 = SDMMC1_CDIR, PG12 = SDMMC2_D3) — and PB/PG are already consumed by the ribbons, the
Wio link and USB on this board. A 4-bit SDMMC interface needs **6 pins** (CK, CMD, D0–D3), and you
have one suitable pin (PC1 = SDMMC2_CK).

To get true 4-bit SDMMC you would have to **give up ribbon pins** — the ribbon currently carries
SPI2 (5 signals), CAN1 (2), UART4/UART7 (4), I2C1 (2), PWM1–8 (8), GPIO_ID (2). That's a real
trade, not a free addition.

### 4.2 The realistic route: SPI mode

A microSD works fine in SPI mode (SCK/MOSI/MISO/CS), typically 20–25 Mbit/s — enough for logging
IMU/baro telemetry at hundreds of Hz, **not** enough for video or high-rate raw logging.

There is a neat option here: the board already has **SPI2 running to both ribbons**
(SPI2_SCK/MOSI/MISO + CS1/CS2). A microSD can **share SPI2 as a third slave**:
- SCK/MOSI/MISO — shared with the existing SPI2 nets
- CS — **PC1** (the one free GPIO)
- Card detect — PM1/PM2/PM3/PM6
- Power — 3V3 + decoupling

That costs **no ribbon pins at all**, just the one spare GPIO for chip select. This is the
attractive option. Caveat: sharing a bus off-board on the ribbon means the far board's SPI2 devices
and the microSD share SCK/MOSI/MISO — fine electrically, but the ribbon stub adds capacitance and
you must guarantee only one CS asserts at a time (two drivers on MISO is the classic way to kill a
bus, though all these are slaves so MISO is only driven by the selected one).

The alternative — give up ribbon pins for 4-bit SDMMC — buys maybe 2–4× the throughput if the
software and the card both sustain it.

### 4.3 Physical fit — this is the blocker

Measured on the actual placed board (0.5 mm grid, 0.9 mm edge clearance, 0.4 mm part clearance):

    largest free rectangle on F.Cu :  34.5 x 7.5 mm   (x 20.5..55.0, y 24.0..31.5)
    free area overall              :  1476 mm^2 of 3421 mm^2  =  43%, but fragmented
    B.Cu                           :  100% free — all 64 parts are on F.Cu

Socket candidates available in the local KiCad library, with real courtyard sizes:

| Footprint | Courtyard | Fits the 34.5×7.5 free rect? |
|---|---|---|
| Hirose DM3D-SF (push-pull, top mount) | 13.8 × 13.0 | no — short by ~5.5 mm |
| Molex 104031-0811 | 13.7 × 13.1 | no — short by ~5.6 mm |
| Molex 47219-2001 | 15.7 × 15.0 | no |
| Wuerth 693072010801 | 16.2 × 14.7 | no |
| Hirose DM3AT-SF-PEJM5 | 15.7 × 17.7 | no |
| Hirose DM3BT-DSF-PEJS (reverse mount) | 15.7 × 17.7 | no |

**No microSD socket fits on the front of the board as it stands.** The smallest is 13.7 × 13.1 and
the biggest hole in the layout is a 7.5 mm-tall strip. Also, the card itself must slide in and out,
so the socket needs a clear runway of ~10–12 mm to a board edge — worse than just the footprint.

Three ways to make it fit:

1. **Mount it on the back.** B.Cu is completely empty. Use a top-mount socket on B.Cu (card enters
   from underneath) or a reverse-mount part like the Hirose DM3BT-DSF-PEJS. Costs nothing in board
   area. Downside: inside a body tube you now need a slot in the airframe to reach the card, and
   the card hangs below the board.
2. **Grow the disc.** The free rectangle is 7.5 mm tall against 13 mm needed. Going Ø66 → Ø76 gains
   roughly 1200 mm² and would comfortably take a socket plus its insertion runway. But the tube
   bore is the constraint — this only works if the bore allows it.
3. **Rearrange to consolidate.** The current free space is spread over four fragments; merging them
   means moving the memory row or the sensor column. Doable but it will cost some of the adjacency
   just established.

### 4.4 Pros and cons

**Pros**
- MCU has real SDMMC hardware — full 4-bit at up to 200 MHz kernel clock if you re-cut pins.
- SPI-mode option shares the existing SPI2 with the ribbons, needing only PC1 as CS — zero ribbon
  pins given up, and the spare pin already exists.
- The Wio-S3 daughterboard is a separate board, so logging can be handed to it and streamed over
  USART3 — no socket, no mechanical problem at all. **Worth pricing against the socket before
  committing.**
- B.Cu is empty, so a back-side socket is physically possible today.

**Cons**
- **Nothing fits on the front.** You must either use the back, grow the board, or re-place parts.
- Card insertion needs an opening in the body tube — a mechanical problem the board can't solve,
  and a hole in an airframe is a structural/drag decision.
- 4-bit SDMMC would cost actual ribbon signals (CAN/UART/PWM), not spare pins.
- SPI mode is ~4× slower than SDMMC and shared with the ribbon devices.
- Adds card-detect wiring, pull-ups on CMD/DAT, and a 3V3 bulk cap; the SD spec wants specific
  series/termination values.
- Vibration in a flight airframe works microSD sockets loose; they need retention, and a lost card
  in flight is common.
- New DRC/ERC work, new BOM line, and the board is currently DRC-clean — a socket adds a
  fine-pitch part alongside the already-marginal J3.

### 4.5 Recommendation

If the goal is *logging*: extend the Wio-S3 daughterboard with the socket (or log to its flash) —
it solves the fit problem entirely and keeps this board clean.

If the socket must be on this board: put it on **B.Cu** and accept a tube slot. That is the only
option that works at Ø66 without disturbing the placement.

Do not re-cut ribbon pins for 4-bit SDMMC unless you have measured that SPI mode is too slow.

---

## 5. Freerouting

The jar is downloaded and ready at `~/.kicad-mcp/freerouting.jar` (v2.5.0, 64.6 MB, valid zip).

**Caveat worth knowing**: the release publishes a checksum file, but it only covers the CLI
tarballs — there is **no published hash for the jar itself**, so I could not verify that artifact
against an official digest. If that matters, the verifiable route is the `freerouting-cli` tarball
(`freerouting-cli-2.5.0-macos-arm64.tar.gz`, sha256 `515eded3c615c13eaa336d5044f5df042bdb8d67181aac30fd0f7a457f1f93a7`).

Not run yet — placement was the priority, and routing this board properly is a signal-integrity
exercise that deserves to happen against a frozen placement. Say the word and I'll run
`export_dsn` → Freerouting → `import_ses`, then DRC and re-render.
