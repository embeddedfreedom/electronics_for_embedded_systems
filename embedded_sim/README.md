# Embedded Lessons 1–20 and Reference Track 21–33 — ngspice Benches

All netlists are written for **ngspice 36** and use the lesson or reference-track models described in the text. Run from this directory so the `wrdata` files land here.

## Lesson 1

```bash
ngspice -b lesson01_led.cir
ngspice -b lesson01_divider.cir
```

Expected:

- `lesson01_led.log`: LED voltage about 1.938 V, source current about −6.19 mA.
- `lesson01_divider.log`: `out ≈ 3.17393 V` with the 3.3 MΩ leakage resistor.

## Lesson 2

```bash
ngspice -b lesson02_rc.cir
ngspice -b lesson02_bypass.cir
ngspice -b lesson02_bypass_05n.cir
```

Expected:

- `lesson02_rc_tran.txt`: final output about 3.2998 V; 10–90% rise about 220 ns.
- `lesson02_bypass_5n.txt`: minimum rail about 2.743 V (0.557 V droop).
- `lesson02_bypass_05n.txt`: minimum rail about 3.041 V (0.259 V droop).

Remember: `wrdata` with two vectors writes a separate scale column for each vector. `lesson02_rc_tran.txt` is `time, v(out), time, v(in)`.

## Lesson 3

```bash
ngspice -b lesson03_trace.cir
ngspice -b lesson03_ground_bounce.cir
ngspice -b lesson03_ground_bounce_05n.cir
ngspice -b lesson03_ground_bounce_20n.cir
```

Expected:

- `lesson03_trace_dc.txt`: at 2 A, `v(out) ≈ 39.3 mV`; at 10 A, `196.6 mV`.
- `lesson03_gb_5n.txt`: peak local ground about 0.500 V.
- `lesson03_gb_05n.txt`: about 0.050 V.
- `lesson03_gb_20n.txt`: about 2.00 V.

The 50 Ω resistor in the ground-bounce bench is a simulation helper, not a real ground resistance.

## Lesson 4

```bash
ngspice -b lesson04_tline.cir
ngspice -b lesson04_tline_50_open.cir
ngspice -b lesson04_tline_10_50.cir
ngspice -b lesson04_tline_50_50.cir
```

Expected load peaks:

| File | Source | Load | Peak |
|---|---|---|---|
| `lesson04_tline_10_open.txt` | 10 Ω | open | 1.667 V |
| `lesson04_tline_50_open.txt` | 50 Ω | open | 1.000 V |
| `lesson04_tline_10_50.txt` | 10 Ω | 50 Ω | 0.833 V |
| `lesson04_tline_50_50.txt` | 50 Ω | 50 Ω | 0.500 V |

The line is `T1 line 0 out 0 Z0=50 TD=1n`; `TD` is the one-way delay.

## Lesson 5

```bash
ngspice -b lesson05_crystal.cir
ngspice -b lesson05_crystal_cl10.cir
ngspice -b lesson05_crystal_cl10_5.cir
ngspice -b lesson05_crystal_cl15.cir
```

Expected parallel-resonance peaks:

| File | Load | Peak frequency |
|---|---|---|
| `lesson05_crystal.txt` | none | 8.0295 MHz |
| `lesson05_crystal_cl10.txt` | 10 pF | 8.008625 MHz |
| `lesson05_crystal_cl10_5.txt` | 10.5 pF | 8.0082875 MHz |
| `lesson05_crystal_cl15.txt` | 15 pF | 8.006063 MHz |

The crystal model is a teaching model: $L_m=10$ mH, $C_m=39.6$ fF, $R_m=200$ Ω, $C_0=5$ pF, $Q\approx2500$. A real crystal's Q is much higher, so its peak is narrower and its startup is slower.

## Lesson 6

```bash
ngspice -b lesson06_relay.cir
ngspice -b lesson06_relay_nodiode.cir
ngspice -b lesson06_mosfet.cir
ngspice -b lesson06_mosfet_sw.cir
```

Expected:

- Relay steady state: $I_C\approx117.8$ mA, $V_{CE}\approx0.222$ V, $I_B\approx10.79$ mA, forced beta 10.9.
- Relay flyback peak: 12.973 V. Without the diode, the model reaches about 4760 V; that is an artifact, not a rating.
- MOSFET static: at $V_{GS}=10$ V, $V_{DS}\approx0.329$ V, $I_D\approx4.931$ A, $R_{DS(on)}\approx66.7$ mΩ. At $V_{GS}=3.3$ V, $V_{DS}\approx0.758$ V, $I_D\approx4.842$ A.
- MOSFET switching: 10–90% turn-on 3.5 ns, turn-off 8.3 ns; energies 0.162 µJ and 0.283 µJ.

## Lesson 7

```bash
ngspice -b lesson07_opamp.cir
ngspice -b lesson07_opamp_tran.cir
ngspice -b lesson07_comparator.cir
```

Expected:

- AC gain at 1 kHz: 9.9984; at 100 kHz: 7.0708 with phase −45°; −3 dB at 100 kHz.
- Step response: 10–90% rise 3.49 µs.
- Comparator: rising threshold 1.8146 V, falling 1.4844 V, hysteresis 0.3302 V, output 0–3.304 V.

The op-amp is a behavioral $10^5$ gain block with a 10 Hz pole; the comparator is a behavioral $\tanh$ stage. They are lesson models, not vendor models.

## Lesson 8

```bash
ngspice -b lesson08_pdn.cir
ngspice -b lesson08_pdn_4x.cir
ngspice -b lesson08_pdn_4x_esr.cir
ngspice -b lesson08_pdn_tran.cir
ngspice -b lesson08_pdn_tran_4x.cir
ngspice -b lesson08_pdn_tran_4x_esr.cir
```

Expected:

| Case | AC maximum in 100 kHz–100 MHz | Transient droop |
|---|---|---|
| 10 µF + 100 nF | 1.055 Ω at 10.12 MHz | −0.410 V |
| 10 µF + 4×100 nF | 0.602 Ω at 5.56 MHz | −0.121 V |
| 10 µF (100 mΩ ESR) + 4×100 nF | 0.1797 Ω at 100 kHz | −0.121 V |

The target is 0.2 Ω for a 3.3 V rail, 1 A step, 0.2 V droop. Only the damped bulk case passes across the full band.

## Lesson 9

```bash
ngspice -b lesson09_stub.cir
```

Expected:

- Low-frequency output 0.5 V, corresponding to $S_{21}=1$.
- First notch at 2.497 GHz, about −49.9 dB in the sweep.
- $S_{21}$ at 500 MHz: −0.114 dB; at 1 GHz: −0.539 dB; at 2 GHz: −5.21 dB.

The line is lossless; the finite notch depth is a sweep-resolution effect. The stub delay is 0.1 ns, so the ideal first notch is 2.5 GHz.

## Lesson 10

```bash
ngspice -b lesson10_tvs.cir
ngspice -b lesson10_esd_1n5.cir
ngspice -b lesson10_esd_15n.cir
ngspice -b lesson10_esd_50n.cir
ngspice -b lesson10_esd_rc10.cir
ngspice -b lesson10_esd_rc100.cir
```

Expected:

| File | TVS loop | Pin peak | Ground bounce | TVS energy |
|---|---|---|---|---|
| `lesson10_esd_1n5.txt` | 1.5 nH | 53.09 V | about 15 V | 14.8 µJ |
| `lesson10_esd_15n.txt` | 15 nH | 458.05 V | about 150 V | 14.8 µJ |
| `lesson10_esd_50n.txt` | 50 nH | 1507.95 V | about 450 V | 14.8 µJ |

The TVS DC sweep (`lesson10_tvs.txt`) gives 6.354 V at 50 mA, 7.057 V at 10 A, 8.100 V at 30 A, and 8.611 V at 40 A.

The series-resistor benches give:

- 10 Ω, 100 pF: IC peak 32.98 V at 2.10 ns.
- 100 Ω, 100 pF: IC peak 8.09 V at 62 ns.

The source is a 30 A, 1 ns edge, 60 ns pulse—an IEC 61000-4-2-style contact-discharge approximation. The netlists do not include the IC's internal ESD cell; the `ic` node is the voltage the cell would have to survive.

## Lesson 11

```bash
ngspice -b lesson11_inrush.cir
ngspice -b lesson11_inrush_lowr.cir
ngspice -b lesson11_inrush_ntc.cir
ngspice -b lesson11_hotplug.cir
ngspice -b lesson11_hotplug_tvs.cir
ngspice -b lesson11_reverse.cir
```

Expected:

| File | Result |
|---|---|
| `lesson11_inrush.txt` | Board peak 24.836 V; peak current 105.76 A; $I^2t$ 0.192 A²s |
| `lesson11_inrush_lowr.txt` | Board peak 34.229 V; peak current 161.17 A; $I^2t$ 0.480 A²s |
| `lesson11_inrush_ntc.txt` | NTC-limited peak 4.74 A; $I^2t$ 0.0057 A²s |
| `lesson11_hotplug.txt` | Board peak 34.869 V; peak current 121.11 A; $I^2t$ 0.4114 A²s |
| `lesson11_hotplug_tvs.txt` | TVS clamp 33.584 V; TVS current 12.436 A |
| `lesson11_reverse.txt` | Blocks at −24 V; at +24 V, 23.93 V, −2.393 A, gate 9.02 V |

The current is measured through a 0 V sense source; a negative value means current flowing into the source. The reverse-PMOS bench uses a behavioral PMOS and gate clamp, not a vendor model.

## Lesson 12

```bash
ngspice -b lesson12_ldo_dc.cir
ngspice -b lesson12_ldo_tran.cir
ngspice -b lesson12_ldo_psrr.cir
ngspice -b lesson12_ldo_dropout.cir
ngspice -b lesson12_ldo_derated.cir
```

Expected:

- DC: 3.3172 V at 0 A, 3.3163 V at 0.1 A; load regulation 0.9 mV per 0.1 A.
- Dropout: 3.3058 V at $V_{in}=3.4$ V and 0.1 A, about 94 mV.
- 10 µF load step: minimum 3.2961 V, maximum 3.3372 V (20.8 mV droop).
- 3 µF load step: minimum 3.2769 V, maximum 3.3564 V (40.0 mV droop).
- PSRR: −51.17 dB at 10 Hz, −51.15 dB at 100 Hz, −49.72 dB at 1 kHz, −34.86 dB at 10 kHz, −19.05 dB at 100 kHz, −28.00 dB at 1 MHz.

The LDO is a discrete PNP with a behavioral gm error amplifier, a dominant pole at `C1=1n`, and a buffer. This is a teaching loop, not a vendor LDO model.

## Lesson 13

```bash
ngspice -b lesson13_buck.cir
ngspice -b lesson13_buck_lowsat.cir
ngspice -b lesson13_boost.cir
```

Expected:

| Case | $V_{out}$ | Output ripple | Inductor ripple | Peak current |
|---|---:|---:|---:|---:|
| Buck, 10 µH | 5.0757 V | 16.8 mV | 0.837 A | 2.448 A |
| Buck, 2.2 µH | — | 75.3 mV | 3.79 A | 3.937 A |
| Boost, 47 µH | 11.9475 V | 51.5 mV | 0.129 A | 1.28 A |

The benches are open-loop with a fixed duty (0.22 buck, 0.59 boost). The inductor current is the dominant physics; the output voltage depends on the losses and the initial conditions.

## Lesson 14

```bash
ngspice -b lesson14_reset.cir
ngspice -b lesson14_por.cir
ngspice -b lesson14_vcap.cir
ngspice -b lesson14_vcap_1u.cir
```

Expected:

- Reset: 0.3611 ms to 1.0 V; button low at 2.0017 ms; release at 2.1016 ms; recovery to 1.0 V at 2.4617 ms (0.3602 ms after release).
- POR: rail dips to 2.0 V at 2 ms; POR node 0.544 V and NRST 1.088 V at 2.0 ms.
- VCAP 2.2 µF: 39.55 mV droop for 100 mA/1 µs.
- VCAP 1 µF: 64.95 mV droop.

The reset bench uses `uic` and initial conditions; the POR comparator is a behavioral switch with hysteresis. The VCAP source resistance supplies part of the load, so the measured droop is less than the ideal $It/C$.

## Lesson 15

```bash
ngspice -b lesson15_sample_1k.cir
ngspice -b lesson15_sample_10k.cir
ngspice -b lesson15_sample_100k.cir
ngspice -b lesson15_kickback.cir
python3 lesson15_adc_quant.py
```

Expected:

- 1 kΩ source: 3.300000 V at 1 µs, 0 LSB error.
- 10 kΩ source: 3.299171 V, 0.829 mV, 1.03 LSB.
- 100 kΩ source: 1.865096 V, 1.435 V, 1781 LSB.
- Kickback: source minimum 3.299604 V, droop 0.396 mV, final sampling capacitor 3.299606 V.
- Quantization: 75.39 dB time-domain SNR, 12.23 ENOB, 72.45 dB FFT SNR, 11.74 ENOB from the FFT.

The ADC script writes `lesson15_adc_fft.png`. The sampling benches use a 50 Ω switch and a 12 pF sampling capacitor.

## Lesson 16

```bash
ngspice -b lesson16_bridge.cir
ngspice -b lesson16_bridge_zero.cir
ngspice -b lesson16_antialias.cir
ngspice -b lesson16_antialias_rc.cir
```

Expected:

- Bridge at $\Delta R=0.7\,\Omega$: 2.4975 mV differential, 0.4995 V at gain 200.
- Zero-strain bridge: 0 V.
- 2nd-order Butterworth: +1.01 dB at 1 kHz, −35.98 dB at 10 kHz, −47.98 dB at 20 kHz, −63.98 dB at 50 kHz.
- 1st-order RC: −3.01 dB at 1 kHz, −20.03 dB at 10 kHz, −26.00 dB at 20 kHz, −33.99 dB at 50 kHz.

The Sallen-Key filter has a passband gain of 1.586 (+4 dB), so the 1 kHz response is +1 dB, not −3 dB. The in-amp is an ideal behavioral gain block.

## Lesson 17

```bash
ngspice -b lesson17_shunt.cir
ngspice -b lesson17_shunt_mismatch.cir
ngspice -b lesson17_kelvin.cir
```

Expected:

- Shunt: 4.9879 V at 10 A, 0.5 mV at 0 A; gain 49.9.
- 1% R2 mismatch: −0.4708 V at 0 A, 4.5666 V at 10 A.
- Kelvin: 5.000 V (shunt only) versus 10.000 V (shunt plus 10 mΩ lead) at 10 A.

The op-amp is a behavioral high-gain block with a 48 V common-mode source. The mismatch bench shows that a 1% resistor gives about 74 dB CMRR, not the 100 dB needed for 1% current accuracy at 48 V.

## Lesson 18

```bash
ngspice -b lesson18_gate.cir
ngspice -b lesson18_gate_slow.cir
ngspice -b lesson18_gate_edge.cir
ngspice -b lesson18_gate_edge_slow.cir
ngspice -b lesson18_flyback_diode.cir
ngspice -b lesson18_flyback_zener.cir
```

Expected:

- Coil current at turn-off: 0.99 A.
- Diode clamp peak: 24.414 V; decay to 0.1 A in 0.922 ms.
- 60 V Zener clamp peak: 61.496 V; decay to 0.1 A in 0.1825 ms.
- Gate turn-on (drain 10–90%): 2.7 ns with 10 Ω, 25.9 ns with 100 Ω.
- Gate turn-off: 274.6 ns with 10 Ω, 181.8 ns with 100 Ω.

The gate-edge decks use a 0.1 ns step and write large data files (about 5–12 MB). The MOSFET is a Level-1 model with explicit gate capacitors; use it for timing and clamp behavior, not for SOA or thermal sign-off.

## Lesson 19

```bash
ngspice -b lesson19_i2c_4k7.cir
ngspice -b lesson19_i2c_2k2.cir
ngspice -b lesson19_i2c_2k2_400p.cir
ngspice -b lesson19_spi_noseries.cir
ngspice -b lesson19_spi_33r.cir
ngspice -b lesson19_clamp_100r.cir
ngspice -b lesson19_clamp_1k.cir
```

Expected:

- I²C 30–70% rise: 398 ns (4.7 k/100 p), 187 ns (2.2 k/100 p), 745 ns (2.2 k/400 p).
- SPI at the receiver: no series, peak 6.093 V, undershoot −2.787 V; 33 Ω series, peak 3.591 V, undershoot −0.291 V.
- Clamp: 100 Ω, pin 3.574 V, current 14.26 mA; 1 kΩ, pin 3.500 V, current 1.50 mA.

The I²C bench switches the bus low for 5 µs and then releases it; measure the rise after 5.01 µs. The SPI bench uses a 50 Ω lossless line with a 2 ns delay and a 10 pF load. The clamp bench uses a 0 V sense source for the pin current.

## Lesson 20

```bash
ngspice -b lesson20_startup_ideal.cir
ngspice -b lesson20_startup_cc.cir
ngspice -b lesson20_short.cir
ngspice -b lesson20_short_100r.cir
ngspice -b lesson20_probe_loading.cir
ngspice -b lesson20_emi_nofilter.cir
ngspice -b lesson20_emi_filter.cir
```

Expected:

- Startup, ideal: 33.4 A peak, 4.5 V at 0.030 ms.
- Startup, 1 A limit: 1.00 A peak, 4.5 V at 0.596 ms.
- Short: 131.9 mA with no series resistor, 26.4 mA with 100 Ω.
- Probe: −0.91 dB at 100 Hz, −16.10 dB at 1 MHz, −35.96 dB at 10 MHz.
- Input filter: AC rms 1.14 A → 18.2 mA; 500 kHz component 0.85 A → 23.8 mA, about 31 dB.

The startup current is measured through a 0 V sense source. Use a time-weighted mean (`np.trapz`) or a uniform resample for the switching current; a simple sample mean is biased by the non-uniform time steps around the edges.

## Reference track 21–33

These benches support `EMBEDDED_REFERENCE_21-33.md`. They use the same conventions: run from this directory, read the `.log`, and compare the data file. The models are teaching models, not vendor models.

| Bench | What it shows | Expected |
|---|---|---|
| `ref21_cmti.cir` | Barrier capacitance and common-mode current, 3 pF, 20 kV/µs | 0.5222 V differential, 52.219 mA barrier current, 130.44 V isolated-ground bounce |
| `ref21_leakage.cir` | Insulation resistance versus barrier capacitance, 1 GΩ ∥ 10 pF | 3.304 nA / 302.7 MΩ at 50 Hz; 62.84 nA / 15.91 MΩ at 1 kHz; 62.83 µA / 15.915 kΩ at 1 MHz; 628.3 µA / 1.5915 kΩ at 10 MHz |
| `ref21_leakage_10m.cir` | Lower insulation resistance, 10 MΩ ∥ 10 pF | 100.05 nA / 9.995 MΩ at 50 Hz; 118.1 nA / 8.467 MΩ at 1 kHz |
| `ref21_isolated_supply.cir` | Isolated module droop and post-regulator | Raw module 4.6303 V at 0.185 A and 4.2600 V at 0.37 A; LDO 3.29661 V and 3.29261 V; ripple 0.46 mV and 0 V |
| `ref22_deadtime.cir` | Shoot-through with no dead time | 10.77 A first edge, 67.59 A steady-state edge |
| `ref22_deadtime_300n.cir` | 300 ns dead time removes the shoot-through | 0.59 A first edge, 0.49 A steady-state edge |
| `ref24_shunt_95.cir` | Low-side shunt window at high duty | D=0.95: 2.203 µs low-side on-time, 22.639 V phase mean, 1.0 mV shunt valley |
| `ref24_shunt_10.cir` | Low-side shunt window at low duty | D=0.10: 44.703 µs low-side on-time, 2.252 V phase mean, 0.1 mV shunt valley |
| `ref29_trip.cir` | Comparator trip and RC blanking | Direct comparator: false trip at 10.005 µs from noise, real trip at 10.545 µs; 1 µs RC trip at 11.095 µs; filter noise peak 0.678 V, amplifier peak 1.5 V |
| `ref30_rs485_bias.cir` | RS-485 bias versus termination | 680 Ω: 0.4017 V with one termination, 0.2103 V with two; 390 Ω: 0.6609 V with one, 0.3555 V with two |
| `ref31_can_2term.cir` | Matched CAN termination at both ends | Far-end peak 1.162 V; 1.000 V at 80 ns |
| `ref31_can_1term.cir` | One missing CAN termination | Far-end peak 1.552 V; 1.336 V at 80 ns |

### Reference bench caveats

- `ref24_shunt_95.cir` and `ref24_shunt_10.cir` use the PWL carrier `PWL(0 0 25u 1 50u 0 75u 1 100u 0)`, not a `PULSE` sawtooth. A 25 µs/25 µs `PULSE` is a sawtooth, not a triangle; it moves the low-side window and the phase average. If you change the carrier, re-run both decks and update both the reference note and this table.
- `ref29_trip.cir` uses a 10 mΩ shunt with gain 10 as a 0.1 V/A equivalent. The reference note uses a 5 mΩ shunt with an INA240A1 gain of 20 for the same 0.1 V/A. The bench demonstrates the mechanism; it is not a vendor model.
- `ref21_leakage*.cir` are AC sweeps; `i(Cname)` can fail in AC plots, so use the series-sense convention already in the deck if you extend it.
- Batch-mode exit code 1 is normal for `.control` decks. Inspect the log and the `.txt` data, not the exit code.

## Column layouts

`wrdata` with multiple vectors writes the scale vector before each data vector. For a transient file with four vectors, the columns are:

```text
time, v(in), time, v(tvsv), time, v(gnd_tvs), time, i(Ltrace)
```

So the values are columns 1, 3, 5, and 7. For three vectors, use columns 1, 3, and 5; for two vectors, columns 1 and 3. For an AC file with one complex vector, the columns are `frequency, real, imaginary`.

ngspice 36 does not support `i(Iload)` for a current source or `i(Sswitch)` inside `wrdata`. Put a 0 V source in series with the branch and write `i(Vsense)` instead. This is used in Lessons 11, 19, and 20.

`linearize` is unreliable in these control blocks. Use a fixed short `tran` step, a separate short edge deck, or resample the data in Python. Lesson 18's gate-edge decks and Lesson 20's switching-current analysis use this approach.

## Notes

- The netlists use simplified lesson models, not vendor models. Do not mix a hand calculation from one model with a simulation from another.
- The `.log` files contain the operating-point printouts and any ngspice warnings. A warning about a singular matrix at DC is normal for an AC current-source crystal bench; if the AC sweep still produces data, the bench is valid.
- The reference values are checkpoints, not a substitute for your own run. If a number differs by a few percent, check the model, the units, and the `wrdata` column layout before blaming the circuit.
- Lesson 10's ESD source is an ideal current ramp. It demonstrates the $L\,di/dt$ scaling and the TVS loop-inductance problem; it does not certify IEC immunity.
- Lesson 11's current sign is negative when current flows into the source; use the magnitude and state the convention.
- Lesson 12's LDO is a discrete PNP with a behavioral gm error amplifier. The compensation capacitor is `C1=1n`; a larger value gives an unrealistically slow loop.
- Lesson 13's buck and boost are open-loop. The fixed duty sets the output; the closed-loop regulation is a separate design problem.
- Lesson 14's reset and POR benches use `uic` and initial conditions; the first microseconds are not a full power-on transient.
- Lesson 15's sampling benches use a 50 Ω switch and a 12 pF capacitor. The 100 kΩ case is intentionally not settled; it shows the failure, not a usable operating point.
- Lesson 16's Sallen-Key filter has a passband gain of 1.586. The 1 kHz response is +1 dB, not −3 dB.
- Lesson 17's difference amplifier uses a behavioral op-amp. The 0.5 mV offset at 0 A is a finite-gain artifact, not a vendor offset spec.
- Lesson 18's gate-edge data files are large (about 5–12 MB). Use a fixed 0.1 ns step and extract the 10–90% times in Python.
- Lesson 19's I²C rise time is 30–70%, not 10–90%. The SPI bench uses a lossless 50 Ω line with a 2 ns delay.
- Lesson 20's switching-current mean must be time-weighted. Use `np.trapz` or a uniform resample; the edge breakpoints bias a simple `mean()`.
