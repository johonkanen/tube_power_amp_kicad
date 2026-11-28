# Rev C: pre-order part checks (2026-11-28)

These checks cover the BOM (`rev_c/bom/tube_power_amp_revc_bom.csv`), the footprint map and the board-local footprints, compared against datasheets and manufacturer pages. This was a read-only pass, and every footprint change below is only a proposal. "Stock" figures are distributor snapshots taken from search results on 2026-11-28, so check them live before ordering. Where a source could not be reached, the text says so.

## Summary

### Parts OK as they are

- **OPA462 footprint.** `Package_SO:TI_SO-PowerPAD-8_ThermalVias` matches TI's DDA0008J land pattern: pads, pitch, exposed-pad mask opening and paste. The output swing covers −70 V to −3.3 V with margin.
- **ADS1115IDGSR, DAC7578SPW / SPWR:** Active (TI package addenda).
- **J105, Molex 39-28-1063** (5566-06A): vertical, no pegs, 600 V, 8 A for 4-6 circuits, 1.6 mm board. The KiCad footprint is the matching 5566-06A pattern. The 94V-0 version is 39-28-8060.
- **C101-C104, WIMA MKP4J032205D00KSSD** (220 nF / 630 V, 7 x 16.5 x 26.5 mm, P 22.5 mm, 0.8 mm leads): fits `C_Rect_L26.5mm_W8.5mm_P22.50mm_MKS4`.
- **J101, J102, J104, J201, Würth 7471212** (4.8 mm, 2 legs on 5.0 mm, 1.4 mm hole, 15 A): exact match to the `BladeTab_4.8mm_*` footprints.
- **R201, Yageo/Vitrohm CRF110** (= CRF251-4; L ≤ 9.0 mm, D ≤ 3.0 mm, 0.65 mm leads, 1.0 W at 70 °C): fits `R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm`.
- **S3M-E3/57T, S1G-E3/61T, P6KE350CA:** orderable, with stock at distributors.
- **Octal sockets, Belton VT8-PT:** 8x Ø1.6 mm holes on Ø17.2 mm, which matches `Valve_Octal_Belton_PCD17.20mm`. The legs reach through a 1.6 mm board with 11-12 mm to spare (section 4).
- **C305 / C306 / C308 / C309** (1 µF 0603 50 V at about 0.25 V): DC bias is negligible at 0.5 % of rated voltage, so there is no issue.

### Parts needing a footprint change (proposals)

| Ref(s) | Current footprint | Proposed | Why |
|---|---|---|---|
| C207, C211, C215, C219 (1 µF / 100 V bias output) | `Capacitor_SMD:C_0805_2012Metric` | `Capacitor_SMD:C_1206_3216Metric` with **Kyocera AVX KGM31AS72A225KU** (= 12061Z225KAT2A; 2.2 µF, 100 V, X7S, 1206) | The 0805 keeps about 0.25 µF at 70 V (sim). Murata's curve for a 1 µF / 100 V **1206** (GRM31CR72A105KA01) shows about −64 % at 70 V, so 0.36 µF, which still fails. Kyocera's curve for the 2.2 µF / 100 V X7S 1206 shows about −68 % at 70 V, so **about 0.7 µF**, which passes the 0.5 µF target |
| C201 (100 µF / 100 V) | `Capacitor_THT:CP_Radial_D10.0mm_P5.00mm` | `Capacitor_THT:CP_Radial_D12.5mm_P5.00mm` | The candidate part **UPW2A101MPD does not exist**. Nichicon's UPW table lists 100 µF / 100 V only as **UPW2A101MHD**, which is **12.5 x 20 mm**, P 5.0 mm, 0.6 mm leads. The alternative that keeps D10 is under decisions |
| J103 (6.3 mm tabs) | `BladeTab_6.3mm_x2_P11.50mm`: legs on 5.00 mm, 1.4 mm holes | Same footprint with the legs on **5.08 mm** (pads at ±2.54) and the 1.4 mm drill kept, if Würth **7471287** is chosen | No 6.3 mm Würth tab has a 5.00 mm leg pitch. 7471287 has legs 1.27 mm (−0.2) wide on 5.08 mm, and Würth recommends a 1.3 mm (+0.1) hole. A 1.4 mm hole is inside that tolerance. Alternatively, Vogt 3866 B 6.3x0.8 has A = 5.00 mm and needs no change (decision D2) |
| R103, R107, R115 (5 W, lying) | `Resistor_THT:R_Axial_Power_L25.0mm_W6.4mm_P27.94mm` | `tube_power_amp_revc:R_Axial_Power_L25.0mm_W6.4mm_P30.00mm` (rev A's, already in the board library) or stock `..._P30.48mm` | The only 25 x 6 mm 5 W part found, Yageo SQP5WS, has a 25 ±1.5 mm body. On a 27.94 mm pitch that leaves 1.47 mm per side for the lead bend at nominal length and **0.72 mm** at maximum, too close to a cement body. Rev A used 30.00 mm |

### Parts needing a decision

| # | Item | Options |
|---|---|---|
| D1 | **OPA462 order code.** The BOM says `OPA462DDAR`, which is **not a TI part number**. The orderable parts are **OPA462IDDAR** (2500 T&R) and **OPA462IDDA** (75 / tube), both Active | Fix the BOM to OPA462IDDAR. TI showed it **out of stock** on 2026-11-28. Search snapshots show DigiKey with about 900-3,250 in stock, LCSC (C1855811) with 3 in stock at about $20, and Mouser with 0. For JLC assembly, buy from DigiKey and consign the parts, or pre-order through JLC global sourcing |
| D2 | **6.3 mm tab for J103** | (a) Würth 7471287 (15 A, distributors stock it) with the 5.08 mm footprint change above; or (b) **Vogt 3866 B Ms sn 6.3x0.8** (TME 3866B.68): leg spacing A = 5.00 mm, legs 1.30 mm wide, recommended hole 1.30 mm. It needs no footprint change, but its sheet gives no current rating, and the 1.4 mm hole is 0.1 mm over Vogt's figure. Recommendation: (a) |
| D3 | **5 W screen resistors.** Yageo **SQP5WS** (25 x 6 x 6 mm, 0.65 mm leads, 32 mm leads each side, 350 V max working, 700 V insulation, 5 W at 40 °C, about 4.4 W at 70 °C) fits both the lying 6.4 mm footprint and the standing R111 footprint. However, **no distributor listing for SQP5WS was found**. The widely stocked **SQP500JB-1K** is 22 x 9.5 x 9.0 mm | (a) SQP5WS, if a distributor can supply it, with the 30 mm pitch change; or (b) SQP500JB-1K with the lying footprint changed to `R_Axial_Power_L25.0mm_W9.0mm_P27.94mm` (body 22 mm, so a 27.94 mm pitch is fine), if the B side has room for a 9.5 mm wide body. R111 can stand on its existing W9.0 footprint in either case. Note: SQP has a metal-oxide film element at 1k ("film" range 150 Ω-1 MΩ) and a flameproof ceramic case |
| D4 | **C201 if the D10 footprint must stay** | UPW2A680MPD, 68 µF / 100 V, 10 x 20 mm, P 5.0 mm (same Nichicon table). The plan's hold-up figure would need to accept 68 µF |
| D5 | **RGP02-20E-E3/54:** DigiKey and Octopart list it as **NRND** | Still stocked: Arrow about 2,680, element14 about 3,841, LCSC C467580 about 3,481 (snapshots). Buy now for the build. A replacement for later (2 kV, ≥ 0.5 A, fast) is not checked here |
| D6 | **Grid leaks R101 / R105 / R109 / R113:** the candidate is only a class ("KOA HV732H / Vishay CRHV class") | Proposal: **Stackpole HVCB2512FKD91K0**: HVC2512, 2 W at 70 °C, **3000 V max working**, 1 % / ±100 ppm, 10k-1G range (Stackpole HVC catalogue). Its sibling HVCB2512FKC100K is Active, with 25,658 at DigiKey. The 91k0 code is built from the catalogue's ordering scheme, so confirm it at a distributor |
| D7 | **OPA462 at 70 °C ambient:** its grade is −40 to 85 °C (TI addendum) | Junction temperature is about 70 + 0.35 W x 36.7 K/W ≈ 83 °C with the JEDEC board, and the thermal shutdown alarm is at 150 °C. That is fine, but keep the M80 copper under each op amp |
| D8 | **Vague candidates:** C202 etc., C203..., C206..., C302 / C303, R104 (1R 1 W metal strip), R204 / R205 (0.1 % thin film) | Section 5 |

---

## 1. OPA462 (U203-U206)

Source: TI datasheet SBOS803A (Dec 2019), text in the session scratchpad, including the package addendum (10-Nov-2025), the materials information (10-Aug-2026) and drawing DDA0008J (4221637/B). The product page is https://www.ti.com/product/OPA462/part-details/OPA462IDDAR.

| Item | DDA0008J / datasheet | KiCad `TI_SO-PowerPAD-8_ThermalVias` | Finding |
|---|---|---|---|
| Signal pads | 8x (1.55 x 0.6), 6x 1.27 pitch, row span (5.4) | 1.55 x 0.6 at x ±2.7, 1.27 pitch | Same |
| Exposed-pad mask opening (solder-mask-defined pad) | (2.6 x 3.1) | F.Cu + F.Mask + F.Paste pad 2.6 x 3.1 | Same |
| Exposed-pad copper | (2.95 x 4.9), "note 9: size of metal pad may vary due to creepage requirement" | F.Cu and B.Cu 2.95 x 4.5 (no mask) | 0.4 mm shorter than TI's example. Allowed by note 9 and keeps more distance to pins 1/4/5/8 |
| Paste | 2.6 x 3.1 for a 0.125 mm stencil (2.91 x 3.47 at 0.1 mm) | 2.6 x 3.1 | Same, for JLC's 0.12 mm stencil |
| Thermal vias | ≥ 5 holes of 0.33 mm (13 mil) under the pad, plated to V−, solid (no spokes), bottom side tented (section 10.1.2) | 8 vias, 0.3 mm drill / 0.6 mm pad, "*.Cu" only (tented on both sides) | OK. Connect them solid to the In2 M80 pour (no thermal relief). The PLAN says the V− pin is stubbed to the pad |
| PowerPAD potential | "internally connected to V−" | M80 | OK |
| Thermal | RθJA 36.7 K/W, RθJC(bot) 2.1 K/W (section 6.4) | 0.35 W → about 13 K rise | OK |
| **Output swing** | RL = 10 kΩ at Vs = ±90 V: **(V−)+3 V to (V+)−1.5 V**; RL = 5 kΩ: (V−)+5 / (V+)−3 (section 6.6, table "Output") | V− = −80 V, V+ = +15 V → **−77 V to +13.5 V** at 10 kΩ. Load here is about 0.25 mA plus 1k/1 µF, much lighter than 10 kΩ at full swing | The required −70 V to −3.3 V has **7 V of margin at the bottom**. Cold bias still works while |V−| ≥ 73 V |
| CLOAD | 200 pF | The 1 µF sits behind 1k | Isolated. The sim already showed 81° phase margin. Re-run it with the proposed 2.2 µF (about 0.7 µF effective at 70 V, 2.2 µF near 0 V) |
| **Order code** | Addendum: **OPA462IDDA** (tube 75), **OPA462IDDAR** (T&R 2500), both Active, MSL 2, −40 to 85 °C | BOM: `OPA462DDAR` | **Wrong code: change it to OPA462IDDAR** (D1) |
| Stock | TI page: OPA462IDDAR **out of stock**, OPA462IDDA out of stock (2026-11-28) | Snapshots: DigiKey 11502033 about 900-3,250; LCSC C1855811 3 pcs; Mouser 0 | D1 |

Action: change the BOM code. No footprint change.

## 2. MLCC DC-bias checks

| Ref(s) | Part | Source | Finding | Action |
|---|---|---|---|---|
| C207, C211, C215, C219 (now) | 1 µF / 100 V X7S 0805, Murata GRM21BC72A105KE01 | Murata reference sheet GRM21BC72A105KE01-01A (Jun 2026; no bias chart in it); sim (README) | About 0.25 µF at 70 V, so it fails 0.5 µF | Replace |
| (rejected) | 1 µF / 100 V X7R **1206**, Murata GRM31CR72A105KA01L | Murata data sheet with chart "DC bias characteristics" (rev 2013-03-08, via https://datasheet.octopart.com/GRM31CR72A105KA01L-Murata-datasheet-14397752.pdf) | Curve: −50 % at 50 V, **about −64 % at 70 V → about 0.36 µF** | Not enough |
| (not verified) | 1 µF / 100 V X7R **1210**, Murata GRM32ER72A105KA01L | Murata reference sheet GRM32ER72A105KA01-01A (Jun 2026, published); Murata data sheet 2015-12-04 "In Production" (https://www.farnell.com/datasheets/2048634.pdf) | **No DC-bias curve reached.** The 2015 sheet and the 2026 reference sheet have none; Murata's product page / SimSurfing is JavaScript only, and TDK's product pages returned 403. Octopart and SnapMagic flag the L code as NRND / EOL, but Murata's 2026 sheet still lists it | Not proposed without a curve |
| **C207, C211, C215, C219 (proposed)** | **Kyocera AVX KGM31AS72A225KU** (US name **12061Z225KAT2A**; Kyocera name CM316X7S225K100A): 2.2 µF ±10 %, **100 V, X7S, 1206**, 1.6 mm thick | Kyocera characteristic data https://ele.kyocera.com/assets/products/capacitor/characteristic-data/KGM31AS72A225K-DATA.pdf (DC bias chart); DigiKey 478-KGM31AS72A225KUCT-ND (about 760 in stock, 20 weeks) | Curve: −48 % at 40 V, −63 % at 60 V, −74 % at 80 V → **about −68 % at 70 V, so about 0.70 µF**. X7S is ±22 % over −55 to 125 °C. At 70 °C it loses at most a few more % | **Footprint 0805 → 1206** (summary table). Re-run the op amp sim with 2.2 µF |
| C202, C209, C213, C217, C221 (100 nF / 100 V 0805, GND-M80, 80 V) | Proposal: Murata **GRM21BR72A104KAC4L** (0805, X7R, 100 V, 100 nF) | Murata reference sheet GRM21BR72A104KAC4-01A (Jun 2026). **No bias curve reached** | At 80 % of rating an 0805 X7R usually keeps only a fraction of its value. These are supply decouplers next to bulk caps, so even 20-30 nF does the job. Not a fit issue | Keep 0805. If there is room, a 1206 100 nF / 100 V gives more left at 80 V (optional) |
| C305, C306, C308, C309 (1 µF 0603 50 V, about 0.25 V across) | Any 1 µF 50 V X7R 0603 | — | 0.5 % of rated voltage: no measurable bias loss | OK |
| C302 (10 µF / 25 V 1206 on +15 V) | — | — | 60 % of rated voltage: the effective value drops a lot, but it is bulk only | OK, optional 35-50 V part |

## 3. Order codes to confirm

### 3.1 PCB blade tabs

Footprints: board library `BladeTab_*`. Every tab has 2 pads, Ø2.6 mm pad, 1.4 mm drill, legs on 5.00 mm.

| Ref(s) | Part number | Source | Finding | Action |
|---|---|---|---|---|
| J101 (2x), J102, J104 (3x), J201 (2x): 4.8 mm, 8 tabs in all | **Würth 7471212** (WA-MTAB, 4.8 x 0.8 mm blade, vertical, brass / tin) | Würth datasheet https://www.we-online.com/components/products/datasheet/7471212.pdf (rev 001.002, 2025-01-03); Würth catalogue https://www.we-online.com/en/components/products/MTAB_MOUNTING_TABS | 2 legs **1.2 x 0.8 mm on 5.0 mm**, **recommended hole Ø1.4**, legs 3.4 mm below the shoulder (1.8 mm through a 1.6 mm board), height 13.0 mm, **15 A**. Mouser 710-7471212 about 7,960; element14 3757666 about 3,700 | Exact match, no change. J101 at 3 A is fine |
| J103 (2x 6.3 mm, 6.4 A) | **Würth 7471287** (6.35 x 0.81 mm, vertical) | https://www.we-online.com/components/products/datasheet/7471287.pdf (2025-01-03) | Legs 1.27 (−0.2) mm on **5.08 mm**, recommended hole **Ø1.3 (+0.1)**, 3.81 mm leg length, height 14.02 mm, **15 A** | Pads to ±2.54 mm (summary table), drill 1.4 stays. Or D2 |
| J103 (alternative) | **Vogt 3866 B Ms sn 6.3x0.8** (TME SKU 3866B.68) | Vogt product data sheet PDS_3866b.68_EN_V1 (2023-01-16) via https://www.tme.com/Document/bd6c7c248324e37935b20aa267eaaa51/3866b.68.pdf | A = 5.00 (leg spacing), B = 1.30 (leg width), S = 0.8, T = 4.10 (leg length), hole Ø1.30. No current rating given | No footprint change. The hole is 0.1 mm larger than Vogt's figure. D2 |
| — | Keystone 1285 / TE FASTON PCB tabs | Search only | The Keystone and TE single-terminal tabs found have one leg, or 5.08 mm / 1.17 mm holes | Not a fit for this footprint |

### 3.2 Molex Mini-Fit Jr 2x3 vertical header (J105)

| Ref | Part number | Source | Finding | Action |
|---|---|---|---|---|
| J105 | **Molex 39-28-1063** (5566-06A), or **39-28-8060** for UL 94V-0 | Molex catalogue page "Mini-Fit Jr Header 5566 Vertical, Dual Row, Without Pegs, without Drain Holes" (https://www.farnell.com/datasheets/22583.pdf, 2006); element14 9732101; Arrow "without Snap-in Plastic Peg PCB Lock" | **600 V**, 8.0 A for 4-6 circuits (16 AWG), DWV 1500 V AC, PCB thickness 1.60 mm, −40 to +105 °C, nylon 6/6 94V-2 (1063) or 94V-0 (8060). No pegs, so no peg holes are needed | The KiCad footprint (6 pads, 4.2 mm pitch, rows 5.5 mm apart, 1.4 mm drill, no peg holes) is the 5566-06A pattern. **Molex's sales drawing 039281063_sd.pdf could not be reached (timeouts)**, so the hole diameter was not cross-checked against Molex's own drawing. Mates with 5557 housing 39-01-2060 and 5556 terminals 39-00-0039 (BOM note, not re-checked) |

### 3.3 220 nF / 630 V MKP (C101-C104)

Footprint `C_Rect_L26.5mm_W8.5mm_P22.50mm_MKS4`: box 26.5 x 8.5 mm, pads at 0 / 22.5 mm, drill 1.2 mm.

| Part number | Source | Size (W x H x L), pitch, lead | Finding |
|---|---|---|---|
| **WIMA MKP4J032205D00KSSD** (630 V, ±10 %, bulk, 6-2 mm pins) | WIMA MKP 4 datasheet (03.26), https://www.wima.de/wp-content/uploads/media/e_WIMA_MKP_4.pdf | **7 x 16.5 x 26.5 mm, P 22.5 mm, Ø0.8 mm** | **Fits.** 16.5 mm tall: check the height on its side of the board |
| (WIMA MKP4J032204J00, P 15) | same | 9 x 16 x 18 mm | Wrong pitch and too wide |
| Kemet R76PN3220SE30J / R76PN32204030J | DigiKey 5731090, Arrow listing | 10 x 18.5 x 26.5 mm, P 22.5 mm | **Too wide** (10 mm > 8.5 mm). The Kemet datasheet itself could not be fetched (expired certificate) |
| Vishay MKP1848 | — | — | Not checked. It is a DC-link family, not a 220 nF / 630 V class part |

Action: order WIMA MKP4J032205D00KSSD. No footprint change.

### 3.4 Grid leaks 91k 2512 (R101, R105, R109, R113)

| Part number | Source | Finding | Action |
|---|---|---|---|
| **Stackpole HVCB2512FKD91K0** | Stackpole HVC catalogue https://www.seielect.com/catalog/SEI-HVC.pdf | HVC2512: **2 W at 70 °C, 3000 V max working**. 1 % at ±100 ppm covers 10k and up; the ±50 ppm 1 % range starts at 100k, so 91k needs TCR code D (100 ppm). Ordering scheme HVCB + 2512 + F (1 %) + K (7" plastic tape) + D (100 ppm) + 91K0 | The code is built from the catalogue scheme, so confirm the exact listing. The sibling HVCB2512FKC100K is Active (DigiKey 1948069, 25,658 in stock). At −70 V DC and −240 V transients this has more than 10x margin. Standard 2512 thick film (RC/CRCW, 200 V) would also do for −70 V but not with margin for −240 V, so keep the HV part |

### 3.5 1k 5 W flameproof screen resistors (R103, R107, R115 lying; R111 standing)

| Part number | Source | Finding | Action |
|---|---|---|---|
| **Yageo SQP5WSJB-1K** (series SQP5WS) | Yageo SQP/NSP specification, Apr 10 2026 V.5, https://www.yageogroup.com/component-documentation/download/specsheet/SQP500JB-1K | **25 ±1.5 x 6.0 ±1.0 x 6.0 ±1.0 mm**, leads Ø0.65 mm, 32 ±3 mm each; 5 W at 40 °C, derating to 51 % at 155 °C (**about 4.4 W at 70 °C**); 350 V max working, 700 V insulation; 1k uses a metal-oxide film element; flameproof ceramic case | Fits the 6.4 mm box and the standing R111 footprint. The 27.94 mm pitch is too tight for the lead bend, so change it to P30.00 / P30.48 (summary table). **No distributor stock found**: D3 |
| **Yageo SQP500JB-1K** | same spec; DigiKey 18703 (about 3,050), Arrow, RS 199-1697 | 22 ±1.5 x **9.5** x 9.0 mm, Ø0.8 mm leads, same ratings | Does not fit the 6.4 mm wide box. It fits `R_Axial_Power_L25.0mm_W9.0mm_P27.94mm` lying. R111 standing is fine on the existing W9.0 footprint. D3 |

### 3.6 Other parts

| Ref(s) | Part number | Source | Finding | Action |
|---|---|---|---|---|
| D101, D104 | Vishay RGP02-20E-E3/54 (2 kV, 0.5 A, DO-204AL) | DigiKey 2145619 (0 stock, **NRND**), Octopart (NRND), Arrow about 2,680, element14 2335160, LCSC C467580 about 3,481 | Orderable now, being phased out | D5: buy now |
| D102, D103, D105, D106 | **Littelfuse P6KE350CA** (DO-15 / DO-204AC, bidirectional) | DigiKey 688124 (about 12,000) and P6KE350CA-B 5234616 (about 950); Vishay P6KE350CA-E3/54 is not normally stocked (13 weeks) | Available. Order the Littelfuse part, not the Vishay one | OK |
| D107-D110 | Vishay S3M-E3/57T (SMC) | LCSC C241916 about 11,000; Future (15-week factory lead) | Available | OK |
| D201 | Vishay **S1G-E3/61T** (SMA, 400 V 1 A) | Future: Active, about 367,000; LCSC C466986 | Available. The BOM only says "S1G (1N4004 class)", so put the full code in | Make the BOM code S1G-E3/61T |
| R201 | Yageo/Vitrohm **CRF110JT-52-10RUL** (= historical CRF251-4) | Yageo CRF series datasheet 3200.18-450.121.15, 2026-02-25, https://yageogroup.com/download/datasheet/CRF200JK-ZB-220RUL; element14 3766241 | 1.1 W at 40 °C, **1.0 W at 70 °C**, 1R-100R, **L ≤ 9.0 mm, D ≤ 3.0 mm, Ø0.65 mm leads** (fits DIN0309 P12.7, drill 0.8). UL1412. The fusing time (< 1 s) is specified only for **mains voltage (120 / 230 V)**. At −80 V it is "to be tested in the final application" | OK. Note the fusing caveat |

## 4. Octal sockets (V1-V4)

Source: Belton VT8 series sheet (VT8-ST / VT8-PT), https://partsconnexion.com/product_images/downloads/BELTON-54795.pdf. TubeAmpDoctor and PartsConnexion list the VT8-PT as the one-piece PCB socket with 20 mm pins.

- PCB holes: **8x Ø1.6 mm on Ø17.2 mm**, 45° spacing, the key at 25° / 20°. This matches `Valve_Octal_Belton_PCD17.20mm`: drill 1.6 mm, pitch circle 17.20 mm.
- Side view (VT8-PT), measured from the top face:
  - the flange starts 4 mm down and is 1 mm thick, so its underside is at 5 mm;
  - the body ends at 13.5 mm;
  - the pins stick out **20.5 mm below the body**.
  - So the pin tips are **29 mm below the flange underside**.
  - Body Ø30 mm at the flange, Ø25.4 mm below it; saddle holes on 40 mm centres, 3.5 mm.
- Fit with the flange 15 mm above the board's top face (plate thickness t on top of that if the flange sits on top of the plate):
  - pins enter the board 15 + t − 8.5 = 6.5 + t mm below the body;
  - they **protrude 29 − (15 + t) − 1.6 = 12.4 − t mm** below the board, about 11 mm for a 1.5 mm plate.
  - The legs are long enough with plenty to spare. Trim after soldering.
  - The drawing does not give the pin cross-section. The 1.6 mm holes are Belton's own figure.

## 5. BOM entries that are missing, vague or wrong

| Ref(s) | BOM text | Problem | Proposal |
|---|---|---|---|
| U203-U206 | OPA462DDAR | Not a TI code | **OPA462IDDAR** |
| C201 | UPW2A101MPD | Does not exist. 100 µF / 100 V UPW is **UPW2A101MHD**, 12.5 x 20 mm | UPW2A101MHD with the D12.5 footprint, or UPW2A680MPD (68 µF, 10 x 20 mm) on D10 (D4) |
| C207, C211, C215, C219 | "1u 100 V X7R / X7S 0805 (GRM21BC72A105 class)" | Too little capacitance at 70 V | KGM31AS72A225KU / 12061Z225KAT2A, 1206 (section 2) |
| C202, C209, C213, C217, C221 | "100n 100 V X7R / X7S 0805 (GRM21BC72A105 class for 1 uF)" | The class reference is for a 1 µF part | **GRM21BR72A104KAC4L** (Murata 0805 X7R 100 V 100 nF; reference sheet Jun 2026) |
| J101, J102, J104, J201 | "order code to confirm" | — | **Würth 7471212** x 8 |
| J103 | "order code to confirm" | — | Würth 7471287 x 2 (5.08 mm footprint) or Vogt 3866 B 6.3x0.8 (D2) |
| J105 | "39-28-1063 class" | — | **39-28-1063** (or 39-28-8060 for 94V-0) |
| C101-C104 | "WIMA MKP4 26.5 x 7 / Kemet R76 class" | Kemet R76 at 220 nF / 630 V / P 22.5 mm is 10 mm wide | **WIMA MKP4J032205D00KSSD** |
| R101, R105, R109, R113 | "KOA HV732H / Vishay CRHV class" | Class only | **Stackpole HVCB2512FKD91K0** (D6) |
| R103, R107, R111, R115 | "1k 5 W flameproof metal oxide" | No order code | SQP5WSJB-1K or SQP500JB-1K (D3) |
| R201 | "CRF251-4 / CRF110 10R" | Two names for the same part | **CRF110JT-52-10RUL** |
| D201 | "S1G (1N4004 class)" | No full code | **S1G-E3/61T** |
| R104, R108, R112, R116 | "1R 1 W 1 % 50 ppm/K metal strip (2512)" | No part number; not checked that a metal-strip family covers 1 Ω in 2512 | Pick at order time. A 1 W 2512 thick film at 1 % / 100 ppm would also do (calibrated in firmware). Not verified here |
| R204, R209, R214, R219 / R205, R210, R215, R220 | "10k / 280k 0.1 % 25 ppm thin film 1206" | No part number | Pick a 0.1 % / 25 ppm 1206 thin film at order time. The 280k parts see about 72 V, so check the series' 1206 voltage rating (≥ 100 V). Not verified here |
| C206, C210, C214, C218 | "330n 50 V X7R 0805 (C0G 1206 preferred)" | Open choice | X7R is fine at ≤ 2.3 V DC (negligible bias loss); C0G is optional |
| C203..., C205..., R2xx/R3xx 0603 | Generic | — | JLC basic parts at order time |
| V1-V4 | "Belton octal PCB socket (as rev A)" | No code | **Belton VT8-PT** (long-pin PCB type, 20.5 mm pins) |
| J501, J502, U201 | Würth 61201421621 / 61201021621, ADR4525BRZ | — | Not re-checked in this pass |

## Sources that could not be reached

- Murata product pages and SimSurfing (JavaScript only), TDK product pages and characterisation sheets (HTTP 403). So there is no DC-bias curve for the 1210 1 µF / 100 V or the 0805 100 nF / 100 V parts.
- Molex part page and sales drawing 039281063_sd.pdf (timeouts).
- Kemet R76 datasheet (expired TLS certificate).
- TE 1217127-1 datasheet (HTTP 500).
- Vishay RCV / CRHV pages (404).
