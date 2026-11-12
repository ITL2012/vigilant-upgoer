# Power board v4 — BOM audit and DigiKey sourcing

**Status: audit done on every line, sourcing started, NOT finished.** Read §4 for exactly what is
still unsourced. Prices and stock are what DigiKey showed on **2026-11-11** and they move; re-check
before ordering.

Method: every part's pinout and package was checked against its own manufacturer data sheet or the
DigiKey product page, not against the previous notes. DigiKey's search pages sit behind a Cloudflare
challenge in a browser, but **`web_extract` reads DigiKey product-detail URLs fine**, and their
full text lands in `~/.hermes/cache/web/*.md` where the price/stock fields can be grepped.

---

## 1. What the audit found — five real faults, all fixed

These were not cosmetic. Three of them would have produced a board that could not be built or would
not work.

### 1.1 The 2 A connector on the 6 A pack input  (fixed)

`J1` was `JST_PH_S2B-PH-SM4-TB`. The **JST PH series is rated 2 A per contact**. This connector feeds
the servo rail, which runs 5.12 A cruising and ~20 A with eight servos stalled, from a 2S pack.

**Now: `JST_VH_B2PS-VH`** — JST's VH series, **10 A** at 3.96 mm pitch, same manufacturer, same style
of side-entry board mount, and KiCad-native.

### 1.2 A three-pin symbol on an eight-pad SO-8  (fixed)

`Q1` and `Q2` are AO4407A P-channel MOSFETs in SO-8 and used `Transistor_FET:Q_PMOS_GDS`, whose pins
are **1 = G, 2 = D, 3 = S**. The AO4407A's real SO-8 pinout is **1, 2, 3 = S; 4 = G; 5, 6, 7, 8 = D**.
So the schematic put the **gate on pad 1, which is a source pad**, and left pads 4–8 unconnected.

**Now: `Transistor_FET:IRF7404`** — the only KiCad SO-8 P-channel symbol with a single-FET map, which
is the AO4407A's map too. (`FDS9435A` is the same base symbol; `DMP6050SSD` is NOT usable — KiCad
aliases it to `IRF7324`, a *dual* P-channel, so its pins are S1/G1/S2/G2/D2/D2/D1/D1.)

The **AO4407A stays the part**: 11.5–14 mΩ Rds(on), so 0.35 W at 5 A. IRF7404's own 50 mΩ would be
1.25 W in an SO-8.

### 1.3 The MMBT3904's base and collector were swapped  (fixed)

`Q4` used `Transistor_BJT:Q_NPN_CBE`, which is **1 = C, 2 = B, 3 = E**. The MMBT3904's real SOT-23
pinout is **1 = B, 2 = E, 3 = C**, so the collector would have landed on the base pad.

**Now: `Transistor_BJT:Q_NPN_BEC`** (1 = B, 2 = E, 3 = C), with the Value carrying "MMBT3904".
KiCad's own `MMBT3904` symbol has the right map but only `extends Q_NPN_BEC`, so it carries no pins
of its own and cannot be cached in a sheet without a `lib_symbol_mismatch`; the builder now flattens
such symbols, but using the generic base symbol directly is cleaner.

### 1.4 **The TPS63060's land pattern was 2 x 2 mm for a 3 x 3 mm part**  (fixed — this one was fatal)

The board had `Package_DFN_QFN:Texas_DSQ0010A_WSON-10-1EP_2x2mm_P0.4mm_EP0.9x1.5mm`. The
TPS63060DSCR is not that package:

| source | says |
|---|---|
| TI product page | "3 mm × 3 mm, 10-pin, WSON (DSC) package" |
| TI SLVSA92C §6 | "DSC Package 10 Pins" |
| **DigiKey, Supplier Device Package** | **`10-WSON (3x3)`** |
| DigiKey, Package / Case | `10-WFDFN Exposed Pad` |

and the geometry is fatal, not marginal: in `Texas_DSQ0010A` the pad centres are at **±1.012 mm**,
where a 3 × 3 mm WSON-10's leads sit at about **±1.475 mm**. **They miss by roughly 0.46 mm per
side** — the part cannot be soldered to that footprint.

**Now: `Package_SON:Texas_DSC0010J`** — KiCad's DSC footprint, described in its own metadata as
"3x3mm Body, 0.5mm Pitch, DSC0010J, WSON". The `Package_SON` library also had to be added to this
project's `fp-lib-table`, which is why nothing caught it earlier.

**Check before fabrication:** `Texas_DSC0010J` is the *J* variant of the DSC 10-pin drawing and the
TPS63060 is the *A*. They are the same 3 × 3 mm, 0.5 mm pitch family, but if TI's DSC0010A drawing
gives a different thermal-pad size, the exposed pad needs checking against it. The alternative in
KiCad is the generic `Package_SON:VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm`.

The previous session's note — "TPS63060DSCR - The board uses the 2x2 mm WSON-10 with the exposed pad
- the Digi-Key part" — asserted the opposite. **It was wrong**, and it went unchallenged because the
footprint resolved and ERC does not check whether a part fits its own land pattern.

### 1.5 The catch diode was rated below the current it carries  (fixed)

TI SLVSF00 §8.2.2.5, verbatim: *"The peak current rating of the diode must be greater than the
maximum inductor current"* and *"A diode with a minimum of 60-V reverse voltage is preferred"*.

Our maximum inductor current is **5.37 A** (5 A out, 4.7 µH, 500 kHz, 8.4 V in). The board had an
**SS310** (3 A) in a **D_SMA** — and SMA packages top out near 3 A regardless of the part number.

**Now: `B560C-13-F`** (Diodes Inc., **60 V, 5 A, DO-214AB/SMC**) in `Diode_SMD:D_SMC` — **TI's own
example part for this exact 5 A design case**. Verified on DigiKey: **$0.91**, `Supplier Device
Package: SMC`. An SS10P6 (10 A, 60 V, SMC) is the higher-margin alternative.

---

## 2. What was checked and found correct

| ref | part | checked |
|---|---|---|
| U1 | TPS54560BDDA | TI SLVSF00 §5 pinout 1 BOOT / 2 VIN / 3 EN / 4 RT/CLK / 5 FB / 6 COMP / 7 GND / 8 SW; **no** power-good pin; DigiKey "8-PowerSOIC (0.154\", 3.90 mm)" matches `Texas_R-PDSO-G8_EP2.95x4.9mm` |
| U2 | TPS63060DSCR | TI SLVSA92C pin table AND the already-verified v2 symbol agree: 1 L1 / 2 VIN / 3 EN / 4 PS-SYNC / 5 PG / 6 VAUX / 7 GND / 8 FB / 9 VOUT / 10 L2 / 11 PGND. VFB = 0.5 V, so R13/R14 = 56.2k/10k gives **3.31 V** |
| U4 | MCP4725A0T-E/CH | SOT-23-6, pins 1 VOUT / 2 VSS / 3 VDD / 4 SDA / 5 SCL / 6 VSS |
| Q3 | 2N7002 | real SOT-23 pinout is 1 = G / 2 = S / 3 = D, which is `Q_NMOS_GSD` exactly — correct as-is |
| D1 | SMBJ15A | 15 V standoff **bidirectional** TVS in SMB; correct for a 2S pack (8.4 V max) and a *bidirectional* part cannot be fitted backwards |
| L1 | Bourns SRP1050WA-4R7M | the 4R7M row's smallest current figure is **9 A**, above the 6.3 A requirement; the Murata LQH55DN named in `DESIGN.md` is a ~2 A part |
| C1/C2 | 22 µF 25 V 1210 | on the raw input, 8.4 V max — 25 V ✓ |
| C6/C7 | 22 µF 16 V 1210 | on the 6 V servo rail — 16 V ✓ |
| C10/C11 | 22 µF 10 V 1210 | on the 3.3 V rail — 10 V ✓ |
| C15/C16 | 470 µF 10 V `CP_Elec_8x10` | on the 6 V rail — 10 V ✓, and this is why v2's "100 µF in an 0603" (which does not exist) is gone |
| R15/C5/C17 | 15.0k / 3.0 nF / 47 pF | TI SLVSF00 §8.2.2.11 Type 2A, gmps = 17 A/V, gmea = 350 µA/V, fco = fSW/10. **C5 = 3.0 nF is invariant to the C_OUT derating** because Rcomp ∝ C_OUT and fp(mod) ∝ 1/C_OUT |
| R16/R17 | 118k / 31.6k | TI §7.3.7 UVLO: R_UVLO1 = (V_start−V_stop)/IHYS, R_UVLO2 = VEN/((V_start−VEN)/R_UVLO1 + I1), VEN = 1.2 V, I1 = 1.2 µA, IHYS = 3.4 µA → starts ~5.5 V |
| U1 EN | — | **EN's absolute maximum is 8.4 V and a 2S pack reaches 8.4 V**, so EN is on the UVLO divider, never tied to VIN |

## 3. Flagged, not changed (your call)

1. **`J13`–`J20`, the eight servo headers, are 2.54 mm pin headers.** A header pin is rated about
   **3 A** and a servo stalls at 2.5 A, so the rail pin is inside its rating but with little margin,
   and that current goes through a *single* pin per servo. Using two pins for the rail on each
   header, or a higher-current connector, is the fix if you want headroom.
2. **F1, the 6 A polyfuse, in an 1812 body.** 1812 PTCs do reach 6 A hold, but the part still has to
   be picked with a hold current ≥ 6 A and a trip point that does not nuisance-trip at the 5.12 A
   cruise. Not yet chosen.
3. **`LS1`, the buzzer, must be an ACTIVE (self-oscillating) type.** `GPIO_B` is PD9, which has **no
   timer output** (see the main board's `AUDIT_2026-11-11.md` §3.5), so a passive piezo would need
   bit-banged tones. An active 3 V magnetic buzzer only needs on/off. The BOM value should say so.
4. **`H1`–`H4` are not orderable parts.** `MountingHole_2.7mm_M2.5_Pad` is a PCB feature. What has to
   be bought is **four M2.5 standoffs**, and their length is set by the stack — not yet chosen.

## 4. DigiKey sourcing — what is done and what is not

**Verified on DigiKey, 2026-11-11:**

| ref | part | DigiKey PN | package | price (1-off) | stock |
|---|---|---|---|---|---|
| D2 | B560C-13-F | Diodes Inc. B560C-13-F | DO-214AB (SMC) | **$0.91** | listed |
| U1 | TPS54560BDDA | **296-TPS54560BDDA-ND** | 8-PowerSOIC | ~$5.80 (the page showed the `BDDAR` reel variant at that price) | 20-week std lead |
| U2 | TPS63060DSCR | **296-30204-2-ND** (TR) / **-1-ND** (CT) / **-6-ND** (Digi-Reel) | 10-WSON (3x3) | **$3.88** | **0 — OUT OF STOCK, backorder** |
| — | TPS63060DSCT | 296-30178-2-ND | 10-WSON (3x3) | $3.88 | **0 — also out** |
| — | TPS63060MDSCTEP (enhanced product) | — | 10-WSON (3x3) | $17.02 | not read |
| — | TPS63061DSCR | — | 10-WSON (3x3) | $3.30 | fixed **5 V** output — not usable |
| — | TPS63070RNMR | — | 15-VQFN | $3.37 | related listing |

**BLOCKER: the 3.3 V regulator is out of stock.** The TPS63060DSCR and its tape variant are both at
zero stock with a **20-week** standard lead time, and this is the part that powers the whole stack's
logic rail. Options, none yet chosen:

1. **TPS63060MDSCTEP** — the enhanced-product version of the same die, $17.02, same 10-WSON (3×3)
   footprint, so it is a **drop-in with no board change**. Verify its stock first.
2. **Move to a plain buck.** On a 2S pack (6.0–8.4 V) a 3.3 V rail does not need buck-boost — that
   was only for a 1S pack. `Regulator_Switching:TPS54302` (3 A, 4.5–28 V in) is in KiCad with a
   resolving footprint and is cheap. **The cost is that the 1S option disappears**, which is
   consistent with the rest of the design (2S TVS, 2S servos) but is a real architecture change.
3. Accept the backorder and build later.

**Still to source (about 30 lines):** every passive and connector on the board — U4, Q1–Q4, F1, J1,
J7, J13–J20, LS1, L1, L2, C1–C17, R1–R17 (0603s are best ordered as one series, e.g. Yageo
RC0603FR-07), D1, plus the M2.5 standoffs. **The main board's and daughterboard's BOMs have not been
audited yet either** — only the power board v4 has.

---

## 5. The 3.3 V rail is now the **TPS63070RNMR** — the blocker is resolved

Instruction was to use the TPS63070 rather than the TPS63060. That turns out to be the better call
on availability alone, by a wide margin:

| | TPS63060DSCR | **TPS63070RNMR** |
|---|---|---|
| DigiKey PN | 296-30204-2-ND | **296-44874-1-ND** (CT) / -2-ND (TR) / -6-ND (Digi-Reel) |
| price, 1-off | $3.88 | **$3.37** (10: $2.526, 100: $2.0855) |
| stock | **0 — out, 20-week lead** | **30,218** |
| package | 10-WSON (3x3) | 15-PowerVFQFN (VQFN-HR, RNM) |
| feedback ref | 0.5 V | **0.8 V** |
| switch current | 2.25 A typ | 3.6 A |

Alternates, also read off DigiKey: `TPS630702RNMR` 6,441 in stock $3.37; `TPS63070RNMT` 2,831 in
stock $4.20; `TPS630702RNMT` 0.

### 5.1 **The catch: VFB is 0.8 V, not 0.5 V** — the divider had to change

TI SLVSC58B, Electrical Characteristics, verbatim: *"VFB TPS63070/TPS630702 feedback voltage
PS/SYNC = VIN **800 mV**"* — against the TPS63060's *"495 / 500 / 505 mV"*.

The divider carried over from the TPS63060 design was **R13 = 56.2k, R14 = 10k**, i.e.
`0.5 x (1 + 5.62) = 3.31 V` on the TPS63060. On the TPS63070 the same divider gives
**`0.8 x (1 + 5.62) = 5.30 V`** — **5.3 V onto the logic rail of all three boards**, which destroys
the STM32H7, both W25Q128s, the APS6404L, all four sensors and the Wio-S3.

**Now R13 = 31.6 kΩ, R14 = 10 kΩ: `0.8 x (1 + 3.16) = 3.328 V`** (+0.85 %, comfortably inside a
3.3 V ±5 % part).

Two more values changed with the die:

| ref | was | now | why |
|---|---|---|---|
| **L2** | 2.2 µH, Sunlord MWSA1206S — **13.45 x 12.6 mm** | **1.5 µH, Coilcraft XFL4020-152ME**, `Inductor_SMD:L_Coilcraft_XxL4020` | TI's own reference part (SLVSC58B Table 2). The Sunlord was ~170 mm² for a 1.1 A rail; the XFL4020 is 4 x 4 mm |
| **C13** (CVAUX) | 1 µF | **100 nF** | TI SLVSC58B Table 2: `CVAUX ... 100 nF / 25 V / X7R`. VAUX "must not be loaded externally" |

`FB2` (pin 6) is left open, as TI directs when VSEL scaling is not used, and `VSEL` (pin 15) and
`PS/SYNC` (pin 1) are strapped to GND (no scaling; forced PWM). All three are explicit no-connects or
GND connections in the schematic.

### 5.2 The symbol and footprint had to be authored — and where they came from

KiCad has **no TPS63070 symbol and no VQFN-HR-15 footprint**. TI offers CAD only through Ultra
Librarian, and **UL now gates exports behind a login** (a POST to `/Export/QueueExport` redirects to
`sso.ultralibrarian.com/Account/Login`) — so that route is closed without an account, and no account
was created. SnapEDA and Component Search Engine both return **403** to a plain fetch.

So both files are in this project's own library, `PowerBoard.kicad_sym` + `PowerBoard.pretty/`,
registered in the project's `sym-lib-table` and `fp-lib-table`:

- **Symbol** — authored from TI's pin table, 15 pins.
- **Footprint** — TI's RNM0015A land pattern, taken from the community library
  `github.com/TobleMiner/tps63070-module` and **cross-checked against the drawing's own stated
  dimensions**, which it matches exactly: `2X 0.775` (pads 9, 11), `2X 0.525` (the VOUT and VIN pad
  centres), `2X 0.725` (pads 5, 15), `1.15` (pads 1–4), eight 0.6 mm-long pads, and a **2.8 mm**
  overall span — the drawing states `(2.8)`.

**One deliberate deviation, and it needs your eye before ordering.** TI's drawing has **one** wide
0.85 mm pad for the VOUT pair and one for the VIN pair, because TI writes them as single rows —
*"VIN 12, 13"* and *"VOUT 7,8"*. The package has 15 terminals and the symbol must have 15 pins, so
each wide pad is **split into two 0.4 mm pads with a 0.05 mm gap**; the union spans 0.10–0.95 mm,
exactly the original copper, so nothing is added or lost and pins 8 and 13 get pads of their own.
The alternative (a 13-pin symbol on 13 pads, which is what the community library does) is closer to
TI's drawing but hides two pins from the schematic.

**Also needed:** Ti's reference design has CIN = 2 x 10 µF and COUT = 3 x 22 µF for a 5 V / 2 A
design. Ours keeps **2 x 22 µF on the output** (C10, C11) for a 3.3 V / 1.1 A rail — 40 µF/A against
TI's 33 µF/A, so it is the more generous of the two, and the reasoning is recorded here rather than
copied blindly.

**Result:** `kicad-cli sch erc --severity-all` = **0 errors, 0 warnings**; **37/37 nets verified
node-by-node**, J7 **50/50**, and U2 resolves with all 15 pins named exactly as TI's table. A
`Power board v4.kicad_pro` had to be added alongside the schematic, or KiCad never loads the
directory's library tables and reports "the current configuration does not include the footprint
library".
