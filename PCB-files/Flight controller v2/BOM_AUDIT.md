# Flight controller v2 — BOM audit, 2026-11-11

Same method as the power board's `SOURCING_v4.md`. Two sweeps were run mechanically over the sheet:

1. **symbol pin count vs footprint pad count**, for all 94 references — a mismatch is the signature
   of a symbol and footprint for different packages.
2. **the footprint in the sheet vs the footprint KiCad's own library pairs that symbol with** —
   if they differ, someone chose another footprint and it has to be justified.

Both came back clean apart from the items below.

## 1. Findings

### 1.1 **D1 (WS2812B) is below its minimum supply**  (fixed twice: DNP, then replaced)

The WS2812B data sheet gives the supply as **3.5–5.3 V**. This board's only rail is 3.3 V and USB
VBUS is sense-only by design, so the part sits **0.2 V below its minimum** and cannot be relied on.
`PCB_4LAYER_DESIGN.md` §9 already flagged this ("It will be dim or unreliable") but the part was
left in the BOM.

The board carries three discrete status LEDs anyway — **D3 green (LED_PWR), D4 amber (LED_MCU),
D5 red (LED_ERR)** — so nothing functional is lost. **D1 was first marked DNP**, and on 2026-11-11 it
was **replaced outright by a low-Vf common-anode RGB LED** (`Device:LED_ARGB`,
`LED_SMD:LED_Cree-PLCC4_3.2x2.8mm_CCW`): every single-wire addressable RGB LED contains its own
regulator and needs 3.5 V or more, and the Cree CLV1A-FKB's 2.6 V worst-case Vf leaves ~0.1 V
across the resistor on a 3.3 V rail. The RGB LED is driven on **PD0/PD1/PD2 (U1 pins 104/105/106)**
through R29/R30/R31 (130/120/120 ohm).

### 1.2 **U9 (LPS22HH) — the hand-drawn footprint was not ST's land pattern**  (fixed)

ST's data sheet states the package plainly: **"HLGA-10L (2.0 × 2.0 × 0.73 mm)"**. KiCad's own
`Sensor_Pressure:LPS22HH` symbol pairs with `Package_LGA:ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y`,
and the board carried a hand-drawn copy under `FlightControllerV2:`.

Both were measured before deciding. Their **pad centres are identical** — ±0.7625, ±0.5000,
±0.2500 mm — so either accepts the part, but the lands differ:

| | custom `FlightControllerV2:ST_LGA-10_2x2mm_P0.5mm_LayoutBorder3x2y` | `Package_LGA:ST_HLGA-10_2x2mm_P0.5mm_LayoutBorder3x2y` |
|---|---|---|
| lands | 0.30 × 0.30 mm (described as "1:1 ratio with the package land", ST AN5886) | **0.35 / 0.425 mm** (ST's own land pattern, from the LS22HH data sheet p.55) |
| pad-to-pad gap at 0.5 mm pitch | 0.20 mm | 0.15 mm |

**ST's own land pattern wins** — it is the manufacturer's soldering recommendation and gives more
joint area, which matters more for a hand build than the extra 0.05 mm of clearance. **U9 now uses
the KiCad library footprint.**

**Consequence to handle at layout time:** the pad-to-pad gap drops to 0.15 mm, which *equals* the
project's netclass clearance. That is a pass, but with zero margin, so the DRC must be re-run after
the footprint is swapped on the PCB — and the swap must be done with `pcbnew` (load the library
footprint, copy position/rotation/value/pad nets, remove and add), **never by editing the footprint
header in the `.kicad_pcb` text**, which is a documented way to corrupt the file.

### 1.3 F1's part is now named

"Polyfuse 1.5A" is not orderable — it does not say which 0603 PTC. Eaton's **PTSLR0603** series goes
up to 3.0 A hold in the 0603 body, and **`PTSLR06036V150`** is the right point in it:

| | |
|---|---|
| hold current I_hold | **1.50 A** (against a 1093 mA stack maximum — 37 % margin) |
| trip current I_trip | 3.0 A |
| V_max / I_max | 6 V / 50 A |
| initial resistance | 0.020 Ω → 22 mV drop at 1.09 A |

The 6 V rating against a 3.3 V rail is 1.8×, which is fine. **F1's value now reads
"Polyfuse 1.5A PTSLR06036V150".** (The 8 V members of the same series stop at 1.0 A hold in 0603,
so the 6 V part is the one that reaches 1.5 A.)

### 1.4 **U5 (LIS3MDL) is obsolete — the replacement is the same package**  (BOM only, PCB unaffected)

ST's own product page for the LIS3MDL says: **"Obsolete. Out of Production."** The footprint is
right (DigiKey and SnapEDA both give **12-LGA (2x2) / VFLGA-12, 12 pins**, matching
`Package_LGA:LGA-12_2x2mm_P0.5mm`), so **the board does not change** — but the part cannot be
ordered new.

ST's active replacement is the **LIS2MDLTR**, and its package is **`LGA2X2X0.7 12 LEADS`** — a
**LGA-12 2 × 2 mm**, the same land pattern. So it is a **drop-in on the existing footprint**;
firmware needs updating (different WHO_AM_I and register set). Stock: 20,000 at Future Electronics
($1.41 at 10k), $2.53 1-off at Newark, 32-week lead.

### 1.5 **U7 (LSM6DS3TR) is obsolete too — same story**  (BOM only, PCB unaffected)

ST has moved the LSM6DS3TR to obsolete and no authorised distributor has orderable stock. The
footprint is confirmed right by DigiKey's own field: **`Supplier Device Package 14-LGA (2.5x3)`**,
matching `Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y`.

Two same-package options, and **both fit the existing footprint**:

| part | status | package | DigiKey | stock / price |
|---|---|---|---|---|
| LSM6DS3TR-C | Active, same die family as the -TR | 14-VFLGA, `14-LGA (2.5x3)` | `/18085098` | **0 — backorder** |
| **LSM6DSOTR** | **Active**, ST's recommended replacement | **`LGA 14L 2.5x3x0.86 mm`** | `/9586579` | 0 at Mouser, **$6.92 1-off**, 4,931 on order |

**Neither is comfortably available** — there is a general MEMS shortage and both ST IMUs are
affected. This is a purchasing risk, not a design fault: the board accepts either, and DigiKey's own
substitute list for the LSM6DS3TR-C names the LSM6DSOTR ("MFR Recommended", 64 in stock).

## 2. Checked and correct — the noteworthy ones

| ref | part | checked |
|---|---|---|
| U1 | STM32H7R3Z8T6 | 144 pins / 144 pads, `LQFP-144_20x20mm_P0.5mm`. TI's page confirms the Z8T6 is the 144-pin part (the LQFP-100 part is the V8T) |
| U2, U3 | W25Q128JVS | 8/8, `SOIC-8_5.3x5.3mm` — the "SIQ" suffix is the 208 mil body, so 5.3 mm is right |
| U5 | LIS3MDL | 12/12, `LGA-12_2x2mm_P0.5mm` |
| U7 | LSM6DS3 | 14/14, `LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y` |
| U8 | BMP581 | 10/10, custom `Bosch_LGA-10_2x2mm_P0.5mm_LayoutBorder3x2y` — Bosch's own Fig. 32 land pattern, and KiCad has no BMP581 footprint, so a custom one is legitimate here (unlike the LPS22HH) |
| U6 | APS6404L | 8/8, custom `APMemory_USON-8L_3x2mm_P0.5mm`. KiCad has a `Winbond_USON-8-1EP_3x2mm_P0.5mm` but with a different exposed pad, so the custom one stands |
| U9 | LPS22HH | see §1.2 |
| U10 | USBLC6-2SC6 | 6/6, `SOT-23-6`. **The board is right and KiCad's library is wrong:** ST's own partitioning table reads "**SC6 = SOT23-6L**, P6 = SOT-666", and DigiKey's Supplier Device Package is "SOT-23-6" — but KiCad's `Power_Protection:USBLC6-2SC6` symbol points at `Package_TO_SOT_SMD:SOT-666`. **Do not "fix" the board to match the library.** Orderable as ST USBLC6-2SC6 (DigiKey `/1040559`; LCSC/JLCPCB C7519) or UMW's equivalent (DigiKey `4518-USBLC6-2SC6CT-ND`) |
| J1, J2 | FH12-50S-0.5SH | 50 + 2 mounting pads each = 52 ✓, and both are electrically identical |
| J3 | USB-C GCT USB4105 | 17 pins vs 22 pads — the extras are the shield, the two locating pegs and the A/B pad pairs, all inherent to that footprint |
| J11 | microSD Hirose DM3D-SF | 11 pins vs 14 pads — shell/shield pads |
| SW1, SW2 | TL3342 | 4 pads for 2 nodes, as the part has |
| Q1 | DMP2035U | 3/3, SOT-23 ✓ |
| D3–D5 | LEDs, 0603 | ✓ |
| R11, R12 | 5.1 kΩ | USB-C CC pulldowns for a device port — **5.1 k is the correct value** ✓ |
| C13–C15 | 2.2 µF, 0603 | the STM32H7's VCAP1–3 — 2.2 µF is what the part requires ✓ |
| C39–C41 | 10 µF, **0603** | exists at 10 V+; the rail is 3.3 V so 10 V X5R is ample ✓ |

## 3. Sourcing — DigiKey data gathered so far (2026-11-11)

**Verified on DigiKey** — the DigiKey part number, the package DigiKey itself states, and the price:

| ref | part | DigiKey PN | DigiKey package field | price (1-off) | note |
|---|---|---|---|---|---|
| U1 | STM32H7R3Z8T6 | **497-STM32H7R3Z8T6-ND** | `144-LQFP (20x20)` ✓ | — | DigiKey lead 52 wk; **ST's own eStore has it in stock, $8.61 (1-9), $6.90 (10-24)** |
| U2, U3 | W25Q128JVSIQ | — | `8SOIC` ✓ | **$4.21** | |
| U9 | LPS22HH | — | — | — | ST datasheet: HLGA-10L 2.0 × 2.0 × 0.73 mm ✓ |
| U10 | USBLC6-2SC6 | `/1040559` (ST), `4518-USBLC6-2SC6CT-ND` (UMW) | `SOT-23-6` ✓ | ~$0.81 (UMW) | LCSC/JLCPCB **C7519** |
| J1, J2 | FH12-50S-0.5SH | `/273536` (and `(55)` = `/1110330`) | — | — | Hirose; the series datasheet lists 30/40/45/50/53 contacts |
| SW1, SW2 | TL3342 | base product `/472571` | — | — | E-Switch |
| U5 | LIS3MDLTR | `/4309733` | `12-LGA (2x2)` ✓ | — | **obsolete — use LIS2MDLTR** |
| U7 | LSM6DS3TR | — | — | — | **obsolete — use LSM6DSOTR** (`/9586579`) |
| D1 | RGB LED, common anode | `LED_SMD:LED_Cree-PLCC4_3.2x2.8mm_CCW` | 130/120/120 ohm | — | fitted, 3.3 V |
| U1… | STM32H7S3Z8T6 | `/22485821` | 144-LQFP | $11.10 | the -S3 variant, same package, if the -R3 is unobtainable |

**Method note that makes this affordable:** DigiKey's *search* pages
(`/en/products/result?keywords=…`) are **readable with `web_extract`**, not just product-detail
URLs — so five parts can be resolved per call. Its *filter* pages are the ones that come back as
100 KB of navigation.

**Still to source:** U6 APS6404L-3SQN-ZR, U8 BMP581, J3 GCT USB4105, J11 Hirose DM3D-SF,
D2 PESD5V0S2BA, Q1 DMP2035U, F1 PTSLR06036V150, and the passives (the 0603s are best ordered as one
series, e.g. Yageo RC0603FR-07). **M2.5 standoffs** are still needed and their length is set by the
stack.

## 4. Unchanged open items

The one ERC warning (benign — `AUDIT_2026-11-11.md` §3.1); F1's polyfuse being a real part now but
not yet on an order; no HSE crystal (`PCB_4LAYER_DESIGN.md` §9.3); CAN still single-ended logic on
the ribbon; and the **BUZZ_PWM pin decision** (§3.5 there — ribbon pin 46 is PD9, which has no timer
output; `GPIO_E`/PD12/`TIM4_CH1` does).
