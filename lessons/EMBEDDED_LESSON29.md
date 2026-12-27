# Embedded Lesson 29 — Comparator Overcurrent, Desaturation, and Trip Logic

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


**Reference:** current-sense amplifier datasheets (INA240, INA281, gain suffixes, PWM rejection, common-mode range, settling); comparator datasheets (TLV3201, TLV3501, propagation delay, input common-mode range, output type, hysteresis); latch datasheets (74HC74, 74LVC74, SR latch behavior, setup/hold, power-on state); isolated gate-driver datasheets with DESAT/OCP (for example 1ED020I12-F2, ISO5852S, UCC21750: blanking current, DESAT threshold, soft turn-off, fault output); Lesson 7 on comparators; Lesson 17 on shunts; Lesson 22 on gate drive; Lesson 27 on Kelvin routing; Lesson 28 on precharge and contactor sequencing.

**Why this lesson:** a current-sense amplifier produces a clean voltage that firmware can sample, but firmware cannot protect a power stage. An interrupt, an ADC conversion, a loop iteration, or a stalled RTOS task can take microseconds; at 100 A/µs a 2 µs delay is another 200 A. The protection path therefore has to be **hardware**: shunt → amplifier → filter/blanking → comparator → latch → gate-driver enable/shutdown, with the MCU only reading the fault, logging it, and deciding when a controlled reset is safe. A desaturation detector does the same job for a shorted switch whose collector/drain voltage stays high while the gate is on. This lesson derives the thresholds, blanking time, response budget, and latch behavior, then checks why a 200 ns switching spike must not trip the drive while a real overcurrent must.

---

## 1. Concept

### 1.1 The hardware trip chain

```text
  low-side shunt (Kelvin)
        │
        ▼
  current-sense amplifier (INA240 / INA281)
        │  analog current signal, gain 20 / 50 / 100 / 200
        ▼
  RC filter / blanking  → comparator (TLV3201) → latch (74HC74 or SR) → gate-driver EN/FAULT
        │                       │                      │
        │                    threshold              firmware reads latch
        │                    divider/Vref           and clears only under safe conditions
        ▼
  ADC (for control)      ← the same signal, sampled at a safe PWM instant

  separate path for a shorted switch:
  collector/drain ── HV diode ── DESAT pin ── RC blanking ── comparator ── same latch
```

The firmware-visible contract is a set of **hardware** guarantees:

- The trip threshold is set by resistors/reference to a defined current, not by software timing.
- The comparator and latch drive the gate driver to its off state without waiting for the MCU.
- The fault is **latched** so that a transient does not produce repeated retry pulses into a fault.
- The latch power-on state is safe (gate driver disabled).
- The MCU can read, log, and clear the latch only after it has verified that the fault source is gone and the current has decayed.
- The total response time from overcurrent to gate-off is measured and budgeted.

### 1.2 Two different fault sensors

**Shunt overcurrent** measures the load/phase current. With a 5 mΩ shunt and an INA240A1 gain of 20 V/V, the scaling is

$$V_{amp}=I\,R_{sh}\,G=I(0.005)(20)=0.1I\ \text{V/A}.$$

The bench uses a 10 mΩ shunt and a gain of 10 V/V, which has exactly the same 0.1 V/A scaling and lets the same threshold arithmetic apply. A 10 A trip corresponds to 1.0 V at the comparator. The shunt is in the low-side source return, so the amplifier sees the full phase current while the low-side switch is on and sees zero while the low-side switch is off (unless it is a bidirectional/in-line arrangement). The ADC and the comparator can share the amplified signal, but the comparator needs its own fast path and its own decoupling.

**Desaturation (DESAT)** measures whether the switch is actually saturated when it is commanded on. A MOSFET or IGBT that is on should have a small $V_{DS(on)}$ or $V_{CE(sat)}$—perhaps 1.5–3 V at rated current. If a short circuit or a failed gate drive keeps the collector at the bus voltage, the device is simultaneously carrying high current and high voltage and will fail within microseconds. A high-voltage diode from the collector/drain to the gate driver's DESAT pin, a blanking capacitor, and a comparator detect that condition. The blanking must ignore the normal turn-on transient while the collector voltage falls, and must ignore the off state completely. A DESAT detector is not a substitute for the shunt comparator: it sees a shorted switch, while the shunt sees an overload or a motor fault. Use both where the safety case requires it.

### 1.3 Why direct comparison false-trips on switching noise

A PWM edge couples into the shunt, amplifier input, and supply. The amplifier's output contains a short spike at every commutation, perhaps 0.5–1.5 V for a few hundred nanoseconds. A fast comparator with a 1.0 V threshold sees that spike and trips even though the motor current is normal.

The RC low-pass between the amplifier and comparator spreads the spike. With $R_f=1$ kΩ and $C_f=1$ nF,

$$\tau=R_fC_f=1\ \mu\text{s}.$$

A 200 ns spike of 0.7 V above the baseline only charges the capacitor to

$$\Delta V=0.7\left(1-e^{-0.2}\right)=0.7(0.1813)=0.127\ \text{V},$$

so a 0.5 V baseline (5 A) rises to about 0.63 V before the spike's falling edge; the bench's 50 ns ramp-down adds a little more, giving a peak of 0.678 V. That is well below 1.0 V. The real fault step of 1.0 V (from 0.5 V to 1.5 V for 15 A) crosses the threshold after roughly 0.5 µs, because the capacitor starts from the residual spike charge and must reach 1.0 V. The bench trips at 11.095 µs for a fault that reaches 15 A at 10.6 µs.

There is a trade-off. A longer RC filter rejects more noise but adds delay to the real fault. A shorter filter responds faster but false-trips. The comparator can also use hysteresis, but hysteresis cannot fix a spike much larger than the threshold; it only prevents chatter around the threshold. The final choice must be verified with the real PWM waveform, not only a DC bench supply.

### 1.4 Desaturation detection and blanking

In a real gate driver the DESAT pin is held low while the switch is off, then released when the gate is commanded on. A small internal current source charges an external blanking capacitor; while the switch turns on and $V_{CE}$ falls, a high-voltage diode pulls the pin down and prevents a trip. After the blanking interval, if the collector is still high, the pin crosses the DESAT threshold and the driver reports a fault and performs a controlled (soft) turn-off.

The lesson bench models the collector waveform directly:

- Off state: collector at 12 V.
- Gate on at 5 µs; collector falls to 1.5 V by 5.2 µs.
- Fault at 25 µs: collector rises back to 12 V by 25.05 µs.
- $R_f=10$ kΩ, $C_f=220$ pF gives $\tau=2.2\ \mu$s; comparator threshold is 6.5 V.
- The unblanked comparator is high from the off state and falls at 6.74 µs when the filter decays below 6.5 V; it rises again at 26.44 µs after the fault.
- The blanking mask ignores the first 2 µs after gate turn-on, so the comparator does not false-trip during the turn-on transient; it sees only the real fault at 26.44 µs.

The blanking interval must be longer than the worst-case turn-on delay plus the collector fall time plus margin—and shorter than the device's short-circuit withstand time. A 2 µs blanking on a 1 µs short-circuit rise lets the current overshoot the threshold; the switch SOA and the driver's specified DESAT timing determine what is acceptable. Do not copy a blanking capacitor from a reference design without checking the actual switch, gate resistor, and bus voltage.

### 1.5 Latch, fault reporting, and clear

A comparator output is not a latch. The fault can disappear before firmware reads it; the gate driver could re-enable and retry into a persistent short. Use an **SR latch** or a **D flip-flop** clocked by the comparator and cleared only by firmware. The latch output should:

- drive the gate-driver enable/shutdown pin directly (hardware path), and
- drive an MCU GPIO or fault input for logging and state-machine control.

Check the latch's power-on state. Many flip-flops power up in an arbitrary state; use a reset circuit or a latch with a defined reset, and hold the gate driver disabled until firmware has verified the safe state. The clear sequence must be: disable PWM, wait for current to reach zero, check the fault source is gone, clear the latch, then restart at low duty. A blind auto-retry loop turns a protection circuit into a pulse-width-limited short circuit. If a retry policy is required, bound the retries, wait a defined cool-down, and report a persistent fault.

### 1.6 Threshold error budget

The comparator threshold is not just a resistor ratio. For a shunt trip:

$$I_{trip}=\frac{V_{th}}{R_{sh}G}.$$

Sources of error include:

| Source | Typical contribution | How to reduce |
|---|---|---|
| Shunt tolerance | 0.5–5% initial; TCR adds more | Use a low-TCR shunt, Kelvin routing, and calibration |
| Shunt self-heating | Resistance rise at rated current | Check power rating and temperature; measure hot |
| Amplifier gain error | 0.5–2% | Use a specified-gain part; calibrate the channel |
| Amplifier offset | Millivolts, referred to input | Zero/calibrate; keep the shunt voltage well above offset |
| Comparator offset and hysteresis | A few millivolts | Choose a comparator with adequate offset; add hysteresis if noise |
| Reference/divider tolerance | 0.1–1% | Use a precision reference/divider; include temperature drift |
| Amplifier bandwidth/settling | Delay; pulse distortion | Check settling for the real shunt waveform and PWM rejection |
| Layout/Kelvin error | Can dominate if not four-wire | Kelvin sense and tight differential routing |

For a 5 mΩ shunt, 0.1 V/A scaling, and a 1.0 V threshold, a 10% shunt error is 1 A at 10 A. A 5 mV comparator/amplifier offset is 50 mA; a 1% shunt plus 1% gain plus 1% reference is about 3% RMS or 0.3 A—assuming no Kelvin/layout error. If the threshold is used for protection rather than precision measurement, leave margin for the worst-case high trip current and check that the switch SOA is still safe at the maximum trip current.

### 1.7 Software-visible behavior and testing

Firmware should see:

- **Fault latch input** (level): read it at startup and in the control loop; a latched fault disables PWM and the gate driver enable.
- **Gate-driver fault/ready** (level): UVLO, DESAT, and driver OCP are separate from the shunt comparator; do not collapse them into one flag without logging which one fired.
- **Fault counters and snapshots:** record bus voltage, phase currents, PWM state, temperature, and the time of the trip. A trip without context cannot be debugged.
- **Clear/restart policy:** require an explicit command or a qualified automatic sequence with a current-zero check; clear only after the hardware fault line is inactive.
- **Test mode:** a controlled fault-injection input or test point lets you verify the comparator and latch without shorting the power stage.

The protection must be tested on the bench with a real current pulse and a real gate-off measurement. A simulation of an ideal comparator does not prove the comparator's propagation delay, input common-mode behavior, or the gate driver's response.

---

## 2. Hand derivation

### 2.1 Shunt scaling and threshold

For the reference design, $R_{sh}=5$ mΩ and $G=20$:

$$V_{amp}(I)=0.005\times20\times I=0.1I.$$

At 10 A, $V_{amp}=1.0$ V; at 15 A, 1.5 V; at 50 A, 5 V (which may exceed the amplifier/comparator supply—plan for saturation and input protection). The bench's 10 mΩ × 10 V/V is equivalent:

$$V_{amp}=0.010\times10\times I=0.1I.$$

With a 1.0 V threshold, the nominal trip is 10 A. At 15 A the amplifier output is 1.5 V, 50% above threshold.

### 2.2 RC filter response to a spike and a step

For a first-order RC with time constant $\tau=RC$, the response to a step of amplitude $\Delta V$ is

$$\Delta v(t)=\Delta V\left(1-e^{-t/\tau}\right).$$

A 0.7 V step (the noise spike from 5 A to 12 A is 0.5 V → 1.2 V) held for 200 ns with $\tau=1\,\mu$s gives 0.127 V, so the filter output from a 0.5 V baseline is about 0.627 V before the falling ramp; the bench's full PWL yields 0.678 V. The comparator threshold of 1.0 V is not crossed.

For a real fault, the amplifier rises from 0.5 V at 10.5 µs to 1.5 V at 10.6 µs (a 10 A increase in 100 ns, or 100 A/µs). The filter starts near 0.645 V after the earlier spike has partly decayed. Solving for the crossing of 1.0 V toward a 1.5 V final value:

$$1.0=1.5-(1.5-0.645)e^{-t/1\,\mu\text{s}},$$

$$e^{-t/\tau}=\frac{0.5}{0.855}=0.585,\qquad t\approx0.54\ \mu\text{s}.$$

The bench trips at 11.095 µs, about 0.495 µs after the fault reaches 15 A (and about 0.55 µs after the fault begins). The filter saved the false trip at the cost of roughly 0.5 µs of response delay in this example.

### 2.3 Response-time budget and current overshoot

The total trip response is

$$t_{resp}=t_{amp}+t_{RC}+t_{cmp}+t_{latch}+t_{drv}+t_{FET}.$$

A representative budget: amplifier settling 100 ns, RC filter 500 ns, comparator 40 ns, latch/driver 100 ns, FET turn-off 100 ns—about 0.84 µs. With a fault slope of 100 A/µs, the current rises another 84 A before the gate is fully off. If the switch's SOA cannot survive that, reduce the filter delay, increase the current-sense bandwidth, use a faster gate turn-off, or use a desaturation detector that responds independently of the shunt filter. The comparator cannot make the current disappear; it can only start the turn-off sooner.

### 2.4 Desaturation RC and blanking

With $R_f=10$ kΩ and $C_f=220$ pF:

$$\tau=R_fC_f=10^4\times220\times10^{-12}=2.2\ \mu\text{s}.$$

At gate turn-on, the filter starts at 12 V and decays toward 1.5 V. The unblanked threshold crossing of 6.5 V is approximately

$$6.5=1.5+(12-1.5)e^{-t/2.2\,\mu\text{s}}
\Rightarrow e^{-t/\tau}=5/10.5=0.476
\Rightarrow t=2.2\ln(2.1)=1.63\ \mu\text{s}.$$

The bench's collector fall and PWL shape put the crossing at 6.738 µs, about 1.74 µs after gate turn-on at 5 µs. A 2 µs blanking mask (active from 5 to 7 µs) covers this transient; at 7 µs the filter is 5.93 V, below threshold, so the comparator does not trip. When the fault raises the collector to 12 V at 25 µs, the filter charges from near 1.5 V toward 12 V and crosses 6.5 V at 26.44 µs, about 1.39 µs after the fault ramp starts. The blanked comparator therefore sees the fault at 26.44 µs; the unblanked one had already been high before turn-on and had a false falling edge at 6.74 µs.

If the switch remains on into the fault, it must survive the DESAT filtering plus propagation delay plus soft turn-off. A 2.2 µs RC filter plus 1–2 µs driver propagation is a long time for a SiC MOSFET or a low-inductance short; use the gate driver's specified DESAT timing, choose the blanking capacitor from the actual turn-on transient, and verify the short-circuit withstand with a proper test fixture.

### 2.5 Latch timing

A 74HC74 at 5 V needs setup/hold and clock width in the tens of nanoseconds; a 40 ns comparator pulse may be marginal. A faster logic family (74LVC, 74AUP) or a comparator with a pulse-stretching RC at the latch input may be needed. The latch clear must not race with the comparator; use a reset that dominates or ensure the comparator output is inactive before clearing. The latch's output must also have a defined state during MCU reset/boot, with a pull-up or pull-down that disables the gate driver.

### 2.6 Example numerical checks

- **Noise spike:** 0.7 V step for 200 ns into 1 µs RC → 127 mV added to 0.5 V baseline, peak below 1.0 V; bench 0.678 V.
- **Real fault:** 10 A/100 ns ramp; threshold crossing after roughly 0.55 µs; bench direct trip at 10.545 µs, filtered at 11.095 µs.
- **DESAT off-state:** filter starts 12 V and decays; threshold 6.5 V crossed at 6.74 µs without blanking; blanking mask suppresses it until 7 µs.
- **DESAT fault:** filter rises from 1.5 V toward 12 V; threshold crossed at 26.44 µs (about 1.4 µs after fault).
- **Threshold error:** 1% shunt + 1% gain + 1% reference ≈3% RMS; add comparator/amp offset and layout errors, then verify at temperature.

---

## 3. Worked numerical example

**Example 29.1 — 48 V, 10 A motor drive with a 5 mΩ shunt, INA240A1 (20 V/V), TLV3201 comparator, 1 kΩ/1 nF filter, and a 74HC74 latch.** The comparator threshold is 1.0 V; the PWM edge produces a 12 A, 200 ns noise spike; a real overcurrent reaches 15 A in 100 ns.

1. **Scaling:** $V_{amp}=20\times0.005\times I=0.1I$. A 10 A trip is 1.0 V; 15 A is 1.5 V. The bench's 10 mΩ × 10 V/V gives the same scaling.
2. **Filter:** 1 kΩ × 1 nF = 1 µs. The 200 ns spike is attenuated to about 0.127 V above the 0.5 V baseline; the bench peaks at 0.678 V and does not reach 1.0 V. The real 15 A step crosses 1.0 V at 11.095 µs, about 0.5 µs after the fault; direct comparison false-trips at 10.005 µs and real-trips at 10.545 µs.
3. **Response budget:** 0.5 µs filter + 40 ns comparator + 100 ns latch/driver + 100 ns FET ≈0.74 µs; at 100 A/µs, 74 A additional current. The MOSFET SOA and the external fuse/contactor must tolerate that; a faster path or lower-inductance fault loop may be required.
4. **DESAT:** 10 kΩ × 220 pF = 2.2 µs; 6.5 V threshold. Off-state false crossing at 6.74 µs; 2 µs blanking suppresses it. Fault at 25 µs crosses at 26.44 µs. The blanking must be > turn-on transient and < switch short-circuit withstand.
5. **Latch:** the comparator must set the latch reliably; if the comparator pulse is shorter than the latch's setup/clock requirement, add a pulse stretcher or use a faster latch. The latch drives the gate-driver enable/shutdown directly; firmware reads it and clears it only after current is zero and the cause is removed.
6. **Error budget:** 1% shunt, 1% gain, 1% reference → about 3% RMS threshold error, or 0.3 A at 10 A; 5 mV offset at 0.1 V/A is 50 mA; Kelvin/layout error can be much larger if the shunt sense is not four-wire. Check the hot shunt and minimum/maximum trip current.
7. **Bring-up:** inject a known current through the shunt and measure $V_{amp}$, threshold, comparator, latch, and gate-off on one screen. Test the blanking with the real PWM edge; test a real overcurrent with a current-limited fixture; verify the latch power-on state and clear sequence; never rely on software timing for protection.

---

## 4. Circuit

### 4.1 Overcurrent trip: direct versus 1 µs RC blanking

**Netlist (`../embedded_sim/lesson29_trip.cir`):**

```ngspice
* Lesson 29: overcurrent trip, direct versus 1 us blanking
* 10 m ohm shunt, gain 10, threshold 1.0 V (= 10 A)
* 12 A / 200 ns noise spike at 10.05 us; real 15 A step at 10.6 us
Isc 0 s PWL(0 0 1u 0 1.01u 5 9.9u 5 10.05u 12 10.25u 12 10.3u 5 10.5u 5 10.6u 15 12u 15 12.1u 0 15u 0)
Rsh s 0 10m
Eamp amp 0 s 0 10
Rf amp filt 1k
Cf filt 0 1n
Bcmp cmp 0 V = 3.3*u(v(filt)-1.0)
Bcmp2 cmp2 0 V = 3.3*u(v(amp)-1.0)
.control
tran 10n 15u
setplot tran1
wrdata lesson29_trip.txt v(amp) v(filt) v(cmp) v(cmp2)
.endc
.end
```

![Schematic — Lesson 29: overcurrent trip, direct versus 1 µs blanking](../figures/lesson-29-overcurrent-trip-direct-versus-1-us-blanking.png)

![Waveform — Lesson 29: overcurrent trip, direct versus 1 µs blanking](../graphs/lesson29_trip.png)

The current source `Isc` produces the shunt current waveform: 5 A baseline, a spike to 12 A during 9.9–10.3 µs (with 150 ns rise and 50 ns fall), and a real fault to 15 A during 10.5–12.1 µs (100 ns rise). `Eamp` is the 10 V/V equivalent amplifier; `Bcmp2` compares the unfiltered amplifier output directly, and `Bcmp` compares the RC-filtered output. Both comparator outputs are 0/3.3 V behavioral levels. The file has four vectors, so in Python the columns are `t, amp, t, filt, t, cmp, t, cmp2` (data columns 1, 3, 5, 7). The direct comparator false-trips on the spike at 10.005 µs; the filtered comparator trips only on the real fault at 11.095 µs.

### 4.2 Desaturation: 2.2 µs RC and 2 µs blanking

**Netlist (`../embedded_sim/lesson29_desat.cir`):**

```ngspice
* Lesson 29: desaturation detection, 2.2 us RC filter, 2 us blanking mask
* Collector model: off-state 12 V, on-state 1.5 V after 200 ns, fault at 25 us
Vce c 0 PWL(0 12 5u 12 5.2u 1.5 24.99u 1.5 25.05u 12 60u 12)
Vgate gate 0 PULSE(0 15 5u 50n 50n 40u 100u)
Rf c flt 10k
Cf flt 0 220p
* RC filter: tau = 2.2 us
* No blanking: comparator fights the off-state collector voltage.
Bcmp_nb cmpnb 0 V = 3.3*u(v(flt)-6.5)
* Blanking mask: ignore the first 2 us after gate turn-on (5 to 7 us).
Bcmp_blk cmpblk 0 V = 3.3*u(v(flt)-6.5)*u(time-7u)
.control
tran 5n 40u
setplot tran1
wrdata lesson29_desat.txt v(flt) v(cmpnb) v(cmpblk) v(gate)
.endc
.end
```

![Schematic — Lesson 29: desaturation detection, 2.2 µs RC filter, 2 µs blanking mask](../figures/lesson-29-desaturation-detection-2-2-us-rc-filter-2-us-blank.png)

![Waveform — Lesson 29: desaturation detection, 2.2 µs RC filter, 2 µs blanking mask](../graphs/lesson29_desat.png)

The collector source models a switch that is off at 12 V, turns on at 5 µs and falls to 1.5 V by 5.2 µs, and faults at 25 µs by rising back to 12 V. The RC filter is 10 kΩ × 220 pF = 2.2 µs. Without blanking (`cmpnb`), the comparator is already high before the gate turns on and falls at 6.738 µs; with blanking (`cmpblk`), the mask keeps it low until 7 µs, by which time the filter is 5.934 V, below the 6.5 V threshold. After the fault at 25 µs, both comparators rise at 26.4425 µs. The file has four vectors (`t, flt, t, cmpnb, t, cmpblk, t, gate`); gate is column 7, comparator outputs columns 3 and 5. The blanking mask is a behavioral approximation; a real gate driver blanks relative to the gate command edge and uses a current source and diode, and its fault flag also forces a soft turn-off.

### 4.3 Physical trip-chain topology

```text
  Power stage (Kelvin shunt)            Control/driver side
  ┌─────────────────────┐               ┌──────────────────────────────┐
  │ Q_LS source ── shunt│               │ INA240/INA281 ── RC ── comp  │
  │   shunt pads ───────┼─ diff pair ──►│   │                    │     │
  │   (four-wire)       │               │   └─ ADC             latch ──┼─► gate driver EN/FAULT
  │                     │               │                        │     │       │
  │ collector/drain ────┼─ HV diode ───►│ DESAT pin ── blanking ─┤     │       ▼
  │                     │               │                              │   half-bridge
  └─────────────────────┘               │ MCU GPIO ◄── latch/fault    │
                                        └──────────────────────────────┘
```

- **Kelvin shunt pair** from the shunt's inner pads to the amplifier; keep it away from the gate-drive and phase-node copper.
- **Comparator decoupling and reference**: decouple the comparator supply at the pin; keep the threshold divider/reference close and quiet; add a small RC input filter and, if needed, hysteresis.
- **Latch and gate driver**: place the latch close to the driver's enable/shutdown pin; route the fault output to the MCU with a series resistor and ESD protection if it crosses a connector. Check the driver's enable polarity and whether it has an internal fault latch. Some drivers latch DESAT internally and need only an MCU reset; others require an external latch.
- **DESAT components**: high-voltage diode (rated above the bus plus margin), series resistor and blanking capacitor at the driver's DESAT pin, and a short connection to the switch collector/drain. Keep the high-voltage node away from logic; observe creepage.
- **Test points**: amplifier output, filtered node, comparator output, latch output, gate-driver fault, gate, and shunt pads. A protection chain that cannot be probed is hard to debug.

### 4.4 Bring-up and verification checklist

1. Power off: verify shunt value/pads, amplifier gain suffix, comparator threshold divider, latch reset state, and gate-driver enable polarity.
2. Apply a known DC current through the shunt (current source or supply with load) and measure amplifier output against the expected 0.1 V/A; check both polarities and zero current.
3. Sweep the comparator threshold and measure the actual trip current and hysteresis; compare with the calculated value and error budget.
4. Apply a short current pulse with known di/dt and observe amplifier, filtered node, comparator, latch, and gate on one screen. Measure total response time to gate-off.
5. Inject the PWM switching edge at rated bus voltage and verify that the filter/blanking does not false-trip; increase dv/dt or load to the worst case.
6. Test the latch: trip, remove the fault, verify the latch remains set; clear only after current is zero; test power-on/power-down and MCU reset states.
7. For DESAT: verify blanking during turn-on, false-trip immunity at minimum and maximum bus voltage, and trip response into a short-circuit test fixture (with proper safety and current limiting).
8. Check fault reporting: the MCU logs the cause, disables PWM, and requires an explicit safe reset; verify no automatic retry into a persistent fault.
9. Check the comparator common-mode range, amplifier saturation/recovery, and gate-driver UVLO behavior at the actual bus voltage and temperature.
10. Record thresholds, response times, and test conditions in the bring-up log; re-run after any shunt, amplifier, filter, gate resistor, or layout change.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson29_trip.cir
ngspice -b lesson29_desat.cir
```

Analyze the trip and desaturation waveforms:

```python
import numpy as np

d = np.loadtxt("lesson29_trip.txt")
t, amp, filt, cmp, cmp2 = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7]
print("trip file columns", d.shape)
print("noise filter peak", filt[(t >= 10.04e-6) & (t <= 10.4e-6)].max())
print("amp max", amp.max())
for name, v, th in (("amp", amp, 1.0), ("filt", filt, 1.0), ("direct", cmp2, 1.5), ("filtered", cmp, 1.5)):
    rise = np.where((v[:-1] <= th) & (v[1:] > th))[0]
    fall = np.where((v[:-1] >= th) & (v[1:] < th))[0]
    print(name, "rise us", t[rise] * 1e6, "fall us", t[fall] * 1e6)

d = np.loadtxt("lesson29_desat.txt")
t, flt, cmpnb, cmpblk, gate = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7]
for name, v in (("no blanking", cmpnb), ("blanked", cmpblk)):
    hi = v > 1.5
    edges = np.where(hi[1:] != hi[:-1])[0] + 1
    print(name, "edges", [(round(t[i] * 1e6, 3), int(hi[i])) for i in edges])
for tc in (6.0, 6.738, 7.0, 25.05, 26.4425, 27.0, 30.0):
    k = np.argmin(abs(t - tc * 1e-6))
    print(tc, "us flt", round(flt[k], 4), "cmpnb", int(cmpnb[k] > 1.5), "cmpblk", int(cmpblk[k] > 1.5))
```

Compute the design numbers:

```python
import math
print("reference V/A", 0.005 * 20, "10 A", 0.1 * 10)
print("RC tau us", 1e3 * 1e-9 * 1e6)
print("noise inc 200 ns", 0.7 * (1 - math.exp(-0.2)))
print("desat tau us", 1e4 * 220e-12 * 1e6)
print("desat fall ideal us", 2.2 * math.log((12 - 1.5) / (6.5 - 1.5)))
print("desat rise ideal us", 2.2 * math.log((12 - 1.5) / (12 - 6.5)))
```

The trip file has four vectors: `time, v(amp), time, v(filt), time, v(cmp), time, v(cmp2)`. Use columns 1, 3, 5, 7 for data. The desat file likewise has `time, v(flt), time, v(cmpnb), time, v(cmpblk), time, v(gate)`.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Reference shunt scaling, 5 mΩ × 20 V/V | 0.100 V/A | bench 10 mΩ × 10 = 0.100 V/A | 0% | Equivalent scaling |
| Nominal trip, 1.0 V threshold | 10 A | 10 A | 0% | $V/R_{sh}G$ |
| Noise spike 5→12 A (0.7 V), 200 ns, 1 µs RC | +0.127 V above baseline | filter peak 0.678 V | — | Includes 50 ns falling ramp and baseline |
| Direct comparator false trip on spike | at 1.0 V crossing | 10.005 µs | — | No filtering |
| Direct comparator real trip (12 A ramp to 15 A) | 10.545 µs | 10.545 µs | exact | Bench event |
| Filtered comparator real trip | ~11.1 µs | 11.095 µs | <0.1% | RC crossing |
| Amplifier max at 15 A | 1.5 V | 1.5 V | 0% | 0.1 V/A |
| DESAT RC time constant | 2.2 µs | 2.2 µs | 0% | 10 kΩ × 220 pF |
| Unblanked off-state false fall | ~1.6–1.7 µs after turn-on | 6.738 µs (1.74 µs after 5 µs) | ~8% | Collector PWL and filter |
| Blanked comparator false trip | none | none | — | 2 µs mask until 7 µs |
| Desat filter at 7 µs | just below 6.5 V | 5.934 V | — | Mask releases after decay |
| Desat fault trip | ~1.4 µs after fault | 26.4425 µs (1.44 µs after 25 µs) | ~3% | RC charge toward 12 V |
| Comparator propagation | 40 ns typical | ideal behavioral | — | Real part adds delay |
| Latch/driver response | 100 ns assumed | not in bench | — | Gate-driver propagation and FET turn-off |

The two benches make the mechanism visible: the fast comparator cannot tell a 200 ns switching spike from a fault, and a DESAT comparator without blanking is high in the off state. Adding an RC/blanking interval fixes the false trip but adds real delay. In the final design, simulate the actual waveform and measure the actual comparator, latch, and gate-driver delays; the bench comparator and latch are ideal behavioral elements.

---

## 7. Numericals to solve

1. **Trip scaling.** A 2 mΩ shunt feeds an INA281 with gain 50. What is the V/A scaling? What comparator threshold trips at 25 A? What is the amplifier output at 40 A?
2. **Threshold error.** A 5 mΩ shunt has 1% tolerance, the amplifier gain has 2% error, the reference has 0.5% error, and the comparator has 3 mV offset. What is the trip current at a 1.0 V threshold, and what is the worst-case high trip if errors add?
3. **Noise filter.** A 1 kΩ/2.2 nF filter sees a 1 V, 150 ns spike on a 0.4 V baseline. What is the peak at the comparator? Does it cross 1.0 V?
4. **Fault response.** A current rises at 80 A/µs. The trip threshold is 40 A, the filter adds 0.8 µs, comparator 50 ns, latch 30 ns, driver 80 ns, and FET turn-off 120 ns. What current is reached when the gate is off?
5. **Latch pulse.** A comparator output is 35 ns wide and the latch needs 20 ns setup and 15 ns hold around its clock edge. Is the latch reliable? What would you change?
6. **DESAT blanking.** A switch's turn-on collector voltage falls in 400 ns after a 300 ns gate-driver delay; the DESAT RC is 2 µs. What minimum blanking time would you choose before checking DESAT? Why not use 5 µs?
7. **DESAT filter.** A DESAT filter is 10 kΩ × 470 pF with a 7 V threshold and a 12 V off-state collector. How long after the collector rises from 1.5 V to 12 V does the filter cross 7 V? If the switch can withstand a fault for 4 µs, is this acceptable?
8. **Shunt self-heating.** A 1 mΩ shunt has 50 A RMS and a 3 W rating. What is its dissipation? If its TCR is +100 ppm/°C and it rises 60 °C, what is the resistance change and the trip-current shift (assuming the threshold is fixed)?
9. **Kelvin error.** A 1 mΩ shunt has 0.1 mΩ of shared copper in the sense path. What percentage error is introduced? At a 30 A trip, what actual current trips?
10. **Firmware retry.** After a trip, why is “clear latch and restart immediately” dangerous? Describe a safe clear/restart sequence and the measurements the firmware should check before enabling PWM again.

**Selected checks:**

- (1) $V/A=0.002\times50=0.1$ V/A; 25 A trips at 2.5 V; at 40 A the amplifier would be 4.0 V (check supply/headroom and saturation).
- (2) Nominal 1.0 V / 0.1 V/A = 10 A; the 1% + 2% + 0.5% errors are about 3.5% (0.35 A) plus 3 mV / 0.1 V/A = 0.03 A; if errors add in the worst direction, about 10.38 A. Use RSS for a statistical estimate and add margin for hot shunt/layout.
- (3) $\tau=2.2\,\mu$s; 150 ns is 0.068τ; increment $1(1-e^{-0.068})=0.066$ V; peak ≈0.466 V, below 1.0 V.
- (4) Total 0.8+0.05+0.03+0.08+0.12=1.08 µs; at 80 A/µs, 86.4 A above the 40 A trip → about 126 A. The filter and switch SOA dominate; reduce delay or use a faster protection path.
- (5) 35 ns pulse gives only 35 − 20 − 15 = 0 ns margin (or less if clock edge placement is uncertain); it is marginal. Use a faster latch, a pulse stretcher, or a comparator with a longer pulse/output latch.
- (6) 300 ns gate delay + 400 ns fall + 2 µs RC time means the filter is not near threshold immediately; a blanking of 2–3 µs may be needed, but it must be shorter than the switch's short-circuit withstand and must be verified over temperature and bus voltage. A 5 µs blanking hides a real short for too long and lets the current far exceed the trip threshold.
- (7) $\tau=10^4(470\times10^{-12})=4.7\,\mu$s; rising from 1.5 V to 7 V toward 12 V: $t=\tau\ln((12-1.5)/(12-7))=4.7\ln(2.1)=3.49\,\mu$s; plus propagation/turn-off, likely exceeds a 4 µs withstand; reduce RC, use a lower threshold or a faster DESAT scheme, and verify SOA.
- (8) $P=I^2R=50^2(0.001)=2.5$ W (below 3 W, but hot and derated in still air); 100 ppm/°C ×60 °C =6000 ppm=0.6%, so 1.006 mΩ; at fixed threshold the trip current falls by about 0.6% (from 30 A to 29.82 A), and the shunt temperature must be included in the error budget.
- (9) $(0.1/1.0)=10\%$ extra sense voltage, so the actual current that produces the nominal threshold is about 10% lower: 27 A for a nominal 30 A trip.
- (10) Immediate restart can re-enable a shorted phase or a still-charged gate and repeat the fault, overheating the switch. Disable PWM and gate driver, wait for phase current to reach zero and bus voltage to be safe, read which fault latched, verify the cause is gone (e.g., no DESAT/UVLO/OV, current zero, temperature safe), clear the latch explicitly, and restart at low duty with a bounded retry policy.

---

## Errata and traps

- **A comparator is not protection until it is latched.** A transient comparator pulse can disappear before firmware reads it, and a cleared fault can re-enable into a short. Use a hardware latch with a safe power-on state and a direct path to the gate-driver enable/shutdown pin.
- **Firmware must not be in the fast trip path.** Interrupt latency, ADC sampling, and RTOS scheduling are not guaranteed in a fault. The comparator/latch/gate-driver path is hardware; firmware configures, monitors, logs, and clears.
- **The bench uses ideal comparators and an ideal latch.** The real TLV3201 has a propagation delay, input common-mode limits, and output drive limits; the real latch has setup/hold and power-on state; the gate driver and FET add delay. Include all of them in the response budget and measure the real gate-off time.
- **The bench's 10 mΩ × 10 is an equivalent, not the reference circuit.** The reference design uses 5 mΩ × 20 V/V for the same 0.1 V/A scaling. Do not mix the scaling from one with the shunt value from the other.
- **A 1 µs RC filter does not reject every switching spike.** It attenuates a 200 ns spike here; a larger or longer edge, a poor layout, or a higher-impedance shunt can still false-trip. Fix the Kelvin routing and amplifier input filter first, then choose the RC with measured waveforms.
- **The filter adds real response delay.** For a ramp, the RC output lags by roughly the time constant; a 1 µs filter can allow the current to rise far above the threshold. The comparator cannot undo the delay; check switch SOA and coordinate with a fast desaturation detector.
- **DESAT blanking must ignore the off state as well as turn-on.** An unblanked comparator is high whenever the switch is off and may appear as a permanent fault or false edge. Blank relative to the gate command, and ensure the driver's DESAT pin is clamped/disabled in the off state.
- **Do not choose the DESAT blanking capacitor from a different switch.** The turn-on collector fall time, gate-driver delay, and switch short-circuit withstand are specific to the gate resistor, bus voltage, temperature, and device. The blanking interval must be longer than the worst-case turn-on transient and shorter than the withstand time.
- **Soft turn-off and gate-driver behavior matter.** Many gate drivers use a slow/soft turn-off for DESAT to limit di/dt and voltage overshoot; a hard disable can create a large inductive spike. Check the driver's fault sequence and gate resistor network rather than modeling only a logic level.
- **Common-mode and saturation.** The shunt amplifier's common-mode range, PWM rejection, and saturation recovery determine whether it can see the fault. A high-side or in-line shunt needs a part rated for the bus common-mode and transients; a low-side shunt loses visibility during the low-side off time.
- **Threshold error is dominated by layout if the shunt is not Kelvin.** A 1 mΩ shunt with 0.1 mΩ of shared copper is 10% wrong; at 30 A that is 3 A of error. Use four-wire pads and differential routing, and measure the real trip current.
- **A fuse is not a comparator and a comparator is not a fuse.** The fuse clears a high-energy short; the comparator/latch/gate driver shuts off the semiconductor before its SOA is exceeded. The contactor and fuse coordination in Lesson 28 still applies.
- **Test the protection with a real current pulse.** A software flag or a logic-level injection does not prove the analog path. Use a current-limited fixture, a real shunt pulse, a real gate-off measurement, and the worst-case bus voltage/temperature.
- **Do not touch a live power stage to check a trip threshold.** Use differential probes, isolated supplies, and current limiting; a 48 V bus with a charged DC link can deliver lethal energy and a destructive fault current.

---

**Next:** Lesson 30 moves from the power-stage fault path to the industrial communication link: UART framing, RS-485 differential drivers, termination and fail-safe bias, Modbus RTU timing, DE turnaround, ground offset, and protection.
