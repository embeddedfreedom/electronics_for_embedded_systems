# Embedded Lesson 21 — Galvanic Isolation and Isolated Supplies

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


**Reference:** IEC 60664-1 (insulation coordination, pollution degree, material group); IEC 62368-1 / IEC 61010-1 for the safety context; ISO7741, DCP010505DBP, TPS7A4901 datasheets; B0505S-1W module datasheet; the board's creepage/clearance and isolation-rating requirements.

**Why this lesson:** a ground loop, a mains-referenced sensor, a motor phase, and a non-isolated bench supply all break the assumption that “ground” is one node. A galvanic barrier breaks the copper path for safety and for common-mode rejection, but it is not a perfect open circuit. The barrier has capacitance, the isolated board has capacitance to earth, and a fast common-mode edge turns both into current sources. The isolated supply adds droop, ripple, sequencing, and a second ground. Firmware sees the result as delay, fail-safe state, corrupted bits, and rails that come up in the wrong order. This lesson covers the barrier, the supply behind it, and the measurements that separate a real isolation design from a schematic symbol.

---

## 1. Concept

### 1.1 What a galvanic barrier does — and does not do

A galvanic barrier removes the DC and low-frequency conductive path between two circuits. It is used for three different jobs:

1. **Safety:** mains-referenced or high-voltage circuits must not be touchable through the low-voltage MCU ground. The barrier must meet the working voltage, impulse, pollution-degree, and creepage/clearance requirements.
2. **Ground-loop breaking:** two earthed subsystems at slightly different potentials create a low-frequency current in the shield/ground conductor. An isolator breaks that loop; the data still crosses.
3. **Common-mode rejection:** a motor phase or a floating sensor sits on a large, fast common-mode voltage. A differential receiver or an isolator can reject the common-mode component if its input range and CMTI are adequate.

What the barrier does **not** do: it does not make the isolated side “floating at zero volts.” The isolated ground is a real node with capacitance to earth, to the field side, and to the chassis. It moves when common-mode current flows. And the barrier is not a perfect open: the isolator's internal capacitance and the isolated supply's transformer capacitance form a high-frequency path across the gap.

### 1.2 Reference architecture

A practical four-channel barrier for an MCU board:

```text
 field side                              isolated side
 3.3 V logic ── ISO7741 ──────────────── 3.3 V logic
      │              │  barrier  │              │
    GND1          creepage/clearance          GND2
      │              │  slot     │              │
    5 V ── DCP010505DBP ── 5 V ── TPS7A4901 ── 3.3 V
```

- **ISO7741** — quad digital isolator, three forward channels and one reverse channel, 100 Mbps, 5 kVrms, CMTI ±100 kV/µs typical, $t_{PLH}/t_{PHL}=10.7/11.2$ ns typical (16 ns max), PWD 0.5 ns typical. The `F` suffix sets the output state when the input side is unpowered; choose the state that keeps the load safe.
- **DCP010505DBP** — 1 W isolated DC-DC module, 5 V in, 5 V out at 200 mA, 1 kVDC isolation, about 50 mVpp ripple, switching frequency about 400 kHz. It is an unregulated module with roughly 2 Ω output resistance, not a precision regulator.
- **TPS7A4901** — low-noise LDO, 3–36 V input, 150 mA output. Post-regulate the module's 5 V to 3.3 V. Its PSRR is about 60 dB at 1 kHz and 40 dB at 100 kHz, so it reduces the module's differential ripple but not the common-mode ripple that couples through the isolated ground.
- **B0505S-1W** — low-cost Asian 1 W 5 V/5 V isolated module with 1 kVDC isolation. Check pinout, isolation rating, and load regulation before substituting.

The barrier is the gap under the isolator and the transformer inside the module. No copper, no ground pour, no trace, and no via may cross the gap. The isolated ground is a separate net. It is not tied to field ground except through the barrier capacitance and, if used, a Y-capacitor or a high-value bleed resistor to chassis.

### 1.3 The barrier is a capacitor

Model the barrier as a capacitance $C_b$ from the field side to the isolated side. The isolated board has a capacitance $C_{iso}$ from isolated ground to earth/chassis. When the field-side common-mode voltage steps by $\Delta V_{cm}$ in time $\Delta t$, the barrier capacitance demands

$$i=C_b\frac{dV_{cm}}{dt}.$$

That current has to return through the isolated board's capacitance, the receiver's input/termination, and any chassis connection. Two consequences matter:

- **Differential glitch:** the current through the receiver's termination $R_{term}$ creates a differential voltage $v_d\approx iR_{term}$ that can be interpreted as a valid bit.
- **Ground bounce:** the same current raises the isolated ground. For a fast step compared with the RC time constants, charge sharing between $C_b$ and $C_{iso}$ gives the intuitive result

$$V_{iso}\approx \Delta V_{cm}\frac{C_b}{C_b+C_{iso}}.$$

This is why a 3 pF barrier and 20 pF isolated-board capacitance produce about 130 V of bounce on a 1000 V step, not 60 mV. The isolator may survive the 20 kV/µs edge and the receiver may still corrupt data or exceed its common-mode range.

### 1.4 Leakage resistance is not the whole barrier

A DC insulation test measures the parallel resistance $R_{ins}$ (for example 1 GΩ). At signal frequency the barrier is $R_{ins}\parallel C_b$:

$$Y=G+j\omega C_b,\qquad |Z|=\frac{1}{\sqrt{G^2+(\omega C_b)^2}}.$$

For 1 GΩ in parallel with 10 pF, the impedance is 303 MΩ at 50 Hz, 15.9 MΩ at 1 kHz, and 15.9 kΩ at 1 MHz. A failed 10 MΩ barrier still passes a DC test but changes the low-frequency leakage; at 1 MHz the 10 pF capacitance dominates both parts. A DC hipot or insulation test therefore does not prove high-frequency barrier integrity.

### 1.5 Isolated supply: module plus post-regulator

The module's output is approximately

$$V_{raw}=V_0-I_{load}R_o,$$

where $V_0$ is the no-load output (5 V nominal) and $R_o$ is the module's output resistance (about 2 Ω in the teaching model). At 0.185 A, $V_{raw}=4.630$ V; at 0.37 A, $V_{raw}=4.260$ V. The LDO hides the DC droop if it has headroom:

$$V_{LDO}=3.3+\epsilon(V_{raw}-5),$$

with the bench's small feed-forward term $\epsilon=0.01$. That gives 3.2968 V and 3.2926 V. The LDO cannot hide a dropout violation: if the module output falls below $3.3+V_{do}$, the 3.3 V rail collapses.

The module's ripple has a differential component (rejected by the LDO's PSRR) and a common-mode component (coupled through the transformer capacitance and the isolated ground). A 50 mVpp, 400 kHz ripple with 40 dB PSRR becomes about 0.5 mVpp differentially; common-mode ripple is not reduced by that number.

An isolated flyback supply uses the same transformer idea with a controlled switch. In continuous conduction, the ideal conversion ratio is

$$\frac{V_{out}}{V_{in}}\approx\frac{D}{1-D}\frac{N_s}{N_p}.$$

For 24 V in, $D=0.45$, and $N_s/N_p=0.25$, the ideal output is 4.91 V. Winding resistance, switch/diode drops, leakage inductance, and the output capacitor's ESR lower and ripple the result. The dotted end, the switch voltage rating, and the reflected voltage matter more than the ideal ratio in a real design.

### 1.6 Firmware-visible contract

- **Fail-safe state is a part number, not a register.** Choose default-low for a gate-drive channel and the safe state for an enable. Verify the output with the input side unpowered.
- **Delay is not jitter.** The 10 ns delay is constant and predictable; pulse-width distortion and cycle-to-cycle jitter eat the timing margin.
- **Sequencing:** bring up the field side, then the isolated side, then release the isolator enable. Document what happens if either rail is absent.
- **Errors are not isolated away.** A CMTI event can corrupt a single bit even when the isolator survives. Use CRC, retry, or a differential/optical link for critical data.
- **Ground reference:** document whether isolated ground connects to chassis through a Y-capacitor, a 1 MΩ bleed resistor, or not at all. That choice changes ESD and common-mode behavior.

---

## 2. Hand derivation

### 2.1 Common-mode current and isolated-ground bounce

Given $C_b=3$ pF and a common-mode step of 1000 V in 50 ns:

$$\frac{dV}{dt}=\frac{1000}{50\times10^{-9}}=20\ \text{kV}/\mu\text{s},$$

$$i=C_b\frac{dV}{dt}=3\times10^{-12}\times2\times10^{10}=60\ \text{mA}.$$

At the isolator's 100 kV/µs rating the same 3 pF barrier would demand 300 mA. The return path is the isolated board's 20 pF to earth plus the receiver network. The charge-sharing estimate is

$$V_{iso}=1000\frac{3}{3+20}=130.4\ \text{V}.$$

The bench gives 130.44 V, 52.22 mA peak barrier current, and 0.5222 V peak differential at the 10 Ω receiver termination. The current is lower than the 60 mA estimate because the 20 pF board capacitance and the termination split the edge current; $0.5222\ \text{V}/10\ \Omega=52.22$ mA.

Scaling laws from the bench:

| Barrier $C_b$ | $C_{iso}$ | $dV/dt$ | Peak $v_d$ | Peak barrier current | Peak $V_{iso}$ |
|---:|---:|---:|---:|---:|---:|
| 1 pF | 20 pF | 20 kV/µs | 0.1918 V | 19.18 mA | 47.62 V |
| 3 pF | 20 pF | 20 kV/µs | 0.5222 V | 52.22 mA | 130.44 V |
| 10 pF | 20 pF | 20 kV/µs | 1.3335 V | 133.35 mA | 333.34 V |
| 3 pF | 20 pF | 5 kV/µs | 0.1305 V | 13.05 mA | 32.61 V |
| 3 pF | 20 pF | 10 kV/µs | 0.2611 V | 26.11 mA | 65.22 V |

The differential glitch is approximately linear in $C_b$ and $dV/dt$; the ground bounce follows the same capacitive-divider ratio, which is why a larger barrier capacitance is worse for CMTI even though it is “just a parasitic.”

### 2.2 Barrier impedance versus frequency

For $R_{ins}=1$ GΩ and $C_b=10$ pF, $G=10^{-9}$ S and $\omega C_b=2\pi f(10^{-11})$ S.

- At 50 Hz: $\omega C_b=3.14\times10^{-9}$ S; $|Y|=3.30\times10^{-9}$ S; $|Z|=303$ MΩ; at 1 V, $I=3.30$ nA.
- At 1 kHz: $\omega C_b=6.28\times10^{-8}$ S; $|Z|=15.9$ MΩ; $I=62.8$ nA.
- At 1 MHz: $\omega C_b=6.28\times10^{-5}$ S; $|Z|=15.9$ kΩ; $I=62.8$ µA.

For the failed 10 MΩ barrier: $G=10^{-7}$ S, so at 50 Hz $|Z|=9.995$ MΩ and $I=100$ nA; at 1 kHz the capacitance still dominates the total current (118 nA, $|Z|=8.47$ MΩ); at 1 MHz the result is identical to the good barrier, 15.9 kΩ and 62.8 µA.

### 2.3 Isolated module droop and LDO headroom

Module $R_o=2\,\Omega$:

$$V_{raw}(0.185\ \text{A})=5-0.185(2)=4.630\ \text{V},$$

$$V_{raw}(0.37\ \text{A})=5-0.37(2)=4.260\ \text{V}.$$

LDO output with the bench feed-forward term:

$$V_{LDO}(4.630)=3.3+0.01(-0.370)=3.2963\ \text{V},$$

$$V_{LDO}(4.260)=3.3+0.01(-0.740)=3.2926\ \text{V}.$$

The simulation gives 3.2968 V and 3.2926 V; the 0.5 mV difference is the finite load and the exact transient point. The key design check is headroom: the LDO's dropout plus the 3.3 V rail must stay below the minimum module output at maximum load and minimum input. If the module can fall to 3.5 V and the LDO needs 0.3 V dropout, the 3.3 V rail has only 3.2 V available and drops out.

### 2.4 Timing budget across an isolator

For a round-trip SPI path with one isolator in each direction:

$$t_{round}=t_{PLH}+t_{PHL}=10.7+11.2=21.9\ \text{ns}.$$

At 25 MHz the clock period is 40 ns; with 0.5 ns PWD the margin is

$$40-21.9-0.5=17.6\ \text{ns}.$$

At 50 MHz the period is 20 ns, so the margin is negative: the return edge arrives after the next sampling edge. A 1 Mbps UART bit is 1000 ns long; the 10.7 ns delay is about 1.1% of the bit and leaves hundreds of nanoseconds of margin at the bit center.

The bench's behavioral timing model shows about 10.95 ns delay at 1, 10, and 100 Mbps, with a clean output swing of 3.3 V. It demonstrates that the barrier passes the rate and that the delay is constant; it does not model the datasheet's 0.5 ns pulse-width distortion or jitter. Use the datasheet numbers for a timing budget and the bench for the rate/edge integrity check.

### 2.5 Isolated flyback ratio

With $V_{in}=24$ V, $D=0.45$, and $N_s/N_p=0.25$:

$$V_{out,ideal}=24\frac{0.45}{1-0.45}(0.25)=4.909\ \text{V}.$$

The switched bench (47 µH primary, 2.94 µH secondary, $k=0.98$, 300 kHz) gives a last-20 µs output mean of 4.589 V, minimum 4.571 V, and maximum 4.759 V, with primary mean current 0.3745 A. The difference from the ideal ratio is the diode/switch drop, the output capacitor's 20 mΩ ESR, and the fact that the 1000 µF/5 Ω output has a 5 ms time constant and is still settling at 2 ms. The isolated supply's ripple includes a switching spike; do not quote the 4.76 V spike as DC output.

### 2.6 Creepage and clearance

For 250 Vrms working voltage, pollution degree 2, material group IIIa, typical IEC 60664-1 teaching values are:

| Requirement | Creepage | Clearance |
|---|---:|---:|
| Basic insulation, 2.5 kV impulse | 2.5 mm | 1.5 mm |
| Reinforced insulation, 2.5 kV impulse | 5.0 mm | 1.5 mm |
| Reinforced insulation, 4 kV impulse | 5.0 mm | 3.0 mm |

These are teaching values, not a certification. The standard's tables, pollution degree, material group, altitude, and overvoltage category govern. A slot increases creepage but not clearance; conformal coating changes the creepage derating, not clearance. Check the weakest part on the barrier: a 1 kVDC module behind a 5 kVrms isolator limits the assembly to 1 kVDC.

---

## 3. Worked numerical example

**Example 21.1 — Four-channel isolated MCU interface.** A 3.3 V MCU talks SPI at 25 MHz and 1 Mbps UART across an ISO7741 to a 3.3 V sensor board. The barrier uses a DCP010505DBP plus TPS7A4901. Board capacitance from isolated ground to chassis is 20 pF; the barrier capacitance in the layout model is 3 pF. The motor next to the board produces a 20 kV/µs common-mode edge.

1. **Timing:** round trip 21.9 ns, PWD 0.5 ns, 25 MHz period 40 ns. Margin 17.6 ns. At 50 MHz the 20 ns period is shorter than the round-trip delay; do not run the sensor SPI at 50 MHz through both directions. UART at 1 Mbps has 1000 ns bits and is comfortable.
2. **CMTI glitch:** 3 pF at 20 kV/µs gives 60 mA ideal, 52.2 mA in the bench. Across a 10 Ω termination the differential glitch is 0.522 V—enough to flip a 3.3 V logic input if it arrives at the sampling instant. The isolated-ground bounce is 130.4 V; verify the receiver's common-mode rating and the clearance.
3. **Supply:** at 0.185 A the module gives 4.630 V and the LDO 3.297 V; at 0.37 A the module gives 4.260 V and the LDO 3.293 V. The bench loads the raw module directly with 0.37 A and uses a behavioral LDO source, so check its headroom separately: dropout must stay below 4.26 V at the worst case. The module loss is about $(5-4.26)(0.37)=0.27$ W; the LDO's own loss depends on its actual load current, not the module's 0.37 A.
4. **Leakage:** at 1 MHz the 10 pF barrier is 15.9 kΩ, so a 1 V common-mode signal drives 62.8 µA. A 1 GΩ DC insulation test says nothing about this current.
5. **Isolation:** for reinforced 250 Vrms, 4 kV impulse, allow 5.0 mm creepage and 3.0 mm clearance. Confirm the module's 1 kVDC rating is acceptable for the working voltage, or choose a higher-rated module; do not advertise the isolator's 5 kVrms as the assembly rating.

---

## 4. Circuit

### 4.1 Reference barrier and common-mode bench

```text
field-side common-mode source ── Cb 3 pF ── Vsense ── Rterm 10 Ω ── ig
                                                              │
                                                       Ciso 20 pF to earth
                                                       Rbleed 1 GΩ
```

**Netlist (`../embedded_sim/lesson21_cmti_3p.cir`):**

```ngspice
* Lesson 21: CMTI, 3 pF barrier, 20 kV/us common-mode step
Vcm fg 0 PULSE(0 1000 1u 50n 50n 5u 10u)
Cb fg n1 3p
Vsense n1 rx 0
Rterm rx ig 10
Ciso ig 0 20p
Rbleed ig 0 1G
.control
tran 0.5n 3u
setplot tran1
wrdata lesson21_cmti_3p.txt v(rx,ig) i(Vsense) v(ig)
.endc
.end
```

![Schematic — Lesson 21: CMTI, 3 pF barrier, 20 kV/us common-mode step](../figures/lesson-21-cmti-3-pf-barrier-20-kv-us-common-mode-step.png)

![Waveform — Lesson 21: CMTI, 3 pF barrier, 20 kV/us common-mode step](../graphs/lesson21_cmti_3p.png)

The 0 V sense source measures the barrier current without breaking the loop. `wrdata` with three vectors writes `time, v(rx,ig), time, i(Vsense), time, v(ig)`—so the data columns are 1, 3, and 5 (0-based 0, 2, 4). Variants `lesson21_cmti_1p.cir`, `lesson21_cmti_10p.cir`, `lesson21_cmti_3p_5k.cir`, and `lesson21_cmti_3p_10k.cir` change only the barrier capacitor and/or step amplitude.

### 4.2 Barrier impedance versus frequency

**Netlist (`../embedded_sim/lesson21_leakage.cir`):**

```ngspice
* Lesson 21: barrier impedance versus frequency, 1 Gohm in parallel with 10 pF
Vac src 0 AC 1
Rins src n1 1G
Cbar src n1 10p
Vsense n1 0 DC 0
.control
ac dec 20 10 10Meg
setplot ac1
wrdata lesson21_leakage.txt i(Vsense) v(src)
.endc
.end
```

![Schematic — Lesson 21: barrier impedance versus frequency, 1 Gohm in parallel with 10 pF](../figures/lesson-21-barrier-impedance-versus-frequency-1-gohm-in-paral.png)

![Waveform — Lesson 21: barrier impedance versus frequency, 1 Gohm in parallel with 10 pF](../graphs/lesson21_leakage.png)

`lesson21_leakage_10m.cir` repeats the sweep with 10 MΩ. The AC file has one complex vector, so it writes `frequency, real(i), imag(i)`; $|I|$ and $|Z|=1/|I|$ are computed from the real/imaginary columns.

### 4.3 Isolated supply with load step

**Netlist (`../embedded_sim/lesson21_isolated_supply.cir`):**

```ngspice
* Lesson 21: DCP010505DBP equivalent + TPS7A4901 post-regulator
* Module: 5 V/0.2 A out, 2 ohm output resistance; load step 0.185 to 0.37 A
* LDO: 3.3 V out, 40 dB rejection at 400 kHz (calculated, not simulated here)
Vrip vr ig DC 5
Rout vr raw 2
Cout raw ig 10u
Bload raw ig I = 0.185 + 0.185*u(time-2m)
Rbleed ig 0 1G
Bldo ldo ig V = 3.3 + 0.01*(v(raw)-5)
Cload ldo ig 10u
Rload2 ldo ig 100
.control
tran 1u 6m
setplot tran1
wrdata lesson21_isolated_supply.txt v(raw) v(ldo)
.endc
.end
```

![Schematic — Lesson 21: DCP010505DBP equivalent + TPS7A4901 post-regulator](../figures/lesson-21-dcp010505dbp-equivalent-tps7a4901-post-regulator.png)

![Waveform — Lesson 21: DCP010505DBP equivalent + TPS7A4901 post-regulator](../graphs/lesson21_isolated_supply.png)

The behavioral load steps from 0.185 A to 0.37 A at 2 ms. The 10 µF module capacitor is charged through the 2 Ω output resistance; the 100 Ω on the LDO output is a light load. The behavioral LDO senses `v(raw)` but does not draw its current from `raw`, so the bench is a DC/load-step model, not a power/headroom model. It intentionally omits the module's 400 kHz switching ripple, the LDO's dropout, and its frequency-dependent PSRR.

### 4.4 Isolator timing model

**Netlist (`../embedded_sim/lesson21_isolator_1m.cir`):**

```ngspice
* Lesson 21: ISO7741 timing model, 1 Mbps, tPLH 10.7 ns, tPHL 11.2 ns
Vin src 0 PULSE(0 3.3 0.1u 1n 1n 0.5u 1u)
Rsrc src n1 50
T1 n1 0 r1 0 Z0=50 TD=10.7n
T2 n1 0 f1 0 Z0=50 TD=11.2n
Rr r1 0 50
Rf f1 0 50
Bout out 0 V = 3.3*(u(v(src)-1.65)*u(v(r1)-0.825) + (1-u(v(src)-1.65))*u(v(f1)-0.825))
.control
tran 0.05n 3u
setplot tran1
wrdata lesson21_isolator_1m.txt v(src) v(out)
.endc
.end
```

![Schematic — Lesson 21: ISO7741 timing model, 1 Mbps, tPLH 10.7 ns, tPHL 11.2 ns](../figures/lesson-21-iso7741-timing-model-1-mbps-tplh-10-7-ns-tphl-11-2.png)

![Waveform — Lesson 21: ISO7741 timing model, 1 Mbps, tPLH 10.7 ns, tPHL 11.2 ns](../graphs/lesson21_isolator_1m.png)

The two lossless lines model the rising and falling delays; the behavioral output selects the appropriate delayed edge. The model's threshold quantisation gives about 10.95 ns for both edges at 1, 10, and 100 Mbps; the datasheet's 10.7/11.2 ns and 0.5 ns PWD remain the numbers for the timing budget. The 10 and 100 Mbps decks are `lesson21_isolator_10m.cir` and `lesson21_isolator_100m.cir`.

### 4.5 Isolated flyback ripple bench

**Netlist (`../embedded_sim/lesson21_flyback_ripple.cir`):**

```ngspice
* Lesson 21: switched flyback, 24 V to 5 V / 1 A, fixed duty
* Lp = 47 uH, Ns/Np = 0.25, fsw = 300 kHz, D = 0.45
Vin vin 0 DC 24
Lp vin sw 47u
Ls 0 sec 2.94u
K1 Lp Ls 0.98
S1 sw 0 gate 0 SWP
.model SWP SW(Ron=0.05 Roff=1Meg Vt=5 Vh=1)
Vsd sec nsec 0
D1 nsec out DFW
.model DFW D(Is=1e-8 N=0.5 Rs=0.02 Cjo=100p)
Cout out nc 1000u ic=5
Resr nc 0 0.02
Rload out 0 5
Vgate gate 0 PULSE(0 10 0 10n 10n 1.5u 3.333u)
Dz inz sw DZ
Rz inz vin 10
.model DZ D(Is=1e-12 N=0.5 BV=60 IBV=1m Rs=1)
.control
tran 100n 2m uic
setplot tran1
wrdata lesson21_flyback_ripple.txt v(out) i(Lp) i(Vsd)
.endc
.end
```

![Schematic — Lesson 21: switched flyback, 24 V to 5 V / 1 A, fixed duty](../figures/lesson-21-switched-flyback-24-v-to-5-v-1-a-fixed-duty.png)

![Waveform — Lesson 21: switched flyback, 24 V to 5 V / 1 A, fixed duty](../graphs/lesson21_flyback_ripple.png)

The 60 V Zener and 10 Ω resistor model a primary clamp; the coupled inductors are 47 µH and 2.94 µH with $k=0.98$. The diode model has 100 pF junction capacitance and 20 mΩ series resistance. The bench is a switching-mechanism model, not a production flyback: the ideal switch, clamp, and coupling produce a switching spike, and the 1000 µF/5 Ω output is not fully settled at 2 ms.

The variant benches mentioned above also have rendered schematics in `../figures/` and editable `.asc` sources in `../schematics/`: the 1 pF, 10 pF, 5 kV/µs, and 10 kV/µs CMTI cases (`lesson-21-cmti-*.png`), the failed 10 MΩ barrier (`lesson-21-barrier-impedance-versus-frequency-10-mohm-in-para.png`), the 10 and 100 Mbps isolator models (`lesson-21-iso7741-*.png`), and the 25 MHz asymmetric-delay model (`lesson-21-behavioral-digital-isolator-25-mhz-asymmetric-dela.png`).

### 4.6 Bring-up and layout points

- Put a slot or a clearly marked keepout under the isolator and module; no copper, pour, trace, or via may cross it.
- Keep the field-side and isolated-side ground pours separate; connect chassis/Y-capacitor/bleed only where the safety plan says.
- Place the module's input/output capacitors close to its pins; the module's switching loop is inside the package but the ripple current loop is not.
- Measure isolated ground to field ground with power off; then measure the fail-safe state with only one side powered.
- Use a differential probe or an isolated scope channel for the barrier measurements; do not clip a grounded scope probe to the isolated side.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson21_cmti_3p.cir
ngspice -b lesson21_cmti_1p.cir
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

Extract the CMTI peaks:

```python
import numpy as np
for fn in ("lesson21_cmti_1p.txt", "lesson21_cmti_3p.txt", "lesson21_cmti_10p.txt"):
    d = np.loadtxt(fn)
    vd, ib, vg = d[:, 1], d[:, 3], d[:, 5]
    print(fn, "v_diff", abs(vd).max(), "i_barrier", abs(ib).max(),
          "v_iso", vg.max())
```

Compute the barrier impedance:

```python
import numpy as np
for fn in ("lesson21_leakage.txt", "lesson21_leakage_10m.txt"):
    d = np.loadtxt(fn)
    f = d[:, 0]
    for target in (50, 1e3, 1e6):
        j = np.argmin(abs(f - target))
        i = complex(d[j, 1], d[j, 2])
        print(fn, f[j], abs(i), 1/abs(i))
```

Extract the isolated supply and flyback checkpoints:

```python
import numpy as np
d = np.loadtxt("lesson21_isolated_supply.txt")
t, raw, ldo = d[:, 0], d[:, 1], d[:, 3]
for tt in (1.9e-3, 2.1e-3, 5.9e-3):
    j = np.argmin(abs(t - tt))
    print(tt, raw[j], ldo[j])

d = np.loadtxt("lesson21_flyback_ripple.txt")
t, vo, ilp = d[:, 0], d[:, 1], d[:, 3]
m = (t >= 1.8e-3) & (t <= 2e-3)
print("vo mean/min/max", vo[m].mean(), vo[m].min(), vo[m].max(),
      "i_Lp mean", ilp[m].mean())
```

Find the timing-model delays:

```python
import numpy as np
d = np.loadtxt("lesson21_isolator_1m.txt")
t, vin, vout = d[:, 0], d[:, 1], d[:, 3]
def cross(v, th=1.65):
    out = []
    for k in range(1, len(v)):
        if (v[k-1] < th <= v[k]) or (v[k-1] > th >= v[k]):
            out.append((t[k-1] + (t[k]-t[k-1])*(th-v[k-1])/(v[k]-v[k-1]),
                        "r" if v[k] > v[k-1] else "f"))
    return out
ci, co = cross(vin), cross(vout)
print([round((co[i][0]-ci[i][0])*1e9, 3) for i in range(min(len(ci), len(co)))])
```

The `wrdata` column rule is the usual trap: for the CMTI deck with three vectors, the voltage is column 1 and the ground bounce column 5; for the flyback deck with three vectors, `i(Lp)` is column 3; for the AC leakage deck, real/imaginary are columns 1 and 2. Batch `.control` decks normally exit with status 1 even when the analysis succeeds—inspect the log and the data file.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| CMTI differential, 3 pF / 20 kV/µs | 0.60 V (60 mA × 10 Ω) | 0.522 V | 13% | Board capacitance and termination split the current |
| Barrier current, 3 pF / 20 kV/µs | 60 mA | 52.22 mA | 13% | Same split |
| Isolated-ground bounce, 3 pF / 20 kV/µs | 130.4 V by charge sharing | 130.44 V | <0.1% | $C_b/(C_b+C_{iso})$ divider |
| Bounce scaling, 1 pF / 10 pF | 47.7 / 333.3 V | 47.62 / 333.34 V | <0.1% | Same divider |
| Barrier impedance, 1 GΩ ∥ 10 pF, 50 Hz | 303 MΩ | 302.7 MΩ | <0.1% | $G+j\omega C$ |
| Barrier impedance at 1 kHz / 1 MHz | 15.9 MΩ / 15.9 kΩ | 15.91 MΩ / 15.92 kΩ | <0.1% | Capacitance dominates |
| Failed 10 MΩ barrier at 50 Hz / 1 MHz | 9.99 MΩ / 15.9 kΩ | 9.995 MΩ / 15.92 kΩ | <0.1% | DC tests miss HF path |
| Raw module, 0.185 A / 0.37 A | 4.630 / 4.260 V | 4.6305 / 4.2600 V | <0.1% | $V_0-IR_o$ |
| LDO output, 0.185 A / 0.37 A | 3.2963 / 3.2926 V | 3.2968 / 3.2926 V | <0.1% | Feed-forward model |
| Flyback ideal output, 24 V, D=0.45, 1:4 | 4.909 V | 4.589 V mean | 6.5% | Drops, ESR, 5 ms RC settling |
| Isolator timing model, 1 Mbps | 10.7/11.2 ns | 10.95 ns both edges | — | Behavioral threshold model |
| SPI 25 MHz round-trip margin | 17.6 ns | — | — | 40 ns period; 21.9 ns delay |
| Creepage / clearance, reinforced 4 kV impulse | 5.0 / 3.0 mm | — | — | IEC 60664-1 teaching values |

The capacitive divider is the important match: the peak bounce is not found by multiplying the current by an “impedance” without accounting for the isolated board capacitance. The bench also makes the current split visible: the handy 60 mA estimate is conservative for the differential voltage, but a larger $C_b$ or a smaller $C_{iso}$ makes the receiver glitch worse.

---

## 7. Numericals to solve

1. **CMTI.** A 2 pF barrier sees a 50 kV/µs common-mode step. What is the displacement current? If the isolated board has 15 pF to earth, what is the approximate capacitive-divider bounce? What differential voltage appears across a 10 Ω termination before the current is split?
2. **UART margin.** A 1 Mbps UART crosses an isolator with $t_{PLH}=12$ ns, $t_{PHL}=13$ ns, and 1 ns PWD. What fraction of the bit is the delay? What is the margin at the bit center if the receiver samples at mid-bit?
3. **Supply droop.** A 5 V/0.5 A isolated module has 1.5 Ω output resistance. What is the output at 0.4 A? If the LDO needs 0.3 V dropout, what is the maximum regulated output? Can it make 3.3 V?
4. **Creepage.** For 250 Vrms, pollution degree 2, material group IIIa, reinforced insulation, what are the typical creepage and clearance for a 4 kV impulse?
5. **Barrier impedance.** A 10 pF barrier is tested at 100 kHz and 1 MHz. What is its impedance at each frequency? Why does a DC insulation test miss this?
6. **Isolated supply.** A module is modeled as 5 V with $R_o=2\,\Omega$; the load steps from 0.2 A to 0.4 A. What are the raw output and the LDO output with the bench's $\epsilon=0.01$? What load current causes dropout if the LDO needs 0.3 V?
7. **Flyback.** A 24 V to 5 V isolated flyback runs at $D=0.45$ with $N_s/N_p=0.25$. What is the ideal output voltage? If the output is 4.6 V under load, what reflected voltage appears across the primary switch during off-time (neglect leakage spike)?
8. **Timing.** Two isolators are in series in a 20 MHz SPI return path, each with $t_{PLH}=11$ ns, $t_{PHL}=12$ ns, and 0.5 ns PWD. What is the round-trip delay and the sampling margin at 50% duty?

**Selected checks:**

- (1) $i=2\times10^{-12}\times5\times10^{10}=100$ mA; the charge-sharing bounce is about $50\,\text{kV}\times2/(2+15)\approx5.9$ kV—use this as an order-of-magnitude warning, and model the edge with the receiver capacitance for a real number. The ideal differential pulse is 1.0 V before splitting; the bench-like 52% current split gives roughly 0.5 V.
- (2) Delay is 12–13 ns of a 1000 ns bit, 1.2–1.3%; the margin at bit center is roughly 500 ns minus delay/PWD, hundreds of nanoseconds.
- (3) $5-0.4\times1.5=4.4$ V raw; maximum LDO output $4.4-0.3=4.1$ V; a 3.3 V rail is fine.
- (4) 5.0 mm creepage and 3.0 mm clearance.
- (5) $Z=1/(2\pi fC)$: 159 kΩ at 100 kHz and 15.9 kΩ at 1 MHz (the 1 GΩ resistance is negligible at 1 MHz); a DC test measures only the resistance.
- (6) Raw 4.6 V and 4.2 V; LDO 3.296 V and 3.292 V. Dropout when $5-2I=3.6$ V, $I=0.70$ A—above the module rating, so it cannot happen at rated load without the module already being out of regulation.
- (7) $24(0.45/0.55)(0.25)=4.909$ V; during off-time the primary sees $V_{in}+(V_{out}+V_F)N_p/N_s\approx24+(4.6+0.5)\times4=44.4$ V plus leakage spike, below a 60 V switch rating but check the clamp.
- (8) Round trip $23+1=24$ ns; at 20 MHz the period is 50 ns, so the margin is about 26 ns; check both directions and clock-to-data skew separately.

---

## Errata and traps

- **The isolator is not the whole isolation system.** The barrier capacitance, isolated-ground capacitance, module transformer, chassis connection, and PCB slot determine the common-mode path. A 5 kVrms isolator beside a 1 kVDC module is a 1 kVDC assembly.
- **Ground bounce is a capacitive divider, not just an RC decay.** The 130.44 V bench result is $1000\times3/(3+20)$; the simple $i=C\,dV/dt$ gives the current, not the voltage without a return impedance model.
- **A DC insulation test misses high-frequency barrier integrity.** The 10 pF barrier is 15.9 kΩ at 1 MHz, and a failed 10 MΩ barrier looks almost identical there. Measure both low-frequency leakage and high-frequency coupling.
- **The fail-safe state is a part number.** A default-high isolator on a gate-drive signal can turn a MOSFET on when the input side is unpowered. Verify the output with power removed.
- **The LDO cannot fix dropout.** The module must stay above the LDO's minimum input at maximum load and minimum temperature; otherwise the 3.3 V rail collapses and the MCU resets.
- **Module ripple has a common-mode component.** The LDO's PSRR rejects the differential part; the common-mode part can inject into the isolated ground and the receiver.
- **The flyback bench is not a settled DC converter.** Its 1000 µF/5 Ω output has a 5 ms time constant; at 2 ms the 4.59 V mean includes settling, and ideal-ratio calculations omit diode/clamp drops.
- **The timing bench does not model the datasheet's PWD or jitter.** The behavioral model's delay is about 10.95 ns at all rates; use 10.7/11.2 ns and 0.5 ns PWD from the datasheet for the SPI/UART budget.
- **Never clip a grounded scope probe to an isolated ground.** The isolated ground is not earth; use a differential probe, an isolated channel, or a properly rated isolation transformer.
- **Do not route copper under the barrier for EMI.** A split ground pour or a bridge defeats the creepage and clearance you paid for. Keep the gap clean and document it on the assembly drawing.

---

**Next:** Lesson 22 takes the isolated low-voltage control and drives a high-side switch: bootstrap supplies, gate-drive power, propagation mismatch, dead time, and the shoot-through current that destroys a bridge.
