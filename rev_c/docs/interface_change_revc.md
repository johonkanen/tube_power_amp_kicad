# Power amp rev C: interface changes for docs/interfaces.md (draft 2026-11-30)

From the power amp session (tube_power_amp_kicad, rev C at 5ecc379) to the coordinating session.
Rev C is routed and passes DRC 0, 0 unconnected, parity 0. Fab outputs are in rev_c/fab. Nothing is ordered
until this interface is agreed. Decisions are the user's of 2026-11-25 / 2026-11-28 (rev_c/PLAN.md D1-D7, F1-F5).

## 1. Changes to make in interfaces.md

| Section | Now | Rev C |
|---|---|---|
| SAFE-1 BIAS_EN | watchdog pump, W15-6 | **removed.** The DAC resets to zero (cold), and the FPGA owns the bias |
| SAFE-2 over-current | comparator 220 mA, latch, OC_TRIP_N | **FPGA**, from the ADC readings (F1). The trip drops HV_ENABLE |
| SAFE-3 BIAS_OK | hardware monitors, W15-7 | **FPGA**, from ADC3 (F2) |
| SAFE-6 / W16 | HV_PERMIT loop, power amp to HV supplies | **removed.** No J503 / W16 on the power amp, so the HV supplies' J501 for it goes too |
| 8 HV cut-off | "HV_PERMIT AND HV_ENABLE" | **HV_ENABLE alone** (W17 pad 38 to the Si8271 EN pins, 10k pull-down, bridges stop in < 100 µs). The PSU's main-voltage cut is the backstop when the control board is missing. Please remove the stale HV_PERMIT line |
| 8 WARM_OK | hardware timer (proposed) | firmware only |
| 6.1 / 7.3 W14 on the power amp | template with expander, OC_CLR, HV_PERMIT_REQ | **supplies only** (see 2) |
| 6.3 W15 pins 6-9 | BIAS_EN, BIAS_OK, OC_TRIP_N, HV_PERMIT_MON | **spare** (not connected on the power amp) |
| 6.3 I2C addresses | DAC 0x48, ADC 0x4B | **ADS1115 0x48 / 0x49 / 0x4B, DAC7578 0x4A** |
| 3.2 rail currents (power amp) | -80 V 5.4-22.7 mA; +15 V 41 / 50 mA; -15 V 9 / 10 mA; +5 V 6 / 9 mA | **-80 V ≤ 14.8 mA (op amps) + about 1 mA; +15 V ≤ 15 mA; -15 V 0; +5 V about 5 mA** |

## 2. Ribbon pinouts as built (power amp side, 1.27 mm box headers)

**W14, J501, 2x7** (pin 1 at chassis (495.59, 133.435), long axis along x):

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | +5 V | 2 | GND |
| 3 | +15 V | 4 | GND |
| 5 | NC (was -15 V) | 6 | GND |
| 7 | NC (SPI) | 8 | GND |
| 9 | NC (SPI) | 10 | NC (SPI) |
| 11 | NC (SPI) | 12 | NC (MUTE_ALL_N) |
| 13 | NC (RESET_N) | 14 | GND |

**W15, J502, 2x5** (pin 1 at chassis (511.935, 143.64), long axis along y):

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | GND | 2 | SCL |
| 3 | GND | 4 | SDA |
| 5 | GND | 6 | spare |
| 7 | spare | 8 | spare |
| 9 | spare | 10 | GND |

- **I2C:** the power amp has 4.7k pull-ups to its +5 V and 100 Ω in series on SDA / SCL. Please state the control
  board's pull-ups, so the total stays within the I2C limits (rise time at the chosen clock).
- **Ground:** all ribbon grounds are GNDD (the DGND island). It meets the analog GND only through the 10 Ω ‖ 100 nF soft tie.

## 3. FPGA requirements (they replace rev B's hardware)

- **F1 over-current**, per tube, from ADC1 / ADC2. At 860 SPS all four channels are read at least every 10 ms.
  A trip drops HV_ENABLE. The heartbeat one-shot also drops it within about 20 µs if the FPGA stalls.
- **F2 rail monitoring** from ADC3: -80 V, +15 V, +5 V, and VREF2V5 against the ADC's internal reference.
- **F3 stale data:** an I2C error, an ADC that doesn't respond, or a reading that doesn't update is a fault.
- **F4 bias sequence:** the DAC stays at zero until -80 V and +15 V are good. HV comes only after warm-up. The DAC
  codes are clamped for each tube type. Preferred: -80 V up no later than +15 V.
- **F5 readback:** a DAC write must show up in the cathode current within the expected time once the HV is on.

## 4. Needs the control board's answer before the power amp is ordered

1. **J501 / J502 keying.** The power amp footprints carry the shroud outline (5.0 x 15.19 / 12.65 mm) but no
   key-slot side. Which long side has the key, relative to pin 1, for the cable to mate with the control board's
   J4 / J5 (straight-through ribbon, same keying both ends)?
2. **The final box-header part** (hanxia JN1.27-2xNP or XFCN BH127V) and its pad pattern. The power amp uses
   1.0 mm pads with 0.65 mm drills (KiCad's 1.27 mm header).
3. **Confirmation** that nothing on the control board still expects BIAS_OK, OC_TRIP_N, HV_PERMIT_MON, BIAS_EN,
   SPI, MUTE_ALL_N, RESET_N or -15 V from the power amp.
4. **J105 (W24 drive):** genuine Molex 39-28-1063, holes 1.40 mm. If the drive cable's mating part changes, tell us.
