# Embedded Lessons 1–35 — ngspice Benches

Copyright (C) 2026 Diptopal Basu <embeddedfreedom>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.


All netlists are written for **ngspice 36** and use the lesson or reference-track models described in the text. Run from this directory so the `wrdata` files land here. `ngspice -b` writes `.txt` files only for decks with a `wrdata` line; it does not create a `.log` automatically. Redirect stdout/stderr when you want a log, for example `ngspice -b lesson01_led.cir > lesson01_led.log 2>&1`. Batch-mode exit code 1 is normal for `.control` decks; inspect the terminal output (or redirected `.log`) and the `.txt` data. Lessons 21–35 are full seven-part lessons; their benches and expected values are below, and the compact reference-track benches remain at the end.

New to ngspice? The official [Ngspice tutorials](https://ngspice.sourceforge.io/tutorials.html) and [documentation](https://ngspice.sourceforge.io/docs.html) cover control blocks, batch mode, and KiCad/Eeschema walkthroughs.

## Lesson 1

```bash
ngspice -b lesson01_led.cir
ngspice -b lesson01_divider.cir
```

Expected:

- Operating point printed by `lesson01_led.cir` (`lesson01_led_dc.txt` holds the DC sweep): LED voltage about 1.938 V, source current about −6.19 mA.
- Operating point printed by `lesson01_divider.cir` (`lesson01_divider_dc.txt` holds the DC sweep): `out ≈ 3.17393 V` with the 3.3 MΩ leakage resistor.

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
- Zero-strain bridge: 0 V (`lesson16_bridge_zero.cir` has no `wrdata`; it prints `v(l)`, `v(r)`, and `v(out)` at the operating point and produces no `.txt` data file).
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

## Lesson 21

```bash
ngspice -b lesson21_cmti_1p.cir
ngspice -b lesson21_cmti_3p.cir
ngspice -b lesson21_cmti_10p.cir
ngspice -b lesson21_cmti_3p_5k.cir
ngspice -b lesson21_cmti_3p_10k.cir
ngspice -b lesson21_leakage.cir
ngspice -b lesson21_leakage_10m.cir
ngspice -b lesson21_isolated_supply.cir
ngspice -b lesson21_isolator_1m.cir
ngspice -b lesson21_isolator_10m.cir
ngspice -b lesson21_isolator_100m.cir
ngspice -b lesson21_isolator_25m.cir
ngspice -b lesson21_flyback_ripple.cir
```

Expected:

- CMTI at 20 kV/µs, 1 / 3 / 10 pF barrier: 0.1918 / 0.5222 / 1.3335 V peak differential, 19.18 / 52.22 / 133.35 mA barrier current, and 47.62 / 130.44 / 333.34 V isolated-ground bounce. At 3 pF with 5 / 10 kV/µs edges, the differential glitch is 0.1305 / 0.2611 V.
- Barrier impedance, 1 GΩ ∥ 10 pF: 3.304 nA / 302.7 MΩ at 50 Hz, 62.84 nA / 15.91 MΩ at 1 kHz, 62.83 µA / 15.915 kΩ at 1 MHz. With 10 MΩ ∥ 10 pF: 100.05 nA / 9.995 MΩ at 50 Hz, 118.1 nA / 8.467 MΩ at 1 kHz, and the same 15.915 kΩ at 1 MHz.
- Isolated supply: raw module 4.63045 V at 0.185 A and 4.26001 V at 0.37 A; LDO output 3.29676 V and 3.29261 V. The module is loaded directly by the behavioral current source; the LDO is a behavioral model, not a power/headroom model.
- Isolator timing model: about 10.95 ns delay at 1, 10, and 100 Mbps (the 25 Mbps asymmetric-delay deck is `lesson21_isolator_25m.cir`, an additional behavioral/input-network variant).
- Switched flyback, last 20 µs: output mean 4.58875 V (min 4.57124 V, max 4.75906 V), primary mean current 0.3745 A, secondary diode mean 47.4 mA. The 1000 µF/5 Ω output is still settling at 2 ms; do not treat the spike as DC output.

The CMTI decks have three vectors, so `wrdata` columns are `time, v(rx,ig), time, i(Vsense), time, v(ig)`; use columns 0, 1, 3, 5 in Python. The leakage decks are AC sweeps with one complex vector: columns are frequency, real(current), imaginary(current).

## Lesson 22

```bash
ngspice -b lesson22_bootstrap.cir
ngspice -b lesson22_deadtime.cir
ngspice -b lesson22_deadtime_300n.cir
```

Expected:

- Bootstrap: 100 nF starts at 10 V, 100 µA quiescent current droops it to 9.90 V at 100 µs; one 20 nC gate pulse drops it to about 9.697 V; at 1.2 ms it is 8.598 V (1.4 V total droop).
- No dead time: first-edge peak 26.48 A, later LC peaks 73.72 A with 0.01 Ω ideal switches and 20 nH bus inductance. The earlier reference-note values 10.77 A / 67.59 A were sampled points; the full waveform extrema are larger.
- 300 ns dead time: first-edge peak 0.594 A, later LC peak 1.463 A; no shoot-through. Phase average at 50% duty is about 11.92 V versus 12.00 V ideal.
- The dead-time data files have four vectors (`v(phase)`, `i(Vsense)`, `v(g1)`, `v(g2)`), so current is column 3 and the gates are columns 5 and 7 in Python.

## Lesson 23

```bash
ngspice -b lesson23_hbridge_pwm.cir
ngspice -b lesson23_brake.cir
ngspice -b lesson23_coast.cir
```

Expected:

- PWM, 24 V / 1 mH / 5 Ω, 20 kHz, D=0.5, last period: current mean 2.3633 A (min 2.2114, max 2.5142 A; 0.303 A pp), average motor voltage `v(a)−v(b)` = 11.8679 V. The continuous-conduction ripple formula $V_MD(1-D)/(Lf)$ predicts 0.30 A pp.
- Brake (both low sides on, initial 2.4 A): 2.400 A at 0, 1.450 A at 100 µs, 0.876 A at 200 µs, 0.193 A at 500 µs, matching $\tau=L/(R+2R_{DS(on)})\approx198.4\,\mu$s.
- Coast (all switches off, initial 2.4 A): current reaches zero at 80.48 µs; the body diodes clamp the winding to the 24 V bus and return the inductive energy to the supply. The simplified reference-note estimate of 1.7 ms assumes a 1.4 V diode drop in series with the winding and is not the full H-bridge topology.

Column traps: PWM file has four vectors, so current `i(Vsense)` is column 5 and `v(a)`, `v(b)` are columns 1, 3; brake has three vectors, so current is column 5; coast has four vectors, so `i(Lm)` is column 7.

## Lesson 24

```bash
ngspice -b lesson24_shunt_95.cir
ngspice -b lesson24_shunt_10.cir
```

Expected:

- D=0.95: low-side gate on for 2.200 µs around the valley; phase average over 50–100 µs = 22.641 V (ideal 22.8 V; 0.159 V drop including dead time and switch/diode drops); shunt valley about 1.0 mV early in the run.
- D=0.10: low-side gate on for about 44.7 µs; phase average = 2.252 V (ideal 2.4 V; 0.148 V drop); shunt valley about 0.1 mV early in the run.
- The 100 µs run captures the first cycle; the shunt valley is an early transient value, not steady motor current. Use the gate window and phase average as robust checkpoints.

Both decks use the required PWL triangle `PWL(0 0 25u 1 50u 0 75u 1 100u 0)`, not a `PULSE` sawtooth. Data files have four vectors (`v(phase)`, `v(ls)`, `v(g2)`, `v(tri)`): `v(g2)` is column 5, `v(ls)` is column 3 in Python. Use time-weighted averaging.

## Lesson 25

```bash
ngspice -b lesson25_current_rise.cir
ngspice -b lesson25_chopper.cir
```

Expected:

- Winding current rise, 24 V / 2 mH / 1.5 Ω: crosses 1.5 A at about 131.3 µs (analytic 131.25 µs), is 4.993 A at 500 µs and 8.405 A at 1 ms; the RL model has $\tau=1.333$ ms and $I_\infty=16$ A.
- Slow-decay chopper, 30 kHz target 1.5 A: time-weighted current mean 1.496 A (min 1.479 A, max 1.514 A; 35.1 mA pp). The on-time is 3.17 µs in a 33.333 µs period (D=0.0951); $V_MD(1-D)/(Lf)$ predicts 34.4 mA pp. The rough $V_M/(Lf)=0.4$ A estimate ignores duty and is not the ripple here.

The current-rise file has two vectors, so current is column 3 in Python. The chopper file has three vectors (`v(a)`, `v(b)`, `i(Vsense)`): current is column 5, voltages are columns 1 and 3. The chopper transient saves only 7.8–8 ms, so its time column starts at 7.8 ms; use a time-weighted mean because the edge-timestep grid is nonuniform.

## Lesson 26

```bash
ngspice -b lesson26_encoder_terminated.cir
ngspice -b lesson26_encoder_open.cir
```

Expected:

- Terminated 100 Ω line: source launch 4.545 V, far-end peak 5.721 V at about 26 ns, settles to 4.545 V by 50–100 ns (mean 4.5454 V). The residual peak comes from the 10 pF receiver capacitance and the mismatched 10 Ω source.
- Unterminated (1 MΩ) line: far-end peak 10.310 V at about 26 ns, with sustained ringing swinging roughly 0.3–8.9 V in the following tens of ns (e.g., 8.90 V at 48.7 ns, 0.33 V at 37.3 ns). The open-end ideal reflection is about 9.09 V; capacitance and repeated reflections raise the simulated peak.

Both files have two vectors (`v(in)`, `v(out)`), so columns are `time, v(in), time, v(out)`; receiver voltage is column 3 in Python. The bench is a single-ended 0–5 V teaching approximation of one line, not a vendor RS-422 transceiver; use it to understand termination and reflections, not to certify a real link.

## Lesson 27

```bash
ngspice -b lesson27_hot_loop.cir
ngspice -b lesson27_hot_loop_2n.cir
ngspice -b lesson27_kelvin.cir
```

Expected:

- `lesson27_hot_loop.txt`: bus rings from 44 V to 52 V (8 V p-p) with a 20 nH bus loop on a 10 A pulsed load.
- `lesson27_hot_loop_2n.txt`: reduced 2 nH loop rings 47.6 V to 48.4 V (0.8 V p-p) — a 10× inductance reduction cuts the overshoot 10×.
- `lesson27_kelvin.txt`: Kelvin sense versus shared-path shunt sensing; the shared path reads 6.0 V at 20 A, while the true Kelvin sense across the shunt reads 2.0 V (node `n` is 0.04 V, node `p` is 0.06 V) — the shared lead resistance adds a 4.0 V error, a 3× reading.

## Lesson 28

```bash
ngspice -b lesson28_precharge.cir
ngspice -b lesson28_precharge_direct.cir
ngspice -b lesson28_brake_chopper.cir
```

Expected:

- `lesson28_precharge.txt`: 47 Ω precharge into 1000 µF charges to 47.69 V at 300 ms (final 47.9995 V after bypass); initial precharge current is about 1.02 A, and the bypass close at 300 ms draws a 2.757 A spike into the 0.11 Ω battery path.
- `lesson28_precharge_direct.txt`: no precharge (direct contactor close) hits −479.5 A inrush into 100 mΩ — never close a contactor directly across a discharged bulk cap.
- `lesson28_brake_chopper.txt`: brake chopper clamps regen at ≈54 V; bus rises from 48 V to ≈54 V under a 10 A regen load into 2 Ω.

## Lesson 29

```bash
ngspice -b lesson29_trip.cir
ngspice -b lesson29_desat.cir
```

Expected:

- `lesson29_trip.txt`: direct comparator false trips at 10.005 µs from noise, real trip at 10.545 µs; 1 µs RC filter trips at 11.095 µs; filter noise peak 0.678 V; amplifier peak 1.5 V.
- `lesson29_desat.txt`: desaturation unblanked falls 6.7375 µs; blanked and unblanked rise 26.4425 µs; filter reaches 5.9336 V at 7 µs and 6.5003 V at 26.4425 µs.

## Lesson 30

```bash
ngspice -b lesson30_rs485_bias.cir
ngspice -b lesson30_rs485_de.cir
```

Expected:

- `lesson30_rs485_bias.txt`: 680 Ω gives 0.4017 V with one termination and 0.2103 V with two; 390 Ω gives 0.6609 V with one and 0.3555 V with two.
- `lesson30_rs485_de.txt`: DE released properly holds 1.98 V steady after 88.127 µs; DE released too early collapses to 0.24 V from 83 µs; bit time 8.6806 µs at 115200 baud.

## Lesson 31

```bash
ngspice -b lesson31_can_2term.cir
ngspice -b lesson31_can_1term.cir
```

Expected:

- `lesson31_can_2term.txt`: 120 Ω at both ends — far-end peak 1.162 V at 25.35 ns, settles to 1.000 V; near-node peak 1.230 V.
- `lesson31_can_1term.txt`: far end only — far-end peak 1.552 V at 25.25 ns, settles to 1.333 V; near-node peak 1.774 V. One missing terminator raises the launch by 4/3.

## Lesson 32

```bash
ngspice -b lesson32_usb_esd.cir
ngspice -b lesson32_bob_smith.cir
```

Expected:

- `lesson32_usb_esd.txt`: 10–90% rise 276.4 ps with 0.5 pF ESD vs 726.4 ps with 10 pF ESD; interpolated crossings 279.3 ps vs 726.4 ps.
- `lesson32_bob_smith.txt`: choke+Bob Smith `v(n3)` peaks at 5.076 (+14.11 dB) near 501 kHz; plain RC `v(p2)` is monotonic: 0.9992 at 100 kHz, 0.9308 at 1 MHz, 0.2468 at 10 MHz, 0.0255 at 100 MHz. File has two complex AC vectors → six columns: `frequency, v(n3) re, v(n3) im, frequency, v(p2) re, v(p2) im`.

## Lesson 33

```bash
ngspice -b lesson33_cm_filter.cir
ngspice -b lesson33_shield_pigtail.cir
```

Expected:

- `lesson33_cm_filter.txt`: CM `v(cm2)` 0.0397 (−28.0 dB) at 100 kHz, 0.00380 (−48.4 dB) at 1 MHz, 0.000121 (−78.4 dB) at 10 MHz, 1.27×10⁻⁶ (−118.0 dB) at 100 MHz. DM `v(dm2)` 0.6666 (−3.52 dB) at 100 kHz, 0.5110 (−5.83 dB) at 10 MHz, 0.0790 (−22.0 dB) at 100 MHz. Six columns: `frequency, v(cm2) re, v(cm2) im, frequency, v(dm2) re, v(dm2) im`.
- `lesson33_shield_pigtail.txt`: 5 nH pigtail at 1 A CM: 3.14 mV at 100 kHz, 31.4 mV at 1 MHz, 0.314 V at 10 MHz, 3.14 V at 100 MHz. 50 nH is exactly 10× larger at every frequency.

## Lesson 34

```bash
ngspice -b lesson34_dc_link.cir
ngspice -b lesson34_trip_chain.cir
```

Expected:

- `lesson34_dc_link.txt`: bus ranges 47.477–48.130 V (0.652 V p-p overall); late-window (250–300 µs) mean 47.75393 V, p-p 0.5520988 V; bulk node b2 p-p only 0.0896 V. `i(Vbat)` min −10.451 A, max 2.594 A. File has three vectors: `time, v(bus), time, i(Vbat), time, v(b2)` → columns 1, 3, 5.
- `lesson34_trip_chain.txt`: amplifier max 3.0 V, filter max 3.0 V, comparator max 3.3 V, gate max 10 V, latch max 3.3125 V. Amplifier crosses 1.5 V (30 A) at 15.0 µs; filter crosses at 15.9975 µs; comparator goes high on the 16.00244 µs sample; gate falls on the 16.10244 µs sample; latch holds 3.3114 V at 50 µs after the fault clears at 42 µs. File has five vectors: `time, amp, time, filt, time, cmp, time, gate, time, latch` → columns 1, 3, 5, 7, 9.

## Lesson 35

```bash
ngspice -b lesson35_power_or.cir
ngspice -b lesson35_usb_c.cir
ngspice -b lesson35_ldo.cir
ngspice -b lesson35_oled_i2c.cir
ngspice -b lesson35_encoder_debounce.cir
```

Expected:

- `lesson35_power_or.txt`: `vout` min 3.2772002 V at 139.925 µs, max 3.3962 V at t = 0; at 100 µs 3.3772 V, 101 µs 3.3608781 V, 105 µs 3.3136504 V, 110 µs 3.2834024 V, 120 µs 3.2773975 V; 100–120 µs range 3.2773975–3.3772 V. On SWD return, 200–202 µs gives 3.2962–3.3454711 V and 373.018 mA peak SWD inrush. At 300–301 µs the USB branch reverse current is −1.61378 nA min; with both sources off at 400–401 µs the largest reverse current is −3.3962 nA min. At 450 µs `vout` decays to 3.2962218 V. File has five vectors: `time, vout, time, vusb, time, vswd, time, i(Vsen_u), time, i(Vsen_w)` → columns 1, 3, 5, 7, 9. Behavioral ideal-diode model with 40 mΩ switches, not a vendor TPS2116 model.
- `lesson35_usb_c.txt`: CC1 final 0.417348609 V, CC2 0 V; CC1 10–90% rise 102.614 ns. Good 1.5 kΩ D+ final 2.99602372 V, 10–90% fall 168.470 ns, 30–70% fall 64.956 ns. Bad 10 kΩ D+ final 1.97831195 V, 10–90% fall 732.654 ns, 30–70% fall 282.522 ns. Both D+ nodes are near 3.3 V before host attach at 10 µs. File has four vectors: `time, v(cc1), time, v(cc2), time, v(dpc_good), time, v(dpc_bad)` → columns 1, 3, 5, 7.
- `lesson35_ldo.txt`: baseline `v(out)` 3.31677383 V; minimum 3.29573663 V at 203.3 µs (21.0372 mV droop); maximum 3.33817228 V at 704.1 µs (21.39845 mV overshoot); settled back to baseline by about 800 µs. `v(vin)` baseline 4.98982457 V, minimum 4.9218215 V at 211.3 µs, steady 120 mA 4.93906872 V. Output mean 450–700 µs 3.31599979 V. `i(Vvbus)` min −156.357 mA, max −0.17617 mA; baseline −20.35086 mA, steady 120 mA −121.86239 mA. File has four vectors: `time, v(out), time, v(vin), time, v(vbus), time, i(Vvbus)` → columns 1, 3, 5, 7. Behavioral Lesson 12 PNP LDO, not an AP2112K model.
- `lesson35_oled_i2c.txt`: 2.2 kΩ branch 30–70% rise 186.405 ns, 10–90% 483.387 ns, 70–30% fall 1.732 ns (70–30% of 3.3 V; 1.691 ns with actual endpoints). 4.7 kΩ branch 30–70% rise 398.228 ns, 10–90% 1032.691 ns, 70–30% fall 1.720 ns (1.701 ns with actual endpoints). File has two vectors: `time, v(fast), time, v(slow)` → columns 1, 3.
- `lesson35_encoder_debounce.txt`: raw 10 crossings at 1.00222, 1.20328, 1.40222, 1.60327, 1.80222, 5.00328, 5.20222, 5.40327, 5.60222, 5.80327 ms; 10 nF encoder 10 crossings at 1.00223, 1.26327, 1.40222, 1.66326, 1.80222, 5.06327, 5.20222, 5.46326, 5.60222, 5.86326 ms, bounce peak 2.851 V, 10–90% 0.219729 ms; 100 nF button 2 crossings at 1.00231 and 6.4087 ms, bounce peak 0.597 V, 10–90% 2.197291 ms. Raw/encoder minima −0.0047 / −0.2456 V are grid/ideal-switch artifacts. File has three vectors: `time, v(raw), time, v(enc), time, v(btn)` → columns 1, 3, 5.

## Reference track 21–33

These benches support `../lessons/EMBEDDED_REFERENCE_21-33.md` (notes for 21–26 and 29–31). They use the same conventions: run from this directory, inspect the operating-point printout or a redirected `.log`, and compare the data file. The models are teaching models, not vendor models.

| Bench | What it shows | Expected |
|---|---|---|
| `ref21_cmti.cir` | Barrier capacitance and common-mode current, 3 pF, 20 kV/µs | 0.5222 V differential, 52.219 mA barrier current, 130.44 V isolated-ground bounce |
| `ref21_leakage.cir` | Insulation resistance versus barrier capacitance, 1 GΩ ∥ 10 pF | 3.304 nA / 302.7 MΩ at 50 Hz; 62.84 nA / 15.91 MΩ at 1 kHz; 62.83 µA / 15.915 kΩ at 1 MHz; 628.3 µA / 1.5915 kΩ at 10 MHz |
| `ref21_leakage_10m.cir` | Lower insulation resistance, 10 MΩ ∥ 10 pF | 100.05 nA / 9.995 MΩ at 50 Hz; 118.1 nA / 8.467 MΩ at 1 kHz |
| `ref21_isolated_supply.cir` | Isolated module droop and post-regulator | Raw module 4.6303 V at 0.185 A and 4.2600 V at 0.37 A; LDO 3.29661 V and 3.29261 V; ripple 0.46 mV and 0 V |
| `ref22_deadtime.cir` | Shoot-through with no dead time | 26.48 A first-edge peak, 73.72 A later peak (full waveform extrema; earlier 10.77/67.59 A were sampled points) |
| `ref22_deadtime_300n.cir` | 300 ns dead time removes the shoot-through | 0.594 A first edge, 1.463 A later LC peak |
| `ref24_shunt_95.cir` | Low-side shunt window at high duty | D=0.95: 2.200 µs low-side on-time, 22.641 V phase mean, 1.0 mV shunt valley |
| `ref24_shunt_10.cir` | Low-side shunt window at low duty | D=0.10: 44.7 µs low-side on-time, 2.252 V phase mean, 0.1 mV shunt valley |
| `ref29_trip.cir` | Comparator trip and RC blanking | Direct comparator: false trip at 10.005 µs from noise, real trip at 10.545 µs; 1 µs RC trip at 11.095 µs; filter noise peak 0.678 V, amplifier peak 1.5 V |
| `ref30_rs485_bias.cir` | RS-485 bias versus termination | 680 Ω: 0.4017 V with one termination, 0.2103 V with two; 390 Ω: 0.6609 V with one, 0.3555 V with two |
| `ref31_can_2term.cir` | Matched CAN termination at both ends | Far-end peak 1.162 V; 1.000 V at 80 ns |
| `ref31_can_1term.cir` | One missing CAN termination | Far-end peak 1.552 V; 1.336 V at 80 ns |

### Reference bench caveats

- `ref22_deadtime.cir` and `lesson22_deadtime.cir` are identical except for the `wrdata` output filename; rerunning on current ngspice 36 gives the full-waveform extrema above. The older 10.77 / 67.59 A numbers came from a different sampling/window, not a different circuit. The reference note's simplified all-off coast estimate (1.4 V diode drop, ~1.7 ms) also conflicts with the full H-bridge bench in Lesson 23: body diodes clamp the winding to the 24 V bus and current reaches zero at 80.48 µs. Lesson 23 documents the corrected physics.
- `ref24_shunt_95.cir` and `ref24_shunt_10.cir` use the PWL carrier `PWL(0 0 25u 1 50u 0 75u 1 100u 0)`, not a `PULSE` sawtooth. A 25 µs/25 µs `PULSE` is a sawtooth, not a triangle; it moves the low-side window and the phase average. If you change the carrier, re-run both decks and update both the reference note and this table. They match the lesson24 decks except for the `wrdata` filename.
- `ref29_trip.cir` uses a 10 mΩ shunt with gain 10 as a 0.1 V/A equivalent. The reference note uses a 5 mΩ shunt with an INA240A1 gain of 20 for the same 0.1 V/A. The bench demonstrates the mechanism; it is not a vendor model.
- `ref21_leakage*.cir` are AC sweeps; `i(Cname)` can fail in AC plots, so use the series-sense convention already in the deck if you extend it.
- Batch-mode exit code 1 is normal for `.control` decks. Inspect the terminal output (or redirected `.log`) and the `.txt` data, not the exit code.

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
- The operating-point printouts and any ngspice warnings go to stdout/stderr; redirect them to a `.log` file if you want to keep them. A warning about a singular matrix at DC is normal for an AC current-source crystal bench; if the AC sweep still produces data, the bench is valid.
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
- Lesson 35's five benches are behavioral teaching models: an ideal-diode OR with 40 mΩ switches (not a TPS2116 vendor model), an ideal USB-C source/branch, the Lesson 12 PNP LDO (not an AP2112K), ideal open-drain I²C drivers, and an ideal bounce switch. Use them for scale and failure modes, then measure the real parts. Batch-mode exit code 1 is normal for `.control` decks; inspect the terminal output (or redirected `.log`) and the `.txt` data.
