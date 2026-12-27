# Network & Transmission Line Theory Reference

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


**Unified prerequisite and reference handbook for:**
- **`AED`** — *Analog Electronics Design* (`analog_electronics_design`, Lessons 1–42)
- **`EFE`** — *Electronics for Embedded Systems* (`electronics_for_embedded_systems`, Lessons 1–35)

> **Purpose.** Both courses assume you are fluent in linear network theory, frequency-domain analysis, coupled/resonant networks, feedback stability, and distributed transmission lines—and know *when* lumped circuit theory breaks down on a real PCB. This document collects every theorem, derivation, equation, convention, worked example, and trap required across both tracks into one self-contained reference.

---

## Contents & Cross-Course Map

| Part | Topic | Primary `AED` Lessons | Primary `EFE` Lessons |
|---|---|---|---|
| **I** | Circuit Laws, Topology, Nodal/Mesh, Dividers, $Y$-$\Delta$ | L1–L4, L9–L10, L22–L24, L31 | L1, L3, L16–L17 |
| **II** | Network Theorems (Superposition, Thévenin/Norton, Test-Source, Max Power) | L5, L9–L10, L13–L19, L26, L31 | L1, L4, L15–L17, L19 |
| **III** | Time-Domain Transients (1st/2nd-Order, Continuity, Kickback, OCT/TTC) | L1–L4, L20, L28, L32 | L2–L3, L6, L11, L14–L15, L18–L20 |
| **IV** | AC Steady-State, Phasors, Real Passives, RMS Power, dB, Noise, CM/DM | L1–L3, L22–L24, L27, L29, L40 | L2, L7–L8, L12–L13, L15–L17 |
| **V** | Laplace ($s$-Domain), Poles/Zeros, RHP Zero, Bode, Fourier/FFT, Aliasing | L1–L4, L20, L25, L28, L32–L33, L37 | L2, L7, L12–L13, L15–L16, L20 |
| **VI** | Resonance, Anti-Resonance, Crystals, Filters, Bridges, Coupled Inductors, 3-Phase | L3, L26, L33, L35–L36, L38, L40–L42 | L5, L8, L13–L14, L16, L20, L22–L25 |
| **VII** | Two-Port Networks ($Z/Y/h/ABCD/S$), Miller, Feedback, Loop Gain, Friis Noise | L10, L18–L21, L25, L28, L37–L40, L42 | L7, L9, L12–L13, L16 |
| **VIII** | Transmission Lines, Telegrapher's, Lattice, Stubs, Smith Chart, Loss, Matching | L36, L40, L42 | L4, L9, L19–L20 |
| **IX** | PCB Lines, Even/Odd Modes, Crosstalk, Differential Buses, Return Paths, PDN, Isolation | L24, L29 | L3–L4, L8–L10, L17, L19, L21, L30–L31 |
| **X** | One-Page Formula Sheet, Traps, ngspice Directives & Diagnostic Numericals | All | All |
| **XI** | Worked Sample Numericals (12) & Practice Exercises (40, Hand-Only) | All | All |

### Conventions Used Throughout

1. **Passive sign convention:** For any element, current $i$ enters the positive voltage reference terminal ($+$). Then $P = vi > 0$ means the element **absorbs** power (resistor, charging cap), and $P < 0$ means it **delivers** power (source, discharging cap).
2. **AC notation:** Uppercase $V, I$ denote DC or phasor/RMS quantities; lowercase $v(t), i(t)$ denote instantaneous time-domain signals. Angular frequency is $\omega = 2\pi f$ (rad/s), complex frequency is $s = \sigma + j\omega$, and $j = \sqrt{-1}$.
3. **ngspice notation:** `1k` = $10^3$, `1Meg` = $10^6$, `1m` = $10^{-3}$ (NOT mega!), `1u` = $10^{-6}$, `1n` = $10^{-9}$, `1p` = $10^{-12}$, `1f` = $10^{-15}$. Case is insensitive.
4. **Decibels:** Voltage/current ratio $20\log_{10}(V_2/V_1)$; power ratio $10\log_{10}(P_2/P_1)$. Absolute power $\text{dBm} = 10\log_{10}(P / 1\,\text{mW})$. In a $50\,\Omega$ system, $0\,\text{dBm} = 0.2236\,\text{V}_\text{rms} = 0.3162\,\text{V}_\text{pk} = 0.6325\,\text{V}_\text{pp}$.
5. **Phase margin sign convention (`AED` note):** Loop gain phase is commonly wrapped to $[-180^\circ, 0^\circ]$ so stability requires $\angle L(j\omega_u) > -180^\circ$ and $\text{PM} = 180^\circ + \angle L(j\omega_u)$. For an inverting open-loop op-amp whose DC phase starts at $180^\circ$ (absolute), PM is read directly as the remaining angle above $0^\circ$ at unity gain (see Part VII.5).

---

# Part I — Fundamental Circuit Laws & Analysis Methods

## 1.1 When Lumped Network Theory Applies

Classical circuit theory (KCL, KVL, lumped $R, L, C$) assumes **instantaneous** propagation of electromagnetic changes across the circuit. That holds only when the physical dimension $l$ (trace or wire length) is much smaller than the shortest significant wavelength $\lambda_{\min}$ in the signal—equivalently, when the one-way propagation delay $t_{pd}$ is much smaller than the signal rise time $t_r$:

$$l \ll \lambda_{\min} = \frac{v_p}{f_{\max}}, \qquad f_{\max} \approx f_\text{knee} \approx \frac{0.35\text{ to }0.5}{t_r}$$

Using the conservative PCB rule from `EFE L4`:

$$l_{\text{crit}} \approx \frac{t_r}{6\,t_{pd}'}$$

where $t_{pd}' \approx 6\,\text{ns/m}$ ($152\,\text{ps/in}$) on FR-4 microstrip.
- If $l < l_{\text{crit}}$: **lumped network theory** (Parts I–VII) is accurate.
- If $l \ge l_{\text{crit}}$: **distributed transmission line theory** (Parts VIII–IX) is required.

> **Practical check:** For a $1\,\text{ns}$ edge on FR-4, $l_\text{crit} \approx 2.8\,\text{cm}$. For a $100\,\text{ps}$ edge, $l_\text{crit} \approx 2.8\,\text{mm}$. At low frequencies, even a 10 cm trace still looks like a lumped parasitic $R + j\omega L$ in series and $C$ to ground (`EFE L3`).

## 1.2 Fundamental Elements

| Element | Terminal Equation ($t$-domain) | Energy Stored / Power | Notes |
|---|---|---|---|
| Resistor $R$ | $v = iR,\quad i = Gv$ ($G = 1/R$) | $p = vi = i^2R = v^2/R$ (dissipated) | Linear, bilateral |
| Capacitor $C$ | $i = C\dfrac{dv}{dt},\quad v(t)=v(t_0)+\dfrac{1}{C}\displaystyle\int_{t_0}^{t}i(\tau)\,d\tau$ | $E_C = \dfrac{1}{2}Cv^2$ | Blocks DC; $v_C$ continuous |
| Inductor $L$ | $v = L\dfrac{di}{dt},\quad i(t)=i(t_0)+\dfrac{1}{L}\displaystyle\int_{t_0}^{t}v(\tau)\,d\tau$ | $E_L = \dfrac{1}{2}Li^2$ | Short at DC; $i_L$ continuous |
| Indep. voltage source | $v = v_s(t)$, arbitrary $i$ | $p = v_s i$ | Ideal $R_\text{out} = 0$ |
| Indep. current source | $i = i_s(t)$, arbitrary $v$ | $p = v i_s$ | Ideal $R_\text{out} = \infty$ |
| Controlled sources | VCVS ($A v_x$), VCCS ($g_m v_x$), CCCS ($\beta i_x$), CCVS ($r_m i_x$) | Linear active models | Core of BJT, MOS, op-amp models |

**Dependent sources** appear everywhere in `AED`:
- BJT small-signal: CCCS $\beta i_b$ or VCCS $g_m v_{be}$ (`AED L10`).
- MOSFET small-signal: VCCS $g_m v_{gs}$ + body-effect $g_{mb} v_{bs}$ (`AED L13–L14`).
- Op-amp macromodel: VCCS $g_m v_{id}$ driving RC dominant pole + VCVS buffer (`AED L30`).

## 1.3 Kirchhoff's Laws

- **KCL (Kirchhoff's Current Law):** At any closed boundary (node or supernode), algebraic sum of currents leaving equals zero:
  $$\sum_{k} i_k(t) = 0$$
  *(Conservation of charge; fails only if displacement current outside the node isn't modeled as parasitic capacitance.)*
- **KVL (Kirchhoff's Voltage Law):** Around any closed loop, algebraic sum of voltage drops equals zero:
  $$\sum_{k} v_k(t) = 0$$
  *(Conservative electric field; fails when a changing magnetic flux threads the loop: $\oint \mathbf{E}\cdot d\mathbf{l} = -d\Phi_B/dt$. That exact loop term is what creates ground bounce, inductive crosstalk, and switching EMI in `EFE L3, L10, L13`!)*

## 1.4 Nodal Analysis & Modified Nodal Analysis (MNA)

**Standard Nodal Analysis** (pick one reference node = ground $0$):
1. Label all remaining $N-1$ node voltages $v_1, \dots, v_{N-1}$.
2. Write KCL at every non-reference node in terms of node voltages: $G\mathbf{v} = \mathbf{i}_s$.
3. **Voltage sources / supernode:** If a voltage source connects node $a$ to node $b$ (neither grounded), combine $\{a,b\}$ into a **supernode**: write one KCL summing currents leaving the entire closed surface around $a$ and $b$, and add the constraint equation $v_a - v_b = V_s$.
4. **Dependent sources:** Express the controlling variable ($v_x$ or $i_x$) in terms of node voltages and substitute into the KCL equations.

In matrix form for a resistive network without floating voltage sources:

$$\mathbf{Y}\mathbf{v} = \mathbf{i}_s$$

where diagonal $Y_{kk}$ is the sum of conductances connected to node $k$, and off-diagonal $Y_{kj} = -G_{kj}$ is minus the conductance directly between nodes $k$ and $j$.

**Modified Nodal Analysis (MNA)** is what **ngspice** actually runs: it augments the node voltage vector $\mathbf{v}$ with branch currents through voltage sources and inductors, allowing arbitrary ideal voltage sources, op-amps, and controlled sources directly.

## 1.5 Mesh / Loop Analysis

For **planar** circuits (no crossing wires):
1. Assign clockwise mesh currents $i_1, \dots, i_M$ to each inner window.
2. Write KVL around each mesh: $\mathbf{Z}\mathbf{i} = \mathbf{v}_s$.
3. **Current source / supermesh:** If a current source sits on a shared edge between meshes $a$ and $b$, erase it to form a **supermesh**, write KVL around the outer boundary, and add the constraint $i_a - i_b = I_s$.

**When to choose which:** Nodal analysis usually wins for analog/IC circuits (transistor nodes, parallel elements, ngspice comparison). Mesh analysis wins for series RLC loops, transformers, and cable/return-path loops.

## 1.6 Series, Parallel, Dividers & Star–Delta ($Y$-$\Delta$)

- **Series:** $Z_\text{eq} = \sum Z_k$ (admittances add in parallel).
- **Parallel:** $Y_\text{eq} = \sum Y_k \implies Z_\text{eq} = \left(\sum 1/Z_k\right)^{-1}$. For two branches: $Z_1 \parallel Z_2 = \dfrac{Z_1 Z_2}{Z_1 + Z_2}$.
  - *Duals for C:* Series caps combine like parallel resistors; parallel caps add directly.
- **Voltage divider** (unloaded!):
  $$V_\text{out} = V_\text{in}\frac{Z_2}{Z_1 + Z_2}$$
- **Current divider** (two branches):
  $$I_1 = I_\text{tot}\frac{Z_2}{Z_1 + Z_2} = I_\text{tot}\frac{Y_1}{Y_1 + Y_2}$$
- **Star–Delta ($Y$-$\Delta$) Transformation** (essential for bridges, attenuators, 3-phase loads, and PCB resistor networks):

```
      a                 a
      |                / \
     Z1             Zab   Zca
      |              /     \
  b--Z2--o--Z3--c   b--Zbc--c
   (Star / Y)       (Delta / Δ)
```

$$\Delta \to Y:\quad Z_1 = \frac{Z_{ab}Z_{ca}}{Z_{ab}+Z_{bc}+Z_{ca}},\quad Z_2 = \frac{Z_{ab}Z_{bc}}{\Sigma Z_\Delta},\quad Z_3 = \frac{Z_{bc}Z_{ca}}{\Sigma Z_\Delta}$$

$$Y \to \Delta:\quad Z_{ab} = \frac{Z_1Z_2 + Z_2Z_3 + Z_3Z_1}{Z_3},\quad Z_{bc} = \frac{\Sigma Z_i Z_j}{Z_1},\quad Z_{ca} = \frac{\Sigma Z_i Z_j}{Z_2}$$

Symmetric shortcut: $Z_\Delta = 3 Z_Y$.

## 1.7 Worked Example — Loaded Voltage Divider with ADC Leakage (`EFE L1` / `L15`)

A $12\,\text{V}$ rail feeds an ADC pin via $R_1 = 30\,\text{k}\Omega$ (top), $R_2 = 10\,\text{k}\Omega$ (bottom). The ADC input draws $I_\text{leak} = 1\,\mu\text{A}$ into the pin (or equivalently loads the node with $R_L$).

**Nodal analysis at `v_adc`:**
$$\frac{v_\text{adc} - 12}{30\text{k}} + \frac{v_\text{adc}}{10\text{k}} + 1\,\mu\text{A} = 0$$
Multiply by $30\text{k}$:
$$(v_\text{adc} - 12) + 3v_\text{adc} + 0.03 = 0 \implies 4v_\text{adc} = 11.97 \implies v_\text{adc} = 2.9925\,\text{V}$$
- Unloaded divider: $12 \times 10/(30+10) = 3.0000\,\text{V}$.
- Error: $-7.5\,\text{mV}$ ($= -I_\text{leak} R_\text{th}$ where $R_\text{th} = 30\text{k}\parallel 10\text{k} = 7.5\,\text{k}\Omega$).
- On a 12-bit, $3.3\,\text{V}$ ADC ($1\,\text{LSB} = 0.806\,\text{mV}$), that single microamp creates **9.3 LSBs of error**!

---

# Part II — Network Theorems & Linear Equivalence

All theorems below apply to **linear** circuits (linear R, L, C, independent and linear dependent sources). Nonlinear parts (diodes, BJTs, MOSFETs) must first be **linearized** around a DC operating point ($Q$-point) for small-signal analysis (`AED L5, L10, L13`).

## 2.1 Superposition

In a linear circuit with multiple independent sources, any voltage or current response equals the algebraic sum of the responses caused by each independent source acting alone:
- **Turn off** an independent **voltage source** $\to$ replace with a **short circuit** ($v=0$).
- **Turn off** an independent **current source** $\to$ replace with an **open circuit** ($i=0$).
- **NEVER** turn off dependent sources; keep them active in every sub-circuit!

> **Trap:** Superposition does **NOT** apply to power ($P = v^2/R$ is quadratic). Compute total $v$ or $i$ first, then compute $P$. (Exception: uncorrelated noise powers or orthogonal Fourier harmonics at different frequencies *do* add in power/mean-square.)

Used heavily in:
- Difference amplifiers & offset analysis (`AED L24, L31`, `EFE L17`)
- Rail + signal ripple (PSRR) analysis (`AED L29`, `EFE L12`)
- Bias + small-signal separation (`AED L9–L10, L13`)

## 2.2 Source Transformation

A practical voltage source ($V_s$ in series with $Z_s$) and a practical current source ($I_s$ in parallel with $Z_s$) are **externally identical** at terminals $a$-$b$ when:

$$V_s = I_s Z_s \qquad \Longleftrightarrow \qquad I_s = \frac{V_s}{Z_s}$$

*(Internal power dissipation inside $Z_s$ is NOT equal—do not use source transformation to find the internal power loss of $Z_s$.)*

## 2.3 Thévenin & Norton Equivalents

Any linear two-terminal network (containing independent sources, dependent sources, and linear impedances) reduces at terminals $a$-$b$ to:
- **Thévenin:** $V_\text{th}$ in series with $Z_\text{th}$.
- **Norton:** $I_N$ in parallel with $Z_N = Z_\text{th}$, where $I_N = V_\text{th}/Z_\text{th}$.

**Three ways to find $Z_\text{th}$:**

| Case | Method |
|---|---|
| No dependent sources | Deactivate all independent sources ($V\to$ short, $I\to$ open), simplify series/parallel to find $Z_\text{eq}$. |
| General (independent + dependent) | Compute open-circuit voltage $V_{oc}$ and short-circuit current $I_{sc}$: $Z_\text{th} = V_{oc}/I_{sc}$. *(Fails if $V_{oc}=I_{sc}=0$, e.g., pure dependent network.)* |
| **Test-source method** (gold standard for `AED`!) | Deactivate all independent sources, keep dependent sources active, attach a test voltage $V_t$ (or current $I_t$) at the port, compute $I_t$ (or $V_t$): $Z_\text{th} = V_t / I_t$. |

> **Why this matters:** Every output-resistance derivation in `AED`—emitter follower (L18), BJT cascode (L19), MOSFET cascode (L21), current mirrors (L16), folded-cascode OTA (L26)—uses the **test-source method**! A common mistake is thinking $R_\text{out}$ of a BJT cascode is $\infty$; the test source immediately reveals the $r_o$ and $\beta r_o$ limits.

## 2.4 Maximum Power Transfer

Given a source $(V_\text{th}, Z_\text{th} = R_\text{th} + jX_\text{th})$ driving load $Z_L = R_L + jX_L$:
- **Purely resistive (DC):** Maximum load power occurs at $R_L = R_\text{th}$, giving $P_{\max} = \dfrac{V_\text{th}^2}{4R_\text{th}}$ at **only 50% efficiency**.
- **Complex AC (conjugate match):** Maximum load power occurs at:
  $$Z_L = Z_\text{th}^* \quad \Longleftrightarrow \quad R_L = R_\text{th} \text{ and } X_L = -X_\text{th}$$
- **Resistive load on complex source:** Maximum power at $R_L = |Z_\text{th}| = \sqrt{R_\text{th}^2 + X_\text{th}^2}$.

**When NOT to use max power transfer:**
- **Power delivery / LDO / buck / PDN (`EFE L8, L12–L13`):** You want $R_\text{th} \ll R_L$ for high efficiency ($\eta \to 100\%$) and stiff voltage regulation.
- **Voltage sensing / op-amp input (`AED L31`, `EFE L15–L16`):** You want $R_L \gg R_\text{th}$ to avoid loading attenuation.
- **RF / high-speed lines (`AED L40`, `EFE L4, L9`):** You match $Z_L = Z_0$ (often $50\,\Omega$) to eliminate reflections *and* maximize power transfer from a weak antenna.

## 2.5 Millman's Theorem

For $N$ parallel branches $(V_k, Z_k)$ tied between a single node $v$ and ground:

$$v = \frac{\displaystyle\sum_{k=1}^{N} \frac{V_k}{Z_k}}{\displaystyle\sum_{k=1}^{N} \frac{1}{Z_k}} = \frac{\sum Y_k V_k}{\sum Y_k}$$

Fast shortcut for Thévenin voltage dividers, pull-up/pull-down reset networks, and R-2R/weighted summing nodes.

## 2.6 Reciprocity, Substitution & Tellegen's Theorem

- **Reciprocity:** In a linear, **bilateral, passive** network (no dependent sources, no active devices, no ferrites/isolators), moving an excitation from port 1 to port 2 yields the same transfer ratio: $Z_{21} = Z_{12}$, $Y_{21} = Y_{12}$, $S_{21} = S_{12}$. (Used to understand symmetrical passive filters, attenuators, and reciprocal antennas.)
- **Substitution:** Any branch carrying voltage $V_b$ and current $I_b$ may be replaced by an ideal voltage source $V_b$ or current source $I_b$ without changing the rest of the network.
- **Tellegen's Theorem:** $\sum_k v_k i_k = 0$ over all branches—conservation of instantaneous (and complex $S$) power. Best sanity check after solving a network or running ngspice!

## 2.7 Worked Example — Output Resistance with Dependent Source (`AED L14` / `L19`)

Find $R_\text{out}$ looking into the collector/drain of a transistor with intrinsic output resistance $r_o$, transconductance $g_m$, and degeneration resistor $R_S$ at the emitter/source (ignoring base current, i.e. MOSFET or high-$\beta$ BJT):

1. Short the gate/base (independent AC input $v_g = 0$).
2. Apply test voltage $v_t$ at the drain; let $i_t$ flow into the drain.
3. KCL at source node $s$: $i_t = v_s / R_S \implies v_s = i_t R_S$, so $v_{gs} = -v_s = -i_t R_S$.
4. Drain current is the sum of dependent current and $r_o$ current:
   $$i_t = g_m v_{gs} + \frac{v_t - v_s}{r_o} = -g_m R_S i_t + \frac{v_t - i_t R_S}{r_o}$$
5. Solve for $R_\text{out} = v_t / i_t$:
   $$R_\text{out} = r_o + R_S + g_m r_o R_S = r_o(1 + g_m R_S) + R_S \approx (g_m r_o) R_S$$

Source/emitter degeneration **multiplies** output resistance by roughly the intrinsic gain $g_m r_o$—the exact core equation of cascode stages (`AED L19, L21`) and cascode current mirrors (`AED L16`).

---

# Part III — Time-Domain Transients & Energy-Storage Networks

## 3.1 First-Order RC & RL Circuits

Any single-energy-storage linear network reduces (via Thévenin at the C or L terminals!) to a first-order ODE with **time constant**:

$$\tau_{RC} = R_\text{th} C, \qquad \tau_{RL} = \frac{L}{R_\text{th}}$$

For a step input or switch change at $t = 0$, the universal response for *any* voltage or current $x(t)$ is:

$$x(t) = x(\infty) + \big[x(0^+) - x(\infty)\big]\,e^{-t/\tau}, \qquad t \ge 0^+$$

**Key milestones of $1 - e^{-t/\tau}$:**

| $t/\tau$ | Fraction settled | Remaining error | Application |
|---|---|---|---|
| $0.693$ | $50.0\%$ | $50.0\%$ | Delay time $t_d = \tau\ln 2$ |
| $1.0$ | $63.2\%$ | $36.8\%$ | One time constant |
| $2.2$ | $10\%\to 90\%$ | — | **10–90% rise time:** $t_r \approx 2.197\tau \approx \dfrac{0.35}{f_{-3\text{dB}}}$ |
| $3.0$ | $95.0\%$ | $5.0\%$ | Rough settling |
| $4.6$ | $99.0\%$ | $1.0\%$ | 1% settling |
| $6.9$ | $99.9\%$ | $0.1\%$ | 10-bit ADC ($\approx 7\tau$) |
| $8.3$ | $99.976\%$ | $0.024\%$ | **12-bit ADC ½-LSB settling:** $t \ge (N+1)\tau\ln 2 \approx 9.01\tau$ (`EFE L15`!) |

- **RC low-pass** (output across $C$): $v_C(t) = V_s(1 - e^{-t/\tau})$ (`AED L1`, `EFE L2`).
- **RC high-pass** (output across $R$): $v_R(t) = V_s e^{-t/\tau}$ (`AED L2`). Also models AC-coupling droop: for pulse width $T_p \ll \tau$, fractional droop $\approx T_p/\tau$.
- **RL low-pass** (output across $R$): $v_R(t) = V_s(1 - e^{-t/\tau})$; **across $L$:** $v_L(t) = V_s e^{-t/\tau}$ (`AED L2`).

## 3.2 Continuity Rules & Inductive Kickback

In any circuit with **finite** voltages/currents (no impulses):
- **Capacitor voltage cannot jump instantaneously:** $v_C(0^+) = v_C(0^-)$. (An ideal switch connecting a voltage source straight to a cap creates an infinite current impulse—in reality, trace $R$ and $L$ limit inrush, `EFE L11, L20`.)
- **Inductor current cannot jump instantaneously:** $i_L(0^+) = i_L(0^-)$. (Opening a switch in series with a current-carrying inductor generates $v_L = L\,di/dt \to \infty$ until something breaks down or clamps it—relay flyback diode / Zener clamp in `EFE L6, L18`, and ground bounce in `EFE L3`!)

**RC pulse / switch-clamp energy rule:** Charging an ideal capacitor $C$ from $0$ to $V$ through *any* series resistor $R$ transfers $CV^2$ from the supply, stores $\frac{1}{2}CV^2$ in $C$, and **always dissipates $\frac{1}{2}CV^2$ in $R$**—independent of $R$! (Same math governs CMOS dynamic switching loss $P = f C V^2$ and MOSFET gate-drive loss $P_g = Q_g V_{gs} f_{sw}$ in `EFE L18`.)

## 3.3 Second-Order RLC Networks

Standard canonical form (characteristic equation $s^2 + 2\alpha s + \omega_0^2 = 0$):

$$\omega_0 = \frac{1}{\sqrt{LC}}, \qquad \zeta = \frac{\alpha}{\omega_0} = \frac{1}{2Q}$$

| Topology | $\alpha$ (nepers/s) | Quality factor $Q$ | Damping ratio $\zeta$ |
|---|---|---|---|
| **Series RLC** (`AED L3–L4`, `EFE L11`) | $\dfrac{R}{2L}$ | $\dfrac{1}{R}\sqrt{\dfrac{L}{C}} = \dfrac{\omega_0 L}{R} = \dfrac{1}{\omega_0 RC}$ | $\dfrac{R}{2}\sqrt{\dfrac{C}{L}}$ |
| **Parallel RLC** (`AED L36`, tank circuits) | $\dfrac{1}{2RC}$ | $R\sqrt{\dfrac{C}{L}} = \omega_0 RC = \dfrac{R}{\omega_0 L}$ | $\dfrac{1}{2R}\sqrt{\dfrac{L}{C}}$ |

**Three damping regimes** (roots $s_{1,2} = -\alpha \pm \sqrt{\alpha^2 - \omega_0^2}$):
1. **Overdamped** ($\zeta > 1$, $Q < 0.5$): two distinct negative real roots; slow monotonic response, no overshoot.
2. **Critically damped** ($\zeta = 1$, $Q = 0.5$): repeated real root $s = -\omega_0$; fastest response without overshoot.
3. **Underdamped** ($\zeta < 1$, $Q > 0.5$): complex conjugate roots $s = -\alpha \pm j\omega_d$, damped ringing frequency:
   $$\omega_d = \omega_0\sqrt{1 - \zeta^2}$$
   Unit-step response (standard low-pass $H(s) = \frac{\omega_0^2}{s^2 + 2\zeta\omega_0 s + \omega_0^2}$):
   $$v(t) = 1 - \frac{e^{-\zeta\omega_0 t}}{\sqrt{1-\zeta^2}}\sin\!\left(\omega_d t + \arccos\zeta\right)$$
   - **Percent overshoot:** $\%OS = 100\exp\!\left(-\dfrac{\pi\zeta}{\sqrt{1-\zeta^2}}\right)$ (e.g., $\zeta = 0.707$ Butterworth $\to 4.3\%$; $\zeta = 0.5 \to 16.3\%$; $\zeta = 0.1 \to 72.9\%$).
   - **Peak time:** $t_p = \pi / \omega_d$.
   - **2% settling time:** $t_s \approx 4 / (\zeta\omega_0)$.

> **Hot-plug trap (`EFE L11`):** Plugging a $24\,\text{V}$ supply into a low-ESR $100\,\mu\text{F}$ ceramic/polymer bank through a $1\,\mu\text{H}$, $0.1\,\Omega$ cable creates an underdamped series RLC ($\zeta \approx 0.5$); the board voltage rings well past $24\,\text{V}$—nearly **$2\times V_{in}$** for low cable resistance! Fix with TVS + damping (electrolytic ESR or NTC inrush limiter).

## 3.4 Higher-Order Networks: Open-Circuit Time Constants (OCT / TTC)

Directly referenced in `AED LESSON1-17.md` ("Hajimiri cross-check") for estimating the dominant $-3\,\text{dB}$ bandwidth of multi-capacitor circuits (like CE/CS amplifiers with $C_\pi, C_\mu, C_L$ in `AED L20`) *without* solving a full 3rd-order determinant:

$$\tau_{\text{dom}} \approx \sum_{i=1}^{N} R_{i0} C_i, \qquad f_H \approx \frac{1}{2\pi \sum_i R_{i0} C_i}$$

where $R_{i0}$ is the Thévenin resistance seen across capacitor $C_i$ with all independent sources turned off and **all other capacitors open-circuited**.
- **Strength:** Always gives a conservative lower bound on $f_H$, and immediately reveals *which* capacitor kills your bandwidth (usually $C_\mu$ multiplied by the Miller gain!).
- **Low-frequency dual (Short-Circuit Time Constants, SCT):** For coupling/bypass caps, $f_L \approx \dfrac{1}{2\pi}\sum_j \dfrac{1}{R_{j\infty} C_j}$, where all other caps are shorted.
- **Extension (Hajimiri's TTC / EET):** Adding zero terms via transfer constants gives the exact rational transfer function $H(s) = \dfrac{H_0 + \dots}{1 + b_1 s + b_2 s^2 + \dots}$.

---

# Part IV — Sinusoidal Steady-State (AC), Phasors & Power

## 4.1 Phasors, Impedance & Admittance

For steady-state sinusoidal excitation $v(t) = V_m\cos(\omega t + \phi) = \operatorname{Re}\!\left\{\mathbf{V} e^{j\omega t}\right\}$:

$$\frac{d}{dt} \longleftrightarrow j\omega, \qquad \int dt \longleftrightarrow \frac{1}{j\omega}$$

| Element | Impedance $Z = R + jX$ ($\Omega$) | Admittance $Y = G + jB$ (S) | Phase ($v$ relative to $i$) |
|---|---|---|---|
| Resistor $R$ | $R$ | $G = 1/R$ | $0^\circ$ |
| Capacitor $C$ | $\dfrac{1}{j\omega C} = -j\dfrac{1}{\omega C}$ | $j\omega C$ | $-90^\circ$ ($i$ leads $v$) |
| Inductor $L$ | $j\omega L$ | $\dfrac{1}{j\omega L} = -j\dfrac{1}{\omega L}$ | $+90^\circ$ ($v$ leads $i$) |

All DC rules (KCL, KVL, nodal, mesh, dividers, Thévenin/Norton, $Y$-$\Delta$) hold verbatim in phasor form with complex $Z$ and $Y$.

## 4.2 Real-World Non-Ideal Passive Models

Ideal $C$ and $L$ fail above a few MHz (`EFE L2, L8, L13`):

- **Real Capacitor:** $R_\text{ESR}$ + $L_\text{ESL}$ in series with $C$ (plus parallel leakage $R_p$).
  $$Z_C(j\omega) = R_\text{ESR} + j\!\left(\omega L_\text{ESL} - \frac{1}{\omega C}\right), \qquad f_\text{SRF} = \frac{1}{2\pi\sqrt{L_\text{ESL} C}}$$
  - Below $f_\text{SRF}$: capacitive ($-20\,\text{dB/dec}$).
  - At $f_\text{SRF}$: $|Z| = R_\text{ESR}$ (minimum).
  - Above $f_\text{SRF}$: **inductive** ($+20\,\text{dB/dec}$) — dominated by loop inductance, NOT capacitance!
  - Real MLCCs (X5R/X7R) lose 40–70% capacitance under DC bias (`EFE L8, L12`).
- **Real Inductor:** $(R_\text{DCR} + j\omega L)$ in parallel with inter-winding capacitance $C_p$.
  - Above $f_\text{SRF} = 1/(2\pi\sqrt{LC_p})$, an inductor acts like a **capacitor**!
  - Core saturation drops $L$ sharply above $I_\text{sat}$ (`EFE L13`).
- **Real Resistor:** $R$ with tiny series lead $L$ (~0.5–2 nH) and parallel end-cap $C_p$ (~0.05–0.5 pF).

## 4.3 RMS, AC Power & Waveform Math

For any periodic waveform $x(t)$ with period $T$:

$$X_\text{rms} = \sqrt{\frac{1}{T}\int_0^T x^2(t)\,dt}$$

| Waveform | RMS value | Where used |
|---|---|---|
| Sine $V_\text{pk}\sin(\omega t)$ | $V_\text{pk}/\sqrt{2} \approx 0.707\,V_\text{pk}$ | AC signals, THD, Class A/B/AB (`AED L27`) |
| DC + ripple $I_0 + \Delta I_\text{pp}$ (triangle) | $\sqrt{I_0^2 + \dfrac{\Delta I_\text{pp}^2}{12}}$ | Buck/boost inductor & output cap heating (`EFE L13`) |
| Square wave (duty $D$, peak $I$) | $I\sqrt{D}$ | MOSFET conduction loss $I_\text{rms}^2 R_{DS(on)}$ (`EFE L13`) |
| Buck input cap AC current | $I_\text{out}\sqrt{D(1-D)}$ | Hot-loop capacitor selection (`EFE L13`) |
| Sum of orthogonal harmonics/noise | $\sqrt{X_0^2 + X_1^2 + X_2^2 + \dots}$ | Power, THD, noise budget (`EFE L15–L16`) |

**Complex AC Power:** $\mathbf{S} = \mathbf{V}_\text{rms}\mathbf{I}_\text{rms}^* = P + jQ = |\mathbf{S}|e^{j\theta}$
- Real (average) power: $P = V_\text{rms}I_\text{rms}\cos\theta$ (W)
- Reactive power: $Q = V_\text{rms}I_\text{rms}\sin\theta$ (VAR)
- Apparent power: $|\mathbf{S}| = V_\text{rms}I_\text{rms}$ (VA)
- Power factor: $\text{PF} = \cos\theta = P/|\mathbf{S}|$ (for pure sinusoids).

## 4.4 Decibels, Dynamic Range & Electronic Noise

- **Thermal (Johnson–Nyquist) noise** of resistor $R$ over bandwidth $B$:
  $$v_{n,\text{rms}} = \sqrt{4k_B T R B}, \qquad e_n = \sqrt{4k_B T R}\ \left(\text{V}/\sqrt{\text{Hz}}\right)$$
  At $T = 300\,\text{K}$ ($4k_B T = 1.656\times 10^{-20}\,\text{J}$): a **$1\,\text{k}\Omega$** resistor has $e_n \approx 4.07\,\text{nV}/\sqrt{\text{Hz}}$; a **$10\,\text{k}\Omega$** resistor has $12.9\,\text{nV}/\sqrt{\text{Hz}}$.
- **Noise bandwidth** of a 1st-order low-pass filter with $-3\,\text{dB}$ frequency $f_c$:
  $$B_n = \frac{\pi}{2}f_c \approx 1.57\,f_c$$
- **Shot noise** (PN junction, collector/base current): $i_{n,\text{rms}} = \sqrt{2qIB}$.
- **Flicker ($1/f$) noise:** power spectral density $\propto 1/f$; dominates below corner frequency $f_\text{corner}$ (relevant in precision sensor amps, `EFE L16`, `AED L29`).
- **Quantization noise & ideal ADC SNR** (`EFE L15`):
  $$\text{SNR}_\text{ideal} = 6.02\,N + 1.76\ \text{dB}, \qquad \text{ENOB} = \frac{\text{SINAD} - 1.76}{6.02}$$
- **Total Harmonic Distortion (THD):**
  $$\text{THD} = \frac{\sqrt{V_2^2 + V_3^2 + V_4^2 + \dots}}{V_1}$$

## 4.5 Differential-Mode & Common-Mode Decomposition

Any two-wire pair $(v_+, v_-)$ decomposes uniquely into differential-mode (DM) and common-mode (CM) parts:

$$v_d = v_+ - v_-, \qquad v_c = \frac{v_+ + v_-}{2} \qquad \Longleftrightarrow \qquad v_+ = v_c + \frac{v_d}{2},\quad v_- = v_c - \frac{v_d}{2}$$

For a differential amplifier / op-amp / in-amp with output $v_\text{out} = A_d v_d + A_{cm} v_c$:

$$\text{CMRR} = \left|\frac{A_d}{A_{cm}}\right|, \qquad \text{CMRR}_\text{dB} = 20\log_{10}\left|\frac{A_d}{A_{cm}}\right|$$

$$\text{PSRR}_\text{dB} = 20\log_{10}\left|\frac{A_d}{A_{dd}}\right| \quad \text{(or } 20\log_{10}\left|\frac{\Delta V_\text{supply}}{\Delta V_\text{os}}\right| \text{ input-referred)}$$

**Resistor-mismatch CMRR limit (`AED L24, L31`, `EFE L17`):** For a 4-resistor difference amplifier of ideal gain $G = R_2/R_1$ and worst-case fractional resistor mismatch $\varepsilon$ (e.g. $0.01$ for 1%):

$$\text{CMRR}_{\min} \approx \frac{G + 1}{4\varepsilon}$$

*Example:* With $G = 1$ and 1% resistors ($\varepsilon = 0.01$), $\text{CMRR} \approx 2/0.04 = 50 \to \mathbf{34\,\text{dB}}$ worst case—no matter how expensive your op-amp is! Use 0.1% matched arrays or a dedicated current-sense amp (INA240) for high-side shunt sensing (`EFE L17`).

---

# Part V — Laplace ($s$-Domain), Fourier & Network Functions

## 5.1 Laplace Transform Essentials

$$\mathcal{L}\{f(t)\} = F(s) = \int_{0^-}^{\infty} f(t)e^{-st}\,dt, \qquad s = \sigma + j\omega$$

| Time Domain | $s$-Domain | Element with Initial Conditions |
|---|---|---|
| $\delta(t)$ | $1$ | Capacitor: $Z_C = \dfrac{1}{sC}$ in series with $\dfrac{v_C(0^-)}{s}$ |
| $u(t)$ | $1/s$ | Inductor: $Z_L = sL$ in series with $-L\,i_L(0^-)$ |
| $e^{-at}u(t)$ | $\dfrac{1}{s+a}$ | Differentiation: $sF(s) - f(0^-)$ |
| $t e^{-at}u(t)$ | $\dfrac{1}{(s+a)^2}$ | Integration: $\dfrac{F(s)}{s} + \dfrac{f^{-1}(0^-)}{s}$ |
| $\sin(\omega t)u(t)$ | $\dfrac{\omega}{s^2+\omega^2}$ | **Initial Value Theorem:** $f(0^+) = \lim_{s\to\infty} sF(s)$ |
| $\cos(\omega t)u(t)$ | $\dfrac{s}{s^2+\omega^2}$ | **Final Value Theorem:** $f(\infty) = \lim_{s\to 0} sF(s)$ *(only if all poles of $sF(s)$ lie in LHP!)* |

## 5.2 Transfer Functions, Poles & Zeros

For a linear time-invariant (LTI) network with zero initial conditions:

$$H(s) = \frac{Y(s)}{X(s)} = K\frac{(s - z_1)(s - z_2)\cdots(s - z_m)}{(s - p_1)(s - p_2)\cdots(s - p_n)}$$

- **Poles** ($p_k$, roots of denominator): govern natural response $e^{p_k t}$ and **stability**.
  - Left-half plane ($\operatorname{Re}(p_k) < 0$): decaying (BIBO stable).
  - Imaginary axis ($\operatorname{Re}(p_k) = 0$): sustained oscillation (marginally stable).
  - Right-half plane ($\operatorname{Re}(p_k) > 0$): exponentially growing (unstable).
- **Zeros** ($z_k$, roots of numerator): block specific complex frequencies and shape phase/step overshoot.
- **Right-Half-Plane (RHP) Zero** ($s = +\omega_z$): gives **+20 dB/dec** magnitude boost *just like an LHP zero*, **BUT** adds **−90° of phase lag** *just like a pole*! It is non-minimum-phase and cannot be simply canceled by a pole. Where you meet it:
  1. **Miller compensation** in two-stage op-amps (`AED L25, L28`): $z_1 = +g_{m2}/C_C$ → canceled/pushed left with nulling resistor $R_Z$!
  2. **Boost/flyback converters in CCM** (`EFE L13`): $f_\text{RHPZ} = \dfrac{R_L (1-D)^2}{2\pi L}$ → caps loop bandwidth to $\lesssim f_\text{RHPZ}/4$!
- **ESR Zero (`AED L1 P5`, `EFE L8, L12`):** Capacitor ESR creates an LHP zero at $f_z = \dfrac{1}{2\pi R_\text{ESR} C}$ (adds $+20\,\text{dB/dec}$ and $+90^\circ$ phase lead—crucial for LDO stability!).

## 5.3 Bode Plot Asymptotic Rules

Substitute $s = j\omega$ and factor into standard normalized form $(1 + j\omega/\omega_0)$:

| Factor | Magnitude slope change at $\omega_0$ | Phase contribution ($0.1\omega_0 \to \omega_0 \to 10\omega_0$) |
|---|---|---|
| Constant $K$ | Flat at $20\log_{10}|K|$ dB | $0^\circ$ ($K>0$) or $\pm 180^\circ$ ($K<0$) |
| Pole at origin $1/s$ (integrator) | $-20\,\text{dB/dec}$ everywhere | $-90^\circ$ everywhere |
| Zero at origin $s$ (differentiator) | $+20\,\text{dB/dec}$ everywhere | $+90^\circ$ everywhere |
| Real LHP pole $\dfrac{1}{1+s/\omega_p}$ | $-20\,\text{dB/dec}$ (actually $-3\,\text{dB}$ at $\omega_p$) | $0^\circ \to -45^\circ \to -90^\circ$ |
| Real LHP zero $(1+s/\omega_z)$ | $+20\,\text{dB/dec}$ (actually $+3\,\text{dB}$ at $\omega_z$) | $0^\circ \to +45^\circ \to +90^\circ$ |
| **Real RHP zero $(1-s/\omega_z)$** | $+20\,\text{dB/dec}$ | $0^\circ \to -45^\circ \to -90^\circ$ (lag!) |
| Complex LHP pole pair $\dfrac{1}{1+2\zeta(s/\omega_0)+(s/\omega_0)^2}$ | $-40\,\text{dB/dec}$; peak $\approx 20\log_{10} Q$ if $Q>0.707$ | $0^\circ \to -90^\circ \to -180^\circ$ (sharper for high $Q$) |

**Octave conversion:** $20\,\text{dB/decade} \approx 6.02\,\text{dB/octave}$.

**Group delay:** $\tau_g(\omega) = -\dfrac{d\phi(\omega)}{d\omega}$. Constant group delay (linear phase, e.g., Bessel filter) preserves pulse shape without ringing.

## 5.4 Fourier Series, Fourier Transform, FFT & Aliasing

Any periodic signal of fundamental frequency $f_0 = 1/T_0$ decomposes into harmonics:

$$x(t) = a_0 + \sum_{n=1}^{\infty}\big[a_n\cos(n\omega_0 t) + b_n\sin(n\omega_0 t)\big]$$

**Key EMC / Signal-Integrity Fourier facts:**
- **Ideal square wave** (50% duty, amplitude $A$): only odd harmonics $n = 1, 3, 5, \dots$, falling at $1/n$ ($-20\,\text{dB/dec}$).
- **Trapezoidal clock** (pulse width $\tau$, rise time $t_r$): envelope is flat below $f_1 = \frac{1}{\pi\tau}$, rolls off at **$-20\,\text{dB/dec}$** between $f_1$ and $f_\text{knee} = \frac{1}{\pi t_r}$, and rolls off at **$-40\,\text{dB/dec}$** above $f_\text{knee}$!
  - *Takeaway (`EFE L4, L10, L19`):* **Edge rate ($t_r$), not clock frequency, drives reflections, crosstalk, and radiated EMI.**
- **Spectral envelope rule of thumb:** Significant signal energy extends to $f_\text{BW} \approx 0.35 / t_r$ (for a 1-pole RC edge) up to $0.5 / t_r$ (for fast digital edges).
- **Nyquist–Shannon Sampling Theorem (`EFE L15–L16`):** To reconstruct a band-limited signal with max frequency $f_{\max}$ without aliasing, sample at $f_s > 2 f_{\max}$. Any frequency component $f$ folds into $[0, f_s/2]$ at:
  $$f_\text{alias} = \big|f - k f_s\big| \quad \text{for the integer } k \text{ putting } f_\text{alias} \in [0, f_s/2]$$
- **Practical FFT trap (`EFE L13, L15`):** ngspice uses adaptive variable time steps. Always **resample onto a uniform grid** before running `numpy.fft.rfft`, and apply a window (Hann/Blackman) if the capture is not an exact integer number of cycles!

---

# Part VI — Resonance, Filters, Bridges & Coupled Networks

## 6.1 Series & Parallel Resonance

At resonance, inductive and capacitive reactances cancel ($\omega_0 L = 1/\omega_0 C$):

$$\omega_0 = \frac{1}{\sqrt{LC}}, \qquad f_0 = \frac{1}{2\pi\sqrt{LC}}$$

**Energy definition of quality factor $Q$** (universal across RLC, crystals, LC tanks, cavities):

$$Q = 2\pi\frac{\text{Peak energy stored}}{\text{Energy dissipated per cycle}} = \frac{f_0}{\text{BW}_{-3\text{dB}}}$$

| Property at $f_0$ | Series RLC (`AED L3`) | Parallel RLC (`AED L36, L40`) |
|---|---|---|
| Impedance $Z(\omega_0)$ | Minimum: $R$ | Maximum: $R_p$ |
| Current / Voltage magnification | $V_C = V_L = Q V_\text{in}$ (watch capacitor voltage rating!) | $I_C = I_L = Q I_\text{in}$ |
| Quality factor $Q$ | $\dfrac{\omega_0 L}{R} = \dfrac{1}{R}\sqrt{\dfrac{L}{C}}$ | $\dfrac{R_p}{\omega_0 L} = R_p\sqrt{\dfrac{C}{L}}$ |
| $-3\,\text{dB}$ bandwidth | $\text{BW} = f_0 / Q = \dfrac{R}{2\pi L}$ | $\text{BW} = f_0 / Q = \dfrac{1}{2\pi R_p C}$ |

## 6.2 Anti-Resonance & Filter Damping (`EFE L8, L11, L20`)

**Two parallel bypass caps (PDN anti-resonance):** Above its SRF, bulk cap $C_b$ looks inductive ($L_b$); below its SRF, ceramic cap $C_c$ looks capacitive. They form a **parallel resonant tank** whose impedance *spikes* sharply when ESR is low:

$$f_{ar} \approx \frac{1}{2\pi\sqrt{L_b C_c}}, \qquad Z_\text{peak} \approx \frac{L_b}{C_c R_\text{total}}$$

*Fixes:* Add controlled ESR (electrolytic/tantalum damping cap in parallel), insert intermediate decade values carefully (verify in AC sweep—blindly placing 10 µF + 1 µF + 100 nF can create *two* peaks!), or reduce loop inductance $L_b$.

**Input $\pi$/LC filter damping (Middlebrook criterion for buck converters, `EFE L13, L20`):** A buck regulator acts as a **negative incremental input resistance** at DC: $R_{in,\text{buck}} = -V_{in}^2 / P_{in}$. If an undamped input LC filter has output impedance peak $|Z_{o,\text{filter}}|$ approaching $|R_{in,\text{buck}}|$, the system oscillates!
- Rule of thumb: keep $|Z_{o,\text{filter}}| \ll |R_{in,\text{buck}}|$ (at least $6$–$10\times$ lower).
- Characteristic impedance of filter: $Z_0 = \sqrt{L/C}$. Optimal damping uses a shunt $R_d$-$C_d$ branch with $C_d \ge 4C$ and $R_d \approx Z_0$.

## 6.3 Quartz Crystal Motional Model (`EFE L5, L14`)

A quartz crystal is modeled by the **Butterworth–Van Dyke (BVD)** network: a series motional arm ($L_m, C_m, R_m$) in parallel with package shunt capacitance $C_0$.

```
         +--[ Lm ]--[ Cm ]--[ Rm ]--+
  o------+                          +------o
         +----------[ C0 ]----------+
```

- **Series resonance** (lowest $|Z| = R_m$): $f_s = \dfrac{1}{2\pi\sqrt{L_m C_m}}$
- **Parallel (anti-) resonance** (highest $|Z|$): $f_p = f_s\sqrt{1 + \dfrac{C_m}{C_0}} \approx f_s\!\left(1 + \dfrac{C_m}{2C_0}\right)$
- **With external load capacitance $C_L$** (Pierce oscillator: $C_L = \dfrac{C_1 C_2}{C_1 + C_2} + C_\text{stray}$):
  $$f_L \approx f_s\left(1 + \frac{C_m}{2(C_0 + C_L)}\right), \qquad \text{Pulling} \approx -\frac{C_m}{2(C_0 + C_L)^2}\ \text{(ppm/pF)}$$
- **Startup criterion (negative resistance):** Inverter + feedback must present $|{-R}| \ge 5\times \text{ESR}_{\max}$ (3×–5× rule). Drive level: $P_D = \text{ESR}\cdot I_\text{rms}^2 \le P_{D,\max}$ (often 100 µW–500 µW).

## 6.4 Passive & Active Filter Topologies (`AED L32–L33, L35`, `EFE L16, L29`)

**Classic 2nd-order filter responses** (for $H_{LP}(s) = \frac{\omega_0^2}{s^2 + (\omega_0/Q)s + \omega_0^2}$):

| Approximation | $Q$ ($\zeta$) | Magnitude | Phase / Step |
|---|---|---|---|
| **Bessel** | $0.577$ ($0.866$) | Soft rolloff | Maximally flat group delay, ~0.4% overshoot |
| **Butterworth** | $0.707$ ($0.707$) | Maximally flat passband ($-3\,\text{dB}$ at $f_0$) | Good compromise, 4.3% overshoot |
| **Chebyshev (0.5 dB)** | $0.864$ ($0.579$) | Steeper transition, passband ripple | Higher ringing |
| **Critically damped** | $0.500$ ($1.000$) | Two real poles | Zero overshoot |

**Sallen–Key equal-component (`AED L33`):**
- Low-pass ($R_1=R_2=R$, $C_1=C_2=C$, gain $K = 1 + R_f/R_g$):
  $$H(s) = \frac{K}{1 + s(3-K)RC + s^2 R^2 C^2}, \qquad f_0 = \frac{1}{2\pi RC}, \qquad Q = \frac{1}{3-K}$$
  - $K = 1.586 \implies Q = 0.707$ (Butterworth). $K \to 3 \implies Q \to \infty$ (oscillates!).
- Band-pass: $f_0 = \dfrac{\sqrt{2}}{2\pi RC}$, $Q = \dfrac{\sqrt{2}}{4-K}$, peak gain $= \dfrac{KQ}{\sqrt{2}}$.
- **Finite GBW rule:** Keep $f_0 \le \text{UGF}/10$ (or for high $Q$, $\text{UGF} \ge 10\,Q\,f_0$); otherwise loop gain collapses, shifting $f_0$ down and distorting $Q$.

**Sensitivity definition:** Measures how much a parameter $y$ ($f_0$ or $Q$) drifts for a fractional change in component $x$:

$$S_x^y = \frac{\partial y / y}{\partial x / x} = \frac{x}{y}\frac{\partial y}{\partial x}$$

For Sallen–Key low-pass, $S_K^Q = \dfrac{K}{3-K} = KQ - 1$, which blows up at high $Q$ (use MFB or state-variable topologies for high $Q$).

**PLL lag-lead loop filter (`AED L35`):** Series $R_2$-$C_2$ in parallel with $C_1$: creates a zero at $\omega_z = 1/(R_2 C_2)$ for phase margin and a higher pole at $\omega_p = (C_1+C_2)/(R_2 C_1 C_2)$ to suppress charge-pump ripple.

## 6.5 Bridge & RC Oscillator Networks (`AED L36, L38`, `EFE L16`)

- **Wheatstone Bridge (`EFE L16`):** Balanced when $R_1 R_4 = R_2 R_3$. For four nominal $R$ resistors with one active strain gauge $R + \Delta R$:
  $$V_\text{diff} = V_\text{exc}\left(\frac{R+\Delta R}{2R+\Delta R} - \frac{1}{2}\right) = V_\text{exc}\frac{\Delta R}{4R + 2\Delta R} \approx V_\text{exc}\frac{\Delta R}{4R}$$
  *(Quarter-bridge; half-bridge doubles output, full-bridge gives $V_\text{exc}\Delta R/R$ and cancels temperature drift.)*
- **Wien Bridge (`AED L38`):** Series $RC$ in series with parallel $RC$ gives feedback factor $\beta(j\omega) = \dfrac{1}{3 + j(\omega RC - 1/\omega RC)}$. At $f_0 = \dfrac{1}{2\pi RC}$, $\angle\beta = 0^\circ$ and $\beta = 1/3$, so non-inverting gain $A_v = 1 + R_f/R_g \ge 3$ is required for startup.
- **RC Phase-Shift Ladder (`AED L38`):** Three identical cascaded $RC$ sections give $180^\circ$ phase shift at $f_0 = \dfrac{1}{2\pi RC\sqrt{6}}$ with attenuation $1/29$ (requiring inverting gain $\ge 29$) — *if unbuffered*; three buffered stages give $f_0 = \dfrac{\sqrt{3}}{2\pi RC}$ and attenuation $1/8$ (gain $\ge 8$).
- **Colpitts LC Oscillator (`AED L36`):** Parallel $L$ with capacitive divider $C_1, C_2$:
  $$f_0 = \frac{1}{2\pi\sqrt{L C_\text{eq}}}, \qquad C_\text{eq} = \frac{C_1 C_2}{C_1 + C_2}, \qquad \text{startup: } g_m R_p \ge \frac{C_1}{C_2}\text{ (or } C_2/C_1\text{)}$$
  *(Feedback ratio set by capacitive tap; avoids tapped inductors.)*

## 6.6 Mutual Inductance, Transformers & Common-Mode Chokes

Two magnetically coupled coils obey the **dot convention** (current *entering* dotted terminal of one coil induces a voltage positive at the dotted terminal of the other):

$$v_1 = L_1\frac{di_1}{dt} + M\frac{di_2}{dt}, \qquad v_2 = M\frac{di_1}{dt} + L_2\frac{di_2}{dt}$$

with **coupling coefficient** $k = \dfrac{M}{\sqrt{L_1 L_2}}$, $0 \le k \le 1$.

- **Ideal transformer** ($k=1$, $L_1, L_2 \to \infty$, turns ratio $n = N_1/N_2$):
  $$\frac{V_1}{V_2} = n, \qquad \frac{I_1}{I_2} = \frac{1}{n}, \qquad Z_\text{in} = n^2 Z_L$$
  *(Impedance reflection scales by $n^2$—used in RF matching, isolated DC-DC, and audio output stages.)*
- **Non-ideal transformer:** Leakage inductance $L_\ell = (1-k)L$ causes switching spikes when driving MOSFETs/diodes; magnetizing inductance $L_m = kL$ draws magnetizing current and stores energy (used intentionally in flyback converters!).
- **Common-Mode Choke (CMC):** Two identical windings on one core (`EFE L30–L31`, USB/Ethernet/CAN):
  - **Differential currents** flow in opposite directions → fluxes cancel → sees only tiny leakage inductance $L_\ell$ (signal passes freely).
  - **Common-mode currents** flow in the *same* direction → fluxes add → sees high impedance $j\omega(L + M) \approx 2j\omega L$ (blocks EMI/CM noise!).

## 6.7 Three-Phase Network Basics (`EFE L22, L24`)

For a balanced 3-phase system (phases $A, B, C$ displaced by $120^\circ$):
- **Star (Wye, $Y$):** $I_L = I_\phi$, $V_L = \sqrt{3}\,V_\phi$ (line leads phase by $30^\circ$). Neutral current $= 0$ if balanced.
- **Delta ($\Delta$):** $V_L = V_\phi$, $I_L = \sqrt{3}\,I_\phi$.
- **Power (both $Y$ and $\Delta$):** $P = \sqrt{3}\,V_L I_L \cos\theta = 3 V_\phi I_\phi \cos\theta$.
- **Phase-to-phase equivalence:** $Z_\Delta = 3 Z_Y$.
- **Inverter DC-link reference (`EFE L24`):** With sinusoidal PWM, max linear line-to-line RMS voltage is $V_{L,\text{rms}} = \dfrac{\sqrt{3}\,V_{bus}}{2\sqrt{2}} \approx 0.612\,V_{bus}$ (SPWM) or $\dfrac{V_{bus}}{\sqrt{2}} \approx 0.707\,V_{bus}$ (space-vector / 3rd-harmonic injection, $+15.5\%$ utilization).

---

# Part VII — Two-Port Networks, Feedback & Stability Theory

## 7.1 Classic Two-Port Parameters ($Z, Y, h, g, ABCD$)

A linear two-port network has port variables $(V_1, I_1)$ entering port 1 and $(V_2, I_2)$ entering port 2 (except $ABCD$, where $I_2'$ *exits* port 2 for easy cascading):

| Parameter | Defining Equations | Best Use Case |
|---|---|---|
| **$Z$ (Impedance)** | $V_1 = Z_{11}I_1 + Z_{12}I_2$, $V_2 = Z_{21}I_1 + Z_{22}I_2$ | Series-series feedback, T-networks |
| **$Y$ (Admittance)** | $I_1 = Y_{11}V_1 + Y_{12}V_2$, $I_2 = Y_{21}V_1 + Y_{22}V_2$ | Shunt-shunt feedback, nodal/high-freq BJT/MOS |
| **$h$ (Hybrid)** | $V_1 = h_{11}I_1 + h_{12}V_2$, $I_2 = h_{21}I_1 + h_{22}V_2$ | BJT datasheets ($h_{ie}, h_{re}, h_{fe}=\beta, h_{oe}$), series-shunt feedback |
| **$g$ (Inverse hybrid)** | $I_1 = g_{11}V_1 + g_{12}I_2$, $V_2 = g_{21}V_1 + g_{22}I_2$ | Shunt-series feedback |
| **$ABCD$ (Chain)** | $\begin{bmatrix} V_1 \\ I_1 \end{bmatrix} = \begin{bmatrix} A & B \\ C & D \end{bmatrix}\begin{bmatrix} V_2 \\ -I_2 \end{bmatrix}$ | **Cascading blocks & transmission lines:** $\mathbf{T}_\text{tot} = \mathbf{T}_1 \mathbf{T}_2 \cdots \mathbf{T}_n$ |

**Essential $ABCD$ building blocks** (multiply matrices to analyze any cascaded PCB/RF network!):
- Series impedance $Z$: $\begin{bmatrix} 1 & Z \\ 0 & 1 \end{bmatrix}$
- Shunt admittance $Y$: $\begin{bmatrix} 1 & 0 \\ Y & 1 \end{bmatrix}$
- Lossless transmission line ($Z_0, \beta l$): $\begin{bmatrix} \cos(\beta l) & jZ_0\sin(\beta l) \\ jY_0\sin(\beta l) & \cos(\beta l) \end{bmatrix}$
- Ideal transformer ($n:1$): $\begin{bmatrix} n & 0 \\ 0 & 1/n \end{bmatrix}$

## 7.2 Scattering ($S$) Parameters (`EFE L9`, `AED L40`)

At high frequencies, open/short circuits are hard to realize and oscillate active devices. **$S$-parameters** terminate ports in reference impedance $Z_0$ (usually $50\,\Omega$) and relate normalized incident ($a_k$) and reflected ($b_k$) power waves:

$$a_k = \frac{V_k + Z_0 I_k}{2\sqrt{Z_0}}, \qquad b_k = \frac{V_k - Z_0 I_k}{2\sqrt{Z_0}}, \qquad \begin{bmatrix} b_1 \\ b_2 \end{bmatrix} = \begin{bmatrix} S_{11} & S_{12} \\ S_{21} & S_{22} \end{bmatrix}\begin{bmatrix} a_1 \\ a_2 \end{bmatrix}$$

- **$S_{11}$:** Input reflection coefficient (with port 2 matched to $Z_0$). Equals $\Gamma_{in}$.
- **$S_{21}$:** Forward voltage transmission gain. On a $50\,\Omega$ source-to-$50\,\Omega$ load bench (`EFE L9`), $S_{21} = 2\,V_\text{out}/V_s$.
- **$S_{12}$:** Reverse isolation.
- **$S_{22}$:** Output reflection coefficient (with port 1 matched).
- **Return Loss:** $\text{RL} = -20\log_{10}|S_{11}|\ \text{(dB)}$ (positive number; higher = better match! $\text{RL} = 20\,\text{dB} \implies |S_{11}| = 0.1 \implies 1\%$ reflected power).
- **Insertion Loss:** $\text{IL} = -20\log_{10}|S_{21}|\ \text{(dB)}$.
- **Lossless passive constraint:** $|S_{11}|^2 + |S_{21}|^2 = 1$.
- **Shunt impedance $Z_s$ across a $Z_0$ line (`EFE L9` stub notch!):**
  $$S_{21} = \frac{2Z_s}{2Z_s + Z_0}, \qquad S_{11} = \frac{-Z_0}{2Z_s + Z_0}$$
- **Series impedance $Z_s$ in a $Z_0$ line:**
  $$S_{21} = \frac{2Z_0}{2Z_0 + Z_s}, \qquad S_{11} = \frac{Z_s}{2Z_0 + Z_s}$$

## 7.3 Miller's Theorem & Pole Splitting (`AED L20, L25`)

If an impedance $Z$ bridges two nodes whose voltage ratio is $A_v = V_2 / V_1$:

$$Z_1 = \frac{Z}{1 - A_v} \quad (\text{to ground at node 1}), \qquad Z_2 = \frac{Z}{1 - 1/A_v} \quad (\text{to ground at node 2})$$

For a **capacitor** $C_f$ across an inverting amplifier ($A_v = -|A_v|$):

$$C_\text{in,Miller} = C_f(1 + |A_v|), \qquad C_\text{out,Miller} = C_f\!\left(1 + \frac{1}{|A_v|}\right)$$

- **CE/CS bandwidth killer (`AED L20`):** $C_\mu$ (or $C_{gd}$) gets multiplied by $(1 + g_m R_L)$, pulling the input pole down sharply! (Cascode stages in `AED L19, L21` keep the voltage gain at the input transistor near $-1$, killing Miller multiplication.)
- **Miller compensation caveat (`AED L25`):** Miller's theorem is accurate at DC/midband but *misses* the feedforward path through $C_C$ at high frequency—which creates the **RHP zero** $z_1 = +g_{m2}/C_C$. Adding a series nulling resistor $R_Z$ moves the zero to:
  $$z_1 = \frac{1}{C_C(1/g_{m2} - R_Z)}$$
  - Choose $R_Z = 1/g_{m2}$: pushes zero to $\infty$ (eliminates it).
  - Choose $R_Z > 1/g_{m2}$: moves zero into LHP to cancel the second pole!

## 7.4 Feedback Theory & Impedance Modification (`AED L37`, `EFE L7`)

For a negative feedback loop with forward gain $A_{ol}(s)$ and feedback factor $\beta(s)$:

$$T(s) = A_{ol}(s)\beta(s) \quad \text{(loop gain)}, \qquad A_{cl}(s) = \frac{A_{ol}(s)}{1 + T(s)} \approx \frac{1}{\beta(s)} \quad (|T| \gg 1)$$

- **Sensitivity:** $\dfrac{dA_{cl}/A_{cl}}{dA_{ol}/A_{ol}} = \dfrac{1}{1 + T}$ (desensitivity factor $D = 1 + T$).
- **Gain-bandwidth tradeoff** (dominant-pole op-amp with open-loop $f_{p1}$ and $\text{UGF} = A_0 f_{p1}$):
  $$f_{-3\text{dB,cl}} \approx f_{p1}(1 + A_0 \beta) \approx \text{UGF} \cdot \beta = \frac{\text{UGF}}{\text{Noise Gain}}$$
  *(Note: For an inverting amplifier of signal gain $-R_f/R_g$, the **noise gain** is $A_n = 1 + R_f/R_g$, NOT $R_f/R_g$!)*
- **Blackman's Impedance Theorem:** Port impedance with feedback equals:
  $$Z_{cl} = Z_{ol}\frac{1 + T_\text{port-short}}{1 + T_\text{port-open}}$$
  - Voltage sensing (shunt sampling) **lowers** $Z_\text{out}$ by $(1+T)$.
  - Voltage mixing (series comparison, non-inverting) **raises** $Z_\text{in}$ by $(1+T)$.

## 7.5 Stability: Barkhausen, Nyquist, Phase Margin & Gain Margin

- **Barkhausen criterion** (necessary for steady-state oscillation, `AED L38`):
  $$|T(j\omega_0)| = 1 \quad \text{and} \quad \angle T(j\omega_0) = -180^\circ \text{ (i.e., total positive feedback phase } 0^\circ\text{)}$$
- **Stability margins** (measured on the loop gain $T(j\omega)$):
  - **Unity-gain frequency $\omega_u$:** where $|T(j\omega_u)| = 1$ ($0\,\text{dB}$).
  - **Phase Margin (PM):** $\text{PM} = 180^\circ + \angle T(j\omega_u)$. (Target $\ge 45^\circ$, ideal $\approx 60^\circ$–$65^\circ$ for crisp step response with ~5% overshoot. At $\text{PM} = 45^\circ$, overshoot $\approx 23\%$.)
  - **Phase-crossover frequency $\omega_{180}$:** where $\angle T(j\omega_{180}) = -180^\circ$.
  - **Gain Margin (GM):** $\text{GM} = -20\log_{10}|T(j\omega_{180})|\ \text{(dB)}$ (target $\ge 6$–$10\,\text{dB}$).
- **Important `AED` sign convention check (`LESSON18-25.md` L25 errata):**
  When simulating an *open-loop inverting* op-amp in ngspice, the DC phase reads **$180^\circ$** (not $0^\circ$) and rolls down toward $90^\circ \to 0^\circ$ as poles kick in. Therefore:
  - Loop phase $= \text{absolute phase} - 180^\circ$ (e.g., $94.5^\circ - 180^\circ = -85.5^\circ$).
  - **Phase margin $= 94.5^\circ$** (NOT $85.5^\circ$, which is the phase *lag*!).
  - Watch the direction of the trace: if phase hits $0^\circ$ (absolute) while gain $\ge 0\,\text{dB}$, it oscillates.

## 7.6 Measuring Loop Gain in SPICE (Middlebrook / Tian Method)

Simply deleting a wire breaks the DC operating point and removes loading impedance at the break point! Three progressively better methods:
1. **Large-inductor / large-capacitor break** (`AED L37` quick method): Insert `Lbig = 1G` in series with the feedback path and inject `AC 1` through `Cbig = 1G` to keep DC intact. *Limitation:* still misses finite impedance loading error unless the break node has $Z_\text{in} \gg Z_\text{out}$ (like an op-amp input).
2. **Middlebrook's method:** Inject both a voltage test source $V_t$ and a current test source $I_t$ at the break point to combine voltage and current return ratios: $1/(1+T) = 1/(1+T_v) + 1/(1+T_i)$ (exact if no reverse transmission).
3. **Tian's method (recommended for accurate SPICE work):** Fully exact including bidirectional loading/feedforward through the break node (built into LTspice/ngspice recipes).

## 7.7 Noise in Cascaded Two-Ports (Friis Formula, `AED L40, L42`)

Noise Factor $F = \text{SNR}_\text{in} / \text{SNR}_\text{out} \ge 1$; Noise Figure $\text{NF} = 10\log_{10}(F)$ (dB). For cascaded stages with available power gains $G_k$ (linear) and noise factors $F_k$:

$$F_\text{tot} = F_1 + \frac{F_2 - 1}{G_1} + \frac{F_3 - 1}{G_1 G_2} + \cdots$$

**Why the LNA goes first (`AED L40`):** Stage 1's noise figure $F_1$ adds directly, while high gain $G_1$ suppresses the mixer and IF noise figures! Conversely, a passive front-end loss of $L$ dB (coax/filter/switch) has $G_1 = 1/L$ and $F_1 = L$, adding its full loss directly to the receiver's NF.

---

# Part VIII — Distributed Networks & Transmission Line Theory

## 8.1 Basic Line Parameters & Propagation

A uniform transmission line is modeled as infinitely many infinitesimal slices of length $\Delta x$ containing series resistance $R'$, series inductance $L'$, shunt conductance $G'$, and shunt capacitance $C'$ (all **per unit length**):

```
   o---[ R'Δx ]---[ L'Δx ]---+---o
                              |
                         [ G'Δx || C'Δx ]
                              |
   o--------------------------+---o
```

- **Velocity of propagation:** $v_p = \dfrac{c}{\sqrt{\varepsilon_\text{eff}}} \approx \dfrac{1}{\sqrt{L'C'}}$ ($c = 3\times 10^8\,\text{m/s}$).
- **Propagation delay per unit length:** $t_{pd}' = \dfrac{1}{v_p} = \sqrt{L'C'}$.
- **Phase constant:** $\beta = \dfrac{2\pi}{\lambda} = \dfrac{\omega}{v_p} = \omega\sqrt{L'C'}$ (rad/m).
- **Electrical length:** $\theta = \beta l = \omega t_d$ (radians), where $t_d = l / v_p$ is one-way delay.
- **FR-4 rule of thumb (`EFE L4`):** With $\varepsilon_\text{eff} \approx 3.2$ (microstrip), $v_p \approx 1.67\times 10^8\,\text{m/s}$, $t_{pd}' \approx 6\,\text{ns/m} = 152\,\text{ps/in}$. For $50\,\Omega$: $C' \approx 120\,\text{pF/m}$, $L' \approx 300\,\text{nH/m}$. *(In buried stripline, $\varepsilon_\text{eff} = \varepsilon_r \approx 4.2 \implies t_{pd}' \approx 6.8\,\text{ns/m} = 173\,\text{ps/in}$.)*

## 8.2 Telegrapher's Equations

Applying KVL and KCL to one infinitesimal section $\Delta x$ and taking $\Delta x \to 0$:

$$\frac{\partial v(x,t)}{\partial x} = -R' i - L'\frac{\partial i}{\partial t}, \qquad \frac{\partial i(x,t)}{\partial x} = -G' v - C'\frac{\partial v}{\partial t}$$

In phasor form ($\partial/\partial t \to j\omega$), combining both yields the 1D Helmholtz wave equations:

$$\frac{d^2 V}{dx^2} = \gamma^2 V, \qquad \frac{d^2 I}{dx^2} = \gamma^2 I$$

with **propagation constant** $\gamma$ and **characteristic impedance** $Z_0$:

$$\gamma = \alpha + j\beta = \sqrt{(R' + j\omega L')(G' + j\omega C')}, \qquad Z_0 = \sqrt{\frac{R' + j\omega L'}{G' + j\omega C'}}$$

General traveling-wave solution (forward wave $+x$ and backward wave $-x$):

$$V(x) = V^+ e^{-\gamma x} + V^- e^{+\gamma x}, \qquad I(x) = \frac{V^+}{Z_0} e^{-\gamma x} - \frac{V^-}{Z_0} e^{+\gamma x}$$

**Two key special cases:**
1. **Lossless line** ($R' = G' = 0$): $\alpha = 0$, $\beta = \omega\sqrt{L'C'}$, $Z_0 = \sqrt{L'/C'}$ (purely real and frequency-independent!).
2. **Low-loss line** ($R' \ll \omega L'$, $G' \ll \omega C'$):
   $$\alpha \approx \frac{R'}{2Z_0} + \frac{G' Z_0}{2}\ \text{(Np/m)}, \qquad \beta \approx \omega\sqrt{L'C'}, \qquad Z_0 \approx \sqrt{\frac{L'}{C'}}$$
   *(Convert attenuation: $1\,\text{Np} = 8.686\,\text{dB}$.)*
3. **Heaviside distortionless condition:** $\dfrac{R'}{L'} = \dfrac{G'}{C'} \implies$ all frequencies attenuate equally and travel at the same speed (no dispersion).

## 8.3 Reflections, VSWR & Return Loss

When a wave hits a boundary with impedance $Z_L$ (or source $Z_S$), a fraction reflects:

$$\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0}, \qquad \Gamma_S = \frac{Z_S - Z_0}{Z_S + Z_0}$$

| Termination | $\Gamma$ | Voltage at boundary | Practical note |
|---|---|---|---|
| **Matched** ($Z_L = Z_0$) | $0$ | $V^+$ (no reflection) | Full absorption |
| **Open** ($Z_L = \infty$) | $+1$ | $2V^+$ (**doubles!**) | CMOS high-Z input pin |
| **Short** ($Z_L = 0$) | $-1$ | $0$ (inverts wave) | Current doubles ($2V^+/Z_0$) |
| $Z_L = 2Z_0$ | $+1/3$ | $\frac{4}{3}V^+$ | Modest overshoot |
| $Z_L = Z_0/2$ | $-1/3$ | $\frac{2}{3}V^+$ | Undershoot |

**Steady-state sinusoidal metrics:**
- **VSWR** (Voltage Standing Wave Ratio): $\text{VSWR} = \dfrac{1 + |\Gamma|}{1 - |\Gamma|} \in [1, \infty)$ ($1:1$ = perfect match).
- **Return Loss:** $\text{RL} = -20\log_{10}|\Gamma|\ \text{(dB)}$.
- **Reflected power fraction:** $P_\text{refl}/P_\text{inc} = |\Gamma|^2$.
- **Mismatch Loss:** $\text{ML} = -10\log_{10}(1 - |\Gamma|^2)\ \text{(dB)}$.

## 8.4 Time-Domain Reflections & Bounce (Lattice) Diagrams (`EFE L4`)

For a step source $V_S$ with resistance $Z_S$ driving a lossless line $(Z_0, t_d)$ into load $Z_L$:
1. **Initial launched wave at $t = 0$:** voltage divider between $Z_S$ and $Z_0$:
   $$V_0^+ = V_S \frac{Z_0}{Z_S + Z_0}$$
2. At each bounce: multiply by $\Gamma_L$ at the load, then $\Gamma_S$ at the source. The voltage at any point is the **running sum** of all waves that have passed it.
3. **Final DC steady state** (after infinite bounces, assuming resistive $Z_L$): $V_\infty = V_S \dfrac{Z_L}{Z_S + Z_L}$.

**Worked Lattice Diagram (`EFE L4` benchmark):** $V_S = 1\,\text{V}$, $Z_S = 10\,\Omega$, $Z_0 = 50\,\Omega$, $Z_L = \infty$ (open).
- $V_0^+ = 1 \times \dfrac{50}{10 + 50} = +0.833\,\text{V}$
- $\Gamma_L = +1$, $\quad \Gamma_S = \dfrac{10 - 50}{10 + 50} = -\dfrac{2}{3} = -0.667$

```
  Source (x=0)                    Load (x=l)
  Γs = -0.667                     ΓL = +1.0
  t=0   V=0.833  --(+0.833)-->
                 <--(+0.833)--    t=1td  V = 0.833+0.833 = 1.667 V  (overshoot!)
  t=2td V=1.111  --(-0.556)-->
                 <--(-0.556)--    t=3td  V = 1.667-0.556-0.556 = 0.556 V (undershoot!)
  t=4td V=0.926  --(+0.370)-->
                 <--(+0.370)--    t=5td  V = 0.556+0.370+0.370 = 1.296 V
        ...             ...       t→∞    V → 1.000 V
```

*(Note the alternating $\Gamma_S \Gamma_L = -2/3$ product causes severe **ringing** around 1.0 V! Adding $R_\text{series} = 40\,\Omega$ at the source makes $Z_S = 50\,\Omega \implies \Gamma_S = 0$, so the load snaps cleanly to $1.000\,\text{V}$ at $t = 1\,t_d$ with zero ringing.)*

**Reactive discontinuities (TDR signatures):**
- Shunt capacitance $C_L$ at load/pad: initial dip (looks like short at $t=0^+$), rises exponentially with $\tau = Z_0 C_L$ (or $\frac{Z_0}{2}C_L$ mid-line).
- Series inductance $L_s$ (bondwire/via/stub): initial upward spike (looks open at $t=0^+$), decays with $\tau = L_s / Z_0$.

## 8.5 Input Impedance of a Terminated Line & Stubs (`EFE L9`)

Looking into a lossless line of length $l$ terminated in $Z_L$:

$$Z_\text{in}(l) = Z_0 \frac{Z_L + jZ_0\tan(\beta l)}{Z_0 + jZ_L\tan(\beta l)}$$

**Special cases every engineer should memorize:**

| Line / Stub | Condition | $Z_\text{in}$ | Behavior |
|---|---|---|---|
| **Quarter-wave transformer** | $\beta l = \pi/2$ ($l = \lambda/4$) | $Z_\text{in} = \dfrac{Z_0^2}{Z_L}$ | Impedance inverter! Matches $R_S$ to $R_L$ if $Z_0 = \sqrt{R_S R_L}$ |
| **Half-wave repeater** | $\beta l = \pi$ ($l = \lambda/2$) | $Z_\text{in} = Z_L$ | Repeats load impedance identically |
| **Open stub** ($Z_L = \infty$) | General $l$ | $Z_\text{in} = -jZ_0\cot(\beta l)$ | Capacitive for $l < \lambda/4$; **SHORT at $l = \lambda/4$!** |
| **Shorted stub** ($Z_L = 0$) | General $l$ | $Z_\text{in} = +jZ_0\tan(\beta l)$ | Inductive for $l < \lambda/4$; **OPEN at $l = \lambda/4$!** |

**Open shunt stub / via stub notch (`EFE L9`):** An unused via barrel or trace T-branch acts as an open stub of one-way delay $t_d = l / v_p$. It shorts the main line (deep $S_{21}$ notch!) at all **odd** quarter-wave frequencies:

$$f_\text{notch} = \frac{1}{4 t_d},\ \frac{3}{4 t_d},\ \frac{5}{4 t_d}, \dots$$

*Quick numbers (FR-4, $6\,\text{ns/m}$):* 1.6 mm via stub $\to 26\,\text{GHz}$; 5 mm stub $\to 8.3\,\text{GHz}$; 16.7 mm trace stub $\to 2.5\,\text{GHz}$. (And it starts degrading insertion loss well below $f_\text{notch}$!)

## 8.6 Smith Chart Essentials

The Smith chart maps the complex normalized impedance plane $z = Z / Z_0 = r + jx$ conformally onto the unit reflection-coefficient circle $|\Gamma| \le 1$:

$$\Gamma = \frac{z - 1}{z + 1} \qquad \Longleftrightarrow \qquad z = \frac{1 + \Gamma}{1 - \Gamma}$$

- **Center** ($\Gamma = 0$): perfect match $z = 1$ ($Z = Z_0$).
- **Right edge** ($\Gamma = +1$): open circuit. **Left edge** ($\Gamma = -1$): short circuit.
- **Upper half:** inductive ($+jx$). **Lower half:** capacitive ($-jx$).
- **Constant-$r$ circles** pass through the open point $(+1, 0)$. **Constant-$x$ arcs** radiate from $(+1, 0)$.
- **Constant $|\Gamma|$ (constant VSWR):** circles centered at origin.
- **Moving along a lossless line:** rotate at constant radius! **Clockwise = Toward Generator (WTG)**; **Counterclockwise = Toward Load (WTL)**. One full turn $= \lambda/2$ ($180^\circ$ physical $\to 360^\circ$ on chart).
- **Admittance:** Flip $180^\circ$ through the origin ($y = 1/z \iff \Gamma_y = -\Gamma_z$). Used for adding shunt elements/stubs.

## 8.7 Lossy Lines: Skin Effect & Dielectric Loss

At high frequency (hundreds of MHz to GHz), lossless assumptions fail:

1. **Skin Effect (conductor loss):** AC current crowds into an outer skin depth $\delta$:
   $$\delta = \sqrt{\frac{2\rho}{\omega\mu_0\mu_r}} \approx \frac{66\,\mu\text{m}}{\sqrt{f\text{ (MHz)}}} \quad \text{(copper, } 20^\circ\text{C)}$$
   At $1\,\text{GHz}$, $\delta \approx 2.1\,\mu\text{m}$—only the outer 6% of a $35\,\mu\text{m}$ (1 oz) trace carries current! Hence $R' \propto \sqrt{f}$ and conductor attenuation $\alpha_c \propto \sqrt{f}$ (plus surface roughness penalty!).
2. **Dielectric Loss:** Polarization hysteresis inside FR-4 scales linearly with frequency and loss tangent $\tan\delta$ ($\approx 0.02$ for standard FR-4, $\approx 0.004$ for low-loss laminates):
   $$\alpha_d = \frac{\pi f \sqrt{\varepsilon_\text{eff}}}{c}\tan\delta \propto f$$
   Above ~1–2 GHz on FR-4, **dielectric loss dominates** over copper loss, rounding sharp edges (inter-symbol interference / eye closure).

## 8.8 Termination Strategies & Impedance Matching (`EFE L4, L19`, `AED L40`)

| Termination | Placement | Pros | Cons |
|---|---|---|---|
| **Series** ($R_S + Z_\text{out} = Z_0$) | At source | Zero DC power, ideal for point-to-point CMOS/SPI | Mid-line sees half-swing step until round trip |
| **Parallel** ($R_L = Z_0$) | At load to GND/VDD | Clean along entire line | High DC current ($66\,\text{mA}$ at 3.3 V / $50\,\Omega$) |
| **Thévenin** ($R_1 \parallel R_2 = Z_0$) | At load | Sets bias + matches | DC power, 2 parts |
| **AC** ($R_L = Z_0$ in series with $C$) | At load | Low DC power | Blocks DC; careful $RC$ sizing |
| **Differential** ($R_T = Z_\text{diff}$) | Across pair at RX | Cancels CM, low power | Doesn't terminate CM noise (use split termination!) |

**Bus capacitance effect:** Uniformly distributed capacitive loads $C_L$ spaced closely along a line lower its effective impedance and slow it down:
$$Z_0' = \frac{Z_0}{\sqrt{1 + C_L / C_\text{line}}}, \qquad t_{pd}' = t_{pd}\sqrt{1 + C_L / C_\text{line}}$$

**Narrowband Impedance Matching (RF / `AED L40`):**
- **L-match** (series + shunt reactance, transforms $R_S \leftrightarrow R_L$ at $\omega_0$): define $Q = \sqrt{\dfrac{R_\text{high}}{R_\text{low}} - 1}$; then $X_\text{series} = Q R_\text{low}$ and $X_\text{shunt} = R_\text{high}/Q$ (opposite signs: one $L$, one $C$).
- **$\pi$ / T-match:** adds a 3rd reactive element to independently choose loaded $Q$ (bandwidth).
- **Inductive emitter/source degeneration (`AED L40`):** For a BJT/MOSFET LNA with input capacitance $C_\pi$ (or $C_{gs}$) and emitter/source inductor $L_E$:
  $$Z_\text{in}(j\omega) = j\omega(L_E + L_B) + \frac{1}{j\omega C_\pi} + \underbrace{\frac{g_m L_E}{C_\pi}}_{\text{noiseless real } 50\,\Omega!}$$
  Generates a **purely real $50\,\Omega$ input impedance without adding a noisy physical resistor** (set $L_E \approx 50\,C_\pi / g_m$, then tune out the reactance with series $L_B$).

---

# Part IX — Planar PCB Lines, Coupled Lines, Differential Pairs & PDN/EMI

## 9.1 PCB Transmission Line Geometries

| Geometry | Layers / Reference | $\varepsilon_\text{eff}$ | Typical Notes |
|---|---|---|---|
| **Microstrip** | Outer layer over 1 plane | $\approx \frac{\varepsilon_r+1}{2} + \frac{\varepsilon_r-1}{2}(1+12h/w)^{-1/2}$ | Fastest; fields in air + dielectric; higher EMI & FEXT |
| **Embedded microstrip** | Covered by solder mask/dielectric | Higher than surface microstrip | Solder mask drops $Z_0$ by ~2–5 Ω |
| **Stripline** | Inner layer between 2 planes | $= \varepsilon_r$ (homogeneous) | Best EMI shielding; **near-zero FEXT**; slower |
| **Coplanar Waveguide (CPW / CPWG)** | Signal flanked by GND pours (+ bottom GND) | Intermediate | Great for RF launches & dense boards; stitch GND vias |

First-order **IPC-2141 microstrip** starting estimate (`EFE L4`):

$$Z_0 \approx \frac{87}{\sqrt{\varepsilon_r + 1.41}}\ln\!\left(\frac{5.98\,h}{0.8w + t}\right)$$

*(Always verify against the fab's 2D field solver and request an impedance test coupon—IPC-2141 and Hammerstad/Jensen differ by ~10–15% for typical thin FR-4 prepreg!)*

## 9.2 Coupled Lines & Even-/Odd-Mode Theory

Two identical parallel traces with self $(L', C')$ and mutual $(L_m', C_m')$ support two orthogonal modes:

- **Even mode** (common-mode drive: $v_1 = v_2 = +V$): electric field lines do *not* cross the symmetry plane (magnetic wall). Capacitance to ground *decreases*, inductance *increases*:
  $$Z_{0e} = \sqrt{\frac{L' + L_m'}{C' - C_m'}}, \qquad Z_{cm} = \frac{Z_{0e}}{2}$$
- **Odd mode** (differential drive: $v_1 = +V, v_2 = -V$): symmetry plane is a virtual ground (electric wall). Capacitance *increases*, inductance *decreases*:
  $$Z_{0o} = \sqrt{\frac{L' - L_m'}{C' + C_m'}}, \qquad Z_\text{diff} = 2 Z_{0o}$$
- Always: $Z_{0e} > Z_0 > Z_{0o}$ (and for uncoupled lines $Z_{0e} = Z_{0o} = Z_0 \implies Z_\text{diff} = 2Z_0$).
- Edge-coupled microstrip rule of thumb (`EFE L9`):
  $$Z_\text{diff} \approx 2Z_0\!\left(1 - 0.48\,e^{-0.96\,s/h}\right)$$
  (At $s/h \ge 3$, coupling is loose and $Z_\text{diff} \approx 97\,\Omega$ for two $50\,\Omega$ traces.)
- **Split termination:** Two $Z_{0o}$ resistors in series from $D+$ to $D-$ with a small capacitor from their midpoint to ground terminates **both** differential mode ($2 Z_{0o} = Z_\text{diff}$) **and** AC common mode ($Z_{0o}/2$ — note exact CM match is $Z_{0e}/2$).

## 9.3 Crosstalk: NEXT & FEXT (`EFE L9`)

When an aggressor edge travels down a coupled section of length $l$, mutual capacitance injects *symmetric* currents forward & backward, while mutual inductance injects a *negative* forward voltage and *positive* backward voltage:

- **Near-End Crosstalk (NEXT)** — travels backward toward aggressor source; **capacitive and inductive ADD**:
  $$K_\text{NE} = \frac{1}{4}\!\left(\frac{L_m'}{L'} + \frac{C_m'}{C'}\right) \quad \text{(saturated when } 2t_d > t_r\text{)}$$
  *(Pulse duration $= 2 t_d$ of coupled length; never exceeds $K_\text{NE} V_\text{agg}$ even for longer traces!)*
- **Far-End Crosstalk (FEXT)** — travels forward with aggressor edge; **capacitive and inductive SUBTRACT**:
  $$K_\text{FE}(t) \propto \frac{1}{2}\!\left(\frac{C_m'}{C'} - \frac{L_m'}{L'}\right)\frac{t_d}{t_r}$$
  - In **homogeneous stripline**, $C_m'/C' = L_m'/L' \implies \mathbf{FEXT \approx 0}$!
  - In **microstrip** (part air, part FR-4), $C_m'/C' \ne L_m'/L' \implies$ negative FEXT spike that grows with **both** coupled length *and* edge rate ($1/t_r$).

**Mitigation hierarchy:** (1) Closer reference plane (smaller $h$ drops coupling as $1/[1+(s/h)^2]$!), (2) Greater spacing (**3W** center-to-center baseline), (3) Route adjacent layers orthogonally, (4) Move sensitive lines to stripline, (5) Guard trace only if stitched heavily with GND vias (an unstitched floating guard trace *increases* crosstalk!).

## 9.4 Skew, Mode Conversion & Differential Buses (`EFE L9, L30–L31`)

- **Length-mismatch skew:** $\Delta t = \Delta l / v_p \approx 6\,\text{ps/mm}$ on FR-4. Converts differential energy into radiated common-mode energy ($S_{dc21}$ / $S_{cd21}$). Match to a fraction of the protocol's rise time / UI—not a blind fixed mil rule.
- **RS-485 (`EFE L30`):** $120\,\Omega$ twisted-pair differential bus; terminate **only at the two physical ends** ($120\,\Omega$ each $\implies 60\,\Omega$ DC bus load). Keep stubs short. Add fail-safe bias resistors (pull $A$ high, $B$ low) so idle/open bus stays in known logic-high state (or use fail-safe receivers).
- **CAN / CAN FD (`EFE L31`):** $120\,\Omega$ nominal impedance, $120\,\Omega$ at each end; **split termination** (two $60\,\Omega$ resistors + $4.7\,\text{nF}$ to GND at midpoint) filters common-mode RF noise. Watch total loop delay (bit timing + transceiver + cable) vs arbitration window.

## 9.5 Return Paths, Loop Inductance & Ground Bounce (`EFE L3, L8, L10, L17`)

**Fundamental high-frequency rule:** Current always follows the path of **lowest impedance**—NOT lowest resistance!
- At **DC / audio** ($\omega L \ll R$): return current spreads out across the plane (least resistance).
- Above a few **tens to hundreds of kHz** ($\omega L \gg R$): return current hugs **directly beneath the signal trace** in the reference plane (least loop area $\implies$ least inductance!).

**Consequences:**
- **Slot / split in reference plane:** Forces high-speed return current to detour around the slot, exploding loop inductance, creating a magnetic-loop slot antenna (radiates EMI), and spiking crosstalk to every trace crossing the slot.
- **Layer transition via:** Always place a **return/stitching via** right next to any signal via jumping between different reference planes (or a decoupling cap if jumping between GND and PWR planes).
- **Ground bounce:** $V_\text{bounce} = L_\text{loop}\dfrac{di}{dt}$. Even $5\,\text{nH}$ with $1\,\text{A}$ switching in $10\,\text{ns}$ gives $0.5\,\text{V}$ of ground bounce (`EFE L3`)!
- **Kelvin (4-wire) sensing (`EFE L17`):** For milliohm current shunts, route separate high-impedance sense traces from the *inner edges* of the shunt pads directly to the differential amp so high load-current $I R_\text{trace}$ drops never enter the measurement.

## 9.6 PDN Network Theory (`EFE L8`)

- **Target impedance:** Maximum allowed PDN impedance from regulator bandwidth up to max load edge frequency:
  $$Z_\text{target} = \frac{\Delta V_\text{allowed}}{\Delta I_\text{step}}$$
- **Decoupling hierarchy:**
  1. Regulator loop (DC to ~10–100 kHz)
  2. Bulk electrolytic/polymer (10 kHz to ~1 MHz; provides damping ESR!)
  3. MLCC ceramic bank (100 kHz to ~30–100 MHz; watch DC bias derating + mounting loop inductance!)
  4. Adjacent PWR/GND **plane capacitance** ($C_\text{plane} = \varepsilon_0\varepsilon_r A/d$) + IC package/on-die cap (>100 MHz).
- **Mounting inductance dominates:** A 0402 cap with long traces + far vias easily has 3–5 nH loop inductance—making it worse than a poorly chosen value mounted with tight pad-to-plane via pairs (0.3–0.6 nH)!

## 9.7 Galvanic Isolation & Common-Mode Coupling (`EFE L10, L21`)

An isolation barrier is NOT an open circuit at high $dV/dt$! Its parasitic barrier capacitance $C_b$ (typically $0.5$–$10\,\text{pF}$) turns fast switching edges into injected displacement current:

$$i_\text{CM} = C_b \frac{dV_\text{CM}}{dt}$$

*Example (`EFE L21`):* $3\,\text{pF}$ barrier under a $20\,\text{kV}/\mu\text{s}$ inverter edge drives $i_\text{CM} = 60\,\text{mA}$! That current must return through the isolated board's stray capacitance to earth ($C_\text{iso}$), creating massive ground bounce across the floating domain unless controlled by low-$C_b$ layout, chassis/Y-capacitor return paths, and high-CMTI isolators.

---

# Part X — Quick-Reference Cheat Sheet, Traps & Diagnostic Problems

## 10.1 One-Page Formula Sheet

| Domain | Core Equations |
|---|---|
| **Dividers & Equivalents** | $V_o = V_i\frac{Z_2}{Z_1+Z_2}$; $Z_\text{th} = V_t/I_t$ (test source); $Z_\Delta = 3Z_Y$ (symmetric) |
| **1st-Order Transients** | $\tau_{RC}=RC$, $\tau_{RL}=L/R$; $t_r\approx 2.2\tau\approx 0.35/f_c$; $N$-bit ½-LSB: $(N+1)\tau\ln 2$ |
| **2nd-Order RLC** | $\omega_0=1/\sqrt{LC}$; $\zeta=1/(2Q)$; $\omega_d=\omega_0\sqrt{1-\zeta^2}$; $\%OS=100e^{-\pi\zeta/\sqrt{1-\zeta^2}}$ |
| **OCT Bandwidth** | $f_H \approx \frac{1}{2\pi\sum R_{i0}C_i}$ (all other caps open) |
| **Impedance / Noise** | $Z_C=1/j\omega C$, $Z_L=j\omega L$; $f_\text{SRF}=1/(2\pi\sqrt{LC})$; $e_n=\sqrt{4k_BTR}$; $\text{SNR}=6.02N+1.76$ dB |
| **CMRR / Mismatch** | $\text{CMRR}_\text{dB}=20\log_{10}|A_d/A_{cm}|$; 4-R diff amp worst case $\approx (G+1)/(4\varepsilon)$ |
| **Feedback & Stability** | $A_{cl}=\frac{A_{ol}}{1+T}$; $f_{cl}\approx \text{UGF}/\text{Noise Gain}$; $\text{PM}=180^\circ+\angle T(\omega_u)$ |
| **Transmission Lines** | $Z_0=\sqrt{L'/C'}$; $v_p=c/\sqrt{\varepsilon_\text{eff}}$; $l_\text{crit}=t_r/(6t_{pd}')$; $\Gamma=(Z_L-Z_0)/(Z_L+Z_0)$ |
| **Stubs & Standing Waves** | $\text{VSWR}=\frac{1+|\Gamma|}{1-|\Gamma|}$; $\text{RL}=-20\log_{10}|\Gamma|$; $Z_\text{in}(\lambda/4)=Z_0^2/Z_L$; $f_\text{notch}=1/(4t_d)$ |
| **Coupled / Crosstalk** | $Z_\text{diff}=2Z_{0o}$; $Z_{cm}=Z_{0e}/2$; $K_\text{NE}=\frac{1}{4}(L_m'/L'+C_m'/C')$; $\Delta t=\Delta l/v_p$ |
| **PDN / Isolation** | $Z_\text{target}=\Delta V/\Delta I$; $Z_\text{peak}\approx L_b/(C_c R_\text{tot})$; $V=L\,di/dt$; $i_\text{CM}=C_b\,dV/dt$ |

## 10.2 Common Traps Across Both Courses

1. **Turning off dependent sources** in Superposition or Thévenin resistance — always keep them active!
2. **Applying superposition to power** — add voltages/currents first, then square.
3. **Confusing `1m` with `1Meg` in ngspice** — `1m` is 0.001 Ω; always write `1Meg` for $10^6$.
4. **Assuming inverting amp bandwidth = $\text{UGF}/|A_v|$** — it's $\text{UGF}/\text{Noise Gain} = \text{UGF}/(1+R_f/R_g)$.
5. **Confusing phase lag with phase margin** (`AED L25`) — if open-loop inverting phase is $94.5^\circ$ at UGF, PM is $94.5^\circ$ (lag is $85.5^\circ$).
6. **Ignoring RHP zero phase lag** (`AED L25`, `EFE L13`) — magnitude rises $+20\,\text{dB/dec}$ while phase *drops* $-90^\circ$.
7. **Forgetting MLCC DC bias derating & loop inductance** — a "10 µF" cap can act like 4 µF at 5 V and an inductor above 5 MHz.
8. **Designing PCB lines by clock frequency instead of edge rate** — a 10 MHz SPI clock with 500 ps edges *needs* transmission-line care!
9. **Running FFT on non-uniform ngspice transient data** — always resample uniformly before `rfft`.
10. **Assuming a star/daisy stub is harmless below $f_\text{notch}$** — stubs load $S_{21}$ and distort edges well below $1/(4t_d)$.

## 10.3 Essential ngspice Elements & Analyses

| Goal | Directive / Element | Notes |
|---|---|---|
| DC bias / operating point | `.op` | Prints node voltages & source currents |
| AC Bode / impedance sweep | `.ac dec 100 1 1G` | Use `I=1 AC 1` current source so `V(node)` = $Z(j\omega)$ directly! |
| Transient / bounce / step | `.tran 10p 20n` | Set max timestep small vs rise time & stub delay |
| Small-signal transfer & $Z_\text{in}/Z_\text{out}$ | `.tf v(out) vin` | Exact DC gain, input & output resistance |
| Pole-zero extraction | `.pz v(out) 0 vin 0 vol pz` | Finds LHP/RHP poles and zeros directly |
| Lossless transmission line | `T1 in 0 out 0 Z0=50 TD=0.6n` | Ideal delay + $Z_0$ (`EFE L4, L9`); no DC-open floating nodes (`1Meg` to GND if open stub) |
| Lossy transmission line (LTRA) | `O1 in 0 out 0 MYLINE` + `.model MYLINE LTRA(R=.. L=.. C=.. LEN=..)` | Includes uniform $R', L', C', G'$ loss |
| Coupled inductors / transformer | `K1 L1 L2 0.99` | Coupling factor $k$; dot = first node of each `L` |
| Mutual coupling in `L` | Positive `K` links first terminals | Check dot polarity before trusting flyback/CMC sims |

## 10.4 Diagnostic Self-Check Problems (with Answers)

Test yourself before diving into `AED` or `EFE`:

1. **Thévenin with dependent source:** A transistor has $g_m = 50\,\text{mS}$, $r_o = 20\,\text{k}\Omega$, and emitter/source resistor $R_S = 1\,\text{k}\Omega$ (ignore $I_B$). Find $R_\text{out}$ at the collector/drain.
2. **ADC settling:** A 12-bit SAR ADC samples a source of $R_\text{th} = 10\,\text{k}\Omega$ through a $C_s = 12\,\text{pF}$ sampling cap. What minimum acquisition time gives $\le \frac{1}{2}\text{LSB}$ settling error?
3. **Second-order hot-plug:** A $24\,\text{V}$ supply drives $C = 100\,\mu\text{F}$ through a cable with $L = 1\,\mu\text{H}$ and $R = 0.1\,\Omega$. Compute $f_0$, $\zeta$, and approximate peak overshoot %.
4. **Resistor-mismatch CMRR:** A unity-gain ($G=1$) difference amplifier uses 0.1% resistors ($\varepsilon = 0.001$). What is the worst-case CMRR in dB?
5. **Transmission-line criticality:** A $50\,\Omega$ FR-4 microstrip ($t_{pd}' = 6\,\text{ns/m}$) is $8\,\text{cm}$ long and carries a signal with $t_r = 1.2\,\text{ns}$. Is it electrically long? What is the round-trip delay?
6. **Lattice diagram:** A $3.3\,\text{V}$ driver ($Z_\text{out} = 15\,\Omega$) drives an open-ended $50\,\Omega$ line. What is the peak voltage at the receiver on the first arrival? What series resistor is needed for clean termination?
7. **Stub notch:** A $4\,\text{mm}$ unused via barrel sits on a through-hole via in FR-4 ($t_{pd}' = 6\,\text{ns/m}$). What is its first quarter-wave notch frequency?
8. **PDN anti-resonance:** A $10\,\mu\text{F}$ cap ($L_b = 2\,\text{nH}$) sits in parallel with a $100\,\text{nF}$ ceramic cap ($R_\text{tot} = 20\,\text{m}\Omega$). Estimate $f_{ar}$ and $Z_\text{peak}$.

<details>
<summary><b>Click to reveal answers</b></summary>

1. $R_\text{out} = r_o + R_S + g_m r_o R_S = 20\text{k} + 1\text{k} + (0.05)(20\text{k})(1\text{k}) = \mathbf{1.021\,\text{M}\Omega}$.
2. $\tau = 10\text{k} \times 12\text{p} = 120\,\text{ns}$. For 12-bit ½-LSB: $t \ge (12+1)\tau\ln 2 = 9.01 \times 120\,\text{ns} \approx \mathbf{1.08\,\mu\text{s}}$.
3. $f_0 = \frac{1}{2\pi\sqrt{10^{-6}\cdot 10^{-4}}} = \mathbf{15.9\,\text{kHz}}$; $\zeta = \frac{0.1}{2}\sqrt{\frac{10^{-4}}{10^{-6}}} = \mathbf{0.5}$; $\%OS = 100 e^{-\pi(0.5)/\sqrt{0.75}} = \mathbf{16.3\%}$ (peak $\approx 27.9\,\text{V}$).
4. $\text{CMRR}_{\min} = \frac{1+1}{4(0.001)} = 500 \to \mathbf{54.0\,\text{dB}}$.
5. $l_\text{crit} = \frac{1.2\,\text{ns}}{6 \times 6\,\text{ns/m}} = \mathbf{3.33\,\text{cm}} < 8\,\text{cm} \implies$ **yes, electrically long**. One-way $t_d = 0.48\,\text{ns}$, round trip $= \mathbf{0.96\,\text{ns}}$.
6. $V_0^+ = 3.3 \times \frac{50}{65} = 2.54\,\text{V}$; open load doubles it to $\mathbf{5.08\,\text{V}}$! Add $R_S = 50 - 15 = \mathbf{35\,\Omega}$ (33 Ω standard) at the source.
7. $t_d = 0.004 \times 6\,\text{ns} = 24\,\text{ps}$; $f_\text{notch} = \frac{1}{4(24\,\text{ps})} \approx \mathbf{10.4\,\text{GHz}}$.
8. $f_{ar} = \frac{1}{2\pi\sqrt{2\text{n}\cdot 100\text{n}}} = \mathbf{11.25\,\text{MHz}}$; $Z_\text{peak} \approx \frac{2\times 10^{-9}}{(100\times 10^{-9})(0.02)} = \mathbf{1.0\,\Omega}$.

</details>

---

# Part XI — Worked Sample Numericals & Practice Exercises (No Simulation)

All problems below are designed to be solved purely with paper, pencil, and a scientific calculator—no SPICE required. Every numerical maps directly to a concept in Parts I–IX and the `AED`/`EFE` courses.

---

## 11.1 Worked Sample Numericals (Step-by-Step)

### WN1 — Nodal Analysis with a Supernode & $\Delta$-to-$Y$ Reduction *(Part I)*

**(a) Supernode:** Node 1 is fed by a $3\,\text{A}$ current source and tied to ground via $4\,\Omega$. Node 2 is tied to ground via $6\,\Omega$ and to a $12\,\text{V}$ source via $2\,\Omega$. A floating $6\,\text{V}$ source connects node 1 ($+$) to node 2 ($-$). Find $V_1, V_2$, and the current through the $6\,\text{V}$ source (from $1 \to 2$).

- Constraint: $V_1 - V_2 = 6 \implies V_1 = V_2 + 6$.
- Supernode KCL (currents leaving $\{1,2\}$):
  $$\frac{V_1}{4} + \frac{V_2}{6} + \frac{V_2 - 12}{2} = 3$$
- Substitute $V_1 = V_2 + 6$:
  $$\frac{V_2+6}{4} + \frac{V_2}{6} + \frac{V_2}{2} - 6 = 3 \implies \frac{11}{12}V_2 = 7.5 \implies \mathbf{V_2 = 8.182\,\text{V}},\quad \mathbf{V_1 = 14.182\,\text{V}}$$
- KCL at node 1: $I_{6\text{V}} = 3 - \dfrac{V_1}{4} = 3 - 3.5455 = \mathbf{-0.5455\,\text{A}}$ (so $0.5455\,\text{A}$ actually flows $2 \to 1$).
- *Sanity check at node 2:* $I_{6\text{V}} - \frac{8.182}{6} - \frac{8.182-12}{2} = -0.5455 - 1.3636 + 1.9091 = 0$. ✓

**(b) $\Delta \to Y$ bridge:** An unbalanced Wheatstone bridge is driven by $10\,\text{V}$ (top to bottom): top arms $R_1 = 100\,\Omega$ (left), $R_3 = 300\,\Omega$ (right); bottom arms $R_2 = 200\,\Omega$ (left), $R_4 = 150\,\Omega$ (right); center bridge resistor $R_g = 100\,\Omega$. Find $R_\text{eq}$ and total current.

- Convert top delta $(R_1, R_3, R_g)$ to a star ($\Sigma Z_\Delta = 100 + 300 + 100 = 500\,\Omega$):
  $$Z_a = \frac{100\cdot 300}{500} = 60\,\Omega,\quad Z_b = \frac{100\cdot 100}{500} = 20\,\Omega,\quad Z_c = \frac{300\cdot 100}{500} = 60\,\Omega$$
- Series-parallel reduction:
  $$R_\text{eq} = Z_a + (Z_b + R_2) \parallel (Z_c + R_4) = 60 + (220 \parallel 210) = 60 + 107.44 = \mathbf{167.44\,\Omega}$$
- Total current: $I_\text{tot} = 10 / 167.44 = \mathbf{59.72\,\text{mA}}$.

---

### WN2 — Thévenin Equivalent with a Dependent Source & Max Power *(Part II)*

A $6\,\text{V}$ source feeds node $x$ through $2\,\Omega$. A $4\,\Omega$ resistor sits from $x$ to ground; define $v_x$ across it ($+$ at $x$). From node $x$, a dependent voltage source $2v_x$ ($+$ toward port $a$) and a $2\,\Omega$ series resistor lead to output terminal $a$ (ground is terminal $b$). Find $V_\text{th}$, $R_\text{th}$, and $P_{\max}$ into a resistive load.

1. **Open-circuit voltage ($I_a = 0$):** KCL at $x$:
   $$\frac{v_x - 6}{2} + \frac{v_x}{4} = 0 \implies 3v_x = 12 \implies v_x = 4\,\text{V}$$
   $$V_\text{th} = V_{oc} = v_x + 2v_x = 3v_x = \mathbf{12\,\text{V}}$$
2. **Short-circuit current ($V_a = 0$):** $I_{sc} = \dfrac{v_x + 2v_x}{2} = 1.5\,v_x$. KCL at $x$:
   $$\frac{v_x - 6}{2} + \frac{v_x}{4} + 1.5\,v_x = 0 \implies 2.25\,v_x = 3 \implies v_x = \frac{4}{3}\,\text{V}$$
   $$I_{sc} = 1.5\left(\frac{4}{3}\right) = \mathbf{2\,\text{A}} \implies R_\text{th} = \frac{V_{oc}}{I_{sc}} = \frac{12}{2} = \mathbf{6\,\Omega}$$
3. **Cross-check with test source** (short $6\,\text{V}$, inject $i_t$ into $a$): $i_t$ flows straight through the $2\,\Omega$ + $2v_x$ branch into $(2 \parallel 4) = \frac{4}{3}\,\Omega$, so $v_x = \frac{4}{3}i_t$. Then $v_t = 2i_t + 2v_x + v_x = 2i_t + 3(\frac{4}{3}i_t) = 6i_t \implies R_\text{th} = \mathbf{6\,\Omega}$. ✓
4. **Maximum power transfer:** Choose $R_L = R_\text{th} = 6\,\Omega \implies P_{\max} = \dfrac{12^2}{4(6)} = \mathbf{6\,\text{W}}$.

---

### WN3 — RC Pulse Droop & Second-Order RLC Step Ringing *(Part III)*

**(a) AC-coupling pulse droop:** A $5\,\text{V}$, $100\,\mu\text{s}$-wide pulse passes through a high-pass RC stage with $R = 10\,\text{k}\Omega$, $C = 100\,\text{nF}$. Find the voltage at the end of the pulse and the fractional droop.

- $\tau = RC = 10^4 \cdot 10^{-7} = \mathbf{1.0\,\text{ms}}$.
- $v(100\,\mu\text{s}) = 5 e^{-0.1/1.0} = 5(0.9048) = \mathbf{4.524\,\text{V}}$.
- Droop $= 5 - 4.524 = \mathbf{0.476\,\text{V}}$ (**9.52%**; linear rule of thumb $T_p/\tau = 10\%$).

**(b) Series RLC step (`AED L3–L4`):** $R = 10\,\Omega$, $L = 1\,\text{mH}$, $C = 1\,\mu\text{F}$, $1\,\text{V}$ step, output across $C$. Compute $f_0$, $\zeta$, $Q$, $f_d$, overshoot %, peak time $t_p$, and 2% settling time $t_s$.

- $\omega_0 = \dfrac{1}{\sqrt{10^{-3}\cdot 10^{-6}}} = 31{,}623\,\text{rad/s} \implies f_0 = \mathbf{5.033\,\text{kHz}}$.
- $\alpha = \dfrac{R}{2L} = \dfrac{10}{2\times 10^{-3}} = 5000\,\text{Np/s}$.
- $\zeta = \dfrac{\alpha}{\omega_0} = \mathbf{0.1581}$, $\quad Q = \dfrac{1}{2\zeta} = \mathbf{3.162}$ (heavily underdamped!).
- $f_d = f_0\sqrt{1 - \zeta^2} = \mathbf{4.970\,\text{kHz}}$.
- $\%OS = 100\exp\!\left(-\dfrac{\pi(0.1581)}{\sqrt{1 - 0.1581^2}}\right) = \mathbf{60.5\%}$ (peaks at $\approx 1.605\,\text{V}$!).
- $t_p = \dfrac{\pi}{\omega_d} = \mathbf{100.6\,\mu\text{s}}$, $\quad t_s \approx \dfrac{4}{\zeta\omega_0} = \dfrac{4}{5000} = \mathbf{800\,\mu\text{s}}$.

---

### WN4 — Open-Circuit Time Constants (OCT) Bandwidth Estimate *(Part III / `AED L20`)*

A common-emitter stage has $R_\text{sig} = 1\,\text{k}\Omega$, $r_\pi = 2.6\,\text{k}\Omega$, $g_m = 38.5\,\text{mS}$, $R_L = 2\,\text{k}\Omega$ ($r_o = \infty$), $C_\pi = 2\,\text{pF}$, and $C_\mu = 0.5\,\text{pF}$. Estimate $f_H$ and identify the dominant capacitor.

1. **Resistance across $C_\pi$ ($C_\mu$ open):**
   $$R_{\pi 0} = R_\text{sig} \parallel r_\pi = 1\,\text{k} \parallel 2.6\,\text{k} = \mathbf{722.2\,\Omega}$$
   $$\tau_\pi = R_{\pi 0} C_\pi = 722.2 \times 2\,\text{pF} = \mathbf{1.444\,\text{ns}}$$
2. **Resistance across $C_\mu$ ($C_\pi$ open)** — exact resistance between base and collector nodes:
   $$R_{\mu 0} = R_{\pi 0} + R_L + g_m R_{\pi 0} R_L = 722.2 + 2000 + (0.0385)(722.2)(2000) = \mathbf{58.33\,\text{k}\Omega}$$
   $$\tau_\mu = R_{\mu 0} C_\mu = 58.33\,\text{k} \times 0.5\,\text{pF} = \mathbf{29.17\,\text{ns}}$$
3. **Combined bandwidth:**
   $$f_H \approx \frac{1}{2\pi(\tau_\pi + \tau_\mu)} = \frac{1}{2\pi(30.61\,\text{ns})} = \mathbf{5.20\,\text{MHz}}$$
   *Insight:* Even though $C_\mu$ is $4\times$ smaller than $C_\pi$, it accounts for **$95.3\%$** of the total time constant because of Miller multiplication!

---

### WN5 — Real Capacitor Impedance & Buck RMS Currents *(Part IV / `EFE L2, L8, L13`)*

**(a) Non-ideal MLCC:** A $100\,\text{nF}$ cap has $\text{ESR} = 30\,\text{m}\Omega$ and loop $\text{ESL} = 2\,\text{nH}$. Find $f_\text{SRF}$ and $|Z|, \angle Z$ at $1\,\text{MHz}$, $f_\text{SRF}$, and $100\,\text{MHz}$.

- $f_\text{SRF} = \dfrac{1}{2\pi\sqrt{2\times 10^{-9}\cdot 100\times 10^{-9}}} = \mathbf{11.25\,\text{MHz}}$.
- At $1\,\text{MHz}$: $X_L = 0.0126\,\Omega$, $X_C = 1.5915\,\Omega \implies |Z| = \mathbf{1.579\,\Omega}$, $\angle Z = \mathbf{-88.9^\circ}$ (capacitive).
- At $11.25\,\text{MHz}$: reactances cancel $\implies |Z| = \text{ESR} = \mathbf{0.030\,\Omega}$, $\angle Z = \mathbf{0^\circ}$.
- At $100\,\text{MHz}$: $X_L = 1.2566\,\Omega$, $X_C = 0.0159\,\Omega \implies |Z| = \mathbf{1.241\,\Omega}$, $\angle Z = \mathbf{+88.6^\circ}$ (inductive!).

**(b) Buck converter RMS currents:** $V_\text{in} = 24\,\text{V}$, $V_\text{out} = 5\,\text{V}$, $I_\text{out} = 2\,\text{A}$, $f_{sw} = 500\,\text{kHz}$, $L = 10\,\mu\text{H}$.

- Duty cycle: $D = 5/24 = \mathbf{0.2083}$.
- Inductor ripple: $\Delta I_L = \dfrac{(V_\text{in} - V_\text{out})D}{L f_{sw}} = \dfrac{19(0.2083)}{10^{-5}\cdot 5\times 10^5} = \mathbf{0.792\,\text{A}_\text{pp}}$.
- Inductor RMS current: $I_{L,\text{rms}} = \sqrt{2^2 + \dfrac{0.792^2}{12}} = \mathbf{2.013\,\text{A}}$.
- Input cap RMS current: $I_{C\text{in,rms}} = I_\text{out}\sqrt{D(1-D)} = 2\sqrt{0.2083\times 0.7917} = \mathbf{0.812\,\text{A}}$. *(Input cap heats up dramatically more than the output cap!)*
- Output cap RMS current: $I_{C\text{out,rms}} = \dfrac{\Delta I_L}{\sqrt{12}} = \mathbf{0.229\,\text{A}}$.

---

### WN6 — Noise Budget & High-Side Shunt CMRR *(Part IV / `EFE L16–L17`)*

**(a) Total RMS noise:** A $10\,\text{k}\Omega$ sensor feeds an op-amp with voltage noise $e_{n,\text{op}} = 8\,\text{nV}/\sqrt{\text{Hz}}$ followed by a 1st-order $10\,\text{kHz}$ low-pass filter ($T = 300\,\text{K}$). Find total input-referred RMS noise.

- Resistor noise density: $e_R = \sqrt{4k_B T R} = \sqrt{1.656\times 10^{-20}\cdot 10^4} = \mathbf{12.87\,\text{nV}/\sqrt{\text{Hz}}}$.
- Add uncorrelated noise in quadrature: $e_\text{tot} = \sqrt{12.87^2 + 8^2} = \mathbf{15.16\,\text{nV}/\sqrt{\text{Hz}}}$.
- Noise bandwidth of 1st-order LP: $B_n = \frac{\pi}{2}(10\,\text{kHz}) = \mathbf{15.71\,\text{kHz}}$.
- Total RMS noise: $v_{n,\text{rms}} = 15.16\times 10^{-9}\sqrt{15{,}710} = \mathbf{1.90\,\mu\text{V}_\text{rms}}$.

**(b) High-side shunt error:** A $10\,\text{m}\Omega$ shunt sits at $V_{cm} = 48\,\text{V}$ carrying $I = 5\,\text{A}$, amplified by a $G = 20$ difference amplifier using $0.1\%$ resistors ($\varepsilon = 0.001$).

- Signal output: $V_\text{sig} = 20 \times (5 \times 0.01) = \mathbf{1.000\,\text{V}}$.
- Worst-case CMRR: $\text{CMRR}_{\min} = \dfrac{G + 1}{4\varepsilon} = \dfrac{21}{0.004} = 5250 \implies \mathbf{74.4\,\text{dB}}$.
- Common-mode output error: $V_\text{err} = \dfrac{G \cdot V_{cm}}{\text{CMRR}_{\min}} = \dfrac{20 \times 48}{5250} = \mathbf{182.9\,\text{mV}}$ (**18.3% error!**).

---

### WN7 — Boost RHP Zero, Sampling Aliasing & Clock Knee *(Part V)*

1. **Boost RHP zero (`EFE L13`):** $V_\text{in} = 5\,\text{V}$, $V_\text{out} = 12\,\text{V}$, $R_L = 24\,\Omega$, $L = 10\,\mu\text{H}$ (CCM).
   - $D = 1 - \dfrac{5}{12} = 0.5833$.
   - $f_\text{RHPZ} = \dfrac{R_L (1-D)^2}{2\pi L} = \dfrac{24(0.4167)^2}{2\pi\cdot 10^{-5}} = \mathbf{66.31\,\text{kHz}}$.
   - Keep control-loop crossover $\le f_\text{RHPZ}/4 \approx \mathbf{16.6\,\text{kHz}}$ to maintain phase margin.
2. **Aliasing (`EFE L15`):** Sampling at $f_s = 10\,\text{kHz}$, where do tones at $8.2\,\text{kHz}$, $13.5\,\text{kHz}$, and $22\,\text{kHz}$ appear in $[0, 5\,\text{kHz}]$?
   - $8.2\,\text{kHz}$: $|8.2 - 1(10)| = \mathbf{1.8\,\text{kHz}}$.
   - $13.5\,\text{kHz}$: $|13.5 - 1(10)| = \mathbf{3.5\,\text{kHz}}$.
   - $22\,\text{kHz}$: $|22 - 2(10)| = \mathbf{2.0\,\text{kHz}}$.
3. **Edge bandwidth (`EFE L4`):** A digital clock has $t_r = 0.8\,\text{ns}$.
   - Trapezoidal knee: $f_\text{knee} = \dfrac{1}{\pi t_r} = \mathbf{398\,\text{MHz}}$ (single-pole $0.35/t_r = \mathbf{438\,\text{MHz}}$). Even if the clock is only $10\,\text{MHz}$, you must lay it out for $\sim 400\,\text{MHz}$!

---

### WN8 — Crystal Pulling Sensitivity & Input-Filter Damping *(Part VI)*

**(a) Quartz crystal (`EFE L5`):** An $8\,\text{MHz}$ crystal has $C_m = 15\,\text{fF}$, $C_0 = 4\,\text{pF}$, and target $C_L = 18\,\text{pF}$. Find the frequency shift above $f_s$ and pulling sensitivity per pF.

- Fractional shift: $\dfrac{\Delta f}{f_s} \approx \dfrac{C_m}{2(C_0 + C_L)} = \dfrac{15\times 10^{-15}}{2(22\times 10^{-12})} = +340.9\,\text{ppm}$ (**$+2.73\,\text{kHz}$**).
- Pulling sensitivity: $-\dfrac{C_m}{2(C_0 + C_L)^2} = -\dfrac{15\times 10^{-15}}{2(22\times 10^{-12})^2}\times 10^{-12} = \mathbf{-15.5\,\text{ppm/pF}}$. *(Being off by $4\,\text{pF}$ in stray/load cap shifts the clock by $62\,\text{ppm}$!)*

**(b) Middlebrook input-filter damping (`EFE L13, L20`):** A $12\,\text{V}$ bus feeds a $24\,\text{W}$ buck converter ($\eta = 90\%$) through an input filter $L = 4.7\,\mu\text{H}$, $C = 10\,\mu\text{F}$. Size a shunt $R_d$-$C_d$ damper.

- $P_\text{in} = 24 / 0.9 = 26.67\,\text{W} \implies |R_\text{in,buck}| = \dfrac{V_\text{in}^2}{P_\text{in}} = \dfrac{144}{26.67} = \mathbf{5.40\,\Omega}$.
- Filter impedance & corner: $Z_0 = \sqrt{4.7\mu / 10\mu} = \mathbf{0.686\,\Omega}$, $\quad f_0 = \mathbf{23.2\,\text{kHz}}$.
- Shunt damper: $R_d \approx Z_0 = \mathbf{0.69\,\Omega}$ (use $0.68\,\Omega$), $C_d \ge 4C = \mathbf{40\,\mu\text{F}}$ (use $47\,\mu\text{F}$ electrolytic/polymer).

---

### WN9 — Sallen–Key Butterworth Filter & Coupled Inductors *(Part VI)*

**(a) Sallen–Key LP design (`AED L33`):** Design a $1\,\text{kHz}$ equal-component Butterworth low-pass using $C = 10\,\text{nF}$ and $R_g = 10\,\text{k}\Omega$.

- $R = \dfrac{1}{2\pi f_0 C} = \dfrac{1}{2\pi(1000)(10^{-8})} = \mathbf{15.92\,\text{k}\Omega}$ (nearest 1%: $15.8\,\text{k}\Omega$ or $16.0\,\text{k}\Omega$).
- For Butterworth ($Q = 0.7071$): $K = 3 - \dfrac{1}{0.7071} = \mathbf{1.586}$.
- Set $R_f = (K - 1)R_g = 0.586 \times 10\,\text{k} = \mathbf{5.86\,\text{k}\Omega}$ (nearest 1%: $5.90\,\text{k}\Omega$).

**(b) Coupled coils:** $L_1 = 40\,\mu\text{H}$, $L_2 = 10\,\mu\text{H}$, coupling factor $k = 0.9$. Find $M$, ideal turns ratio $n$, series-aiding $L_\text{aid}$, and series-opposing $L_\text{opp}$.

- $M = k\sqrt{L_1 L_2} = 0.9\sqrt{400} = \mathbf{18.0\,\mu\text{H}}$.
- $n = \sqrt{L_1/L_2} = \mathbf{2.0}$.
- $L_\text{aid} = L_1 + L_2 + 2M = 40 + 10 + 36 = \mathbf{86.0\,\mu\text{H}}$.
- $L_\text{opp} = L_1 + L_2 - 2M = 40 + 10 - 36 = \mathbf{14.0\,\mu\text{H}}$. *(Standard bench trick to measure $M$: $M = (L_\text{aid} - L_\text{opp})/4$!)*

---

### WN10 — $ABCD$ Cascade & Two-Pole Feedback Phase Margin *(Part VII)*

**(a) $ABCD$ matrix cascade:** A series $50\,\Omega$ resistor is followed by a shunt $50\,\Omega$ resistor to ground, driving a $50\,\Omega$ load. Find the overall $ABCD$ matrix and $V_2/V_1$.

$$\begin{bmatrix} A & B \\ C & D \end{bmatrix} = \begin{bmatrix} 1 & 50 \\ 0 & 1 \end{bmatrix}\begin{bmatrix} 1 & 0 \\ 1/50 & 1 \end{bmatrix} = \begin{bmatrix} \mathbf{2} & \mathbf{50} \\ \mathbf{0.02} & \mathbf{1} \end{bmatrix}$$

With $R_L = 50\,\Omega$ ($I_\text{out} = V_2/50$), $V_1 = A V_2 + B(V_2/50) = (2 + 1)V_2 \implies \dfrac{V_2}{V_1} = \mathbf{\dfrac{1}{3} = -9.54\,\text{dB}}$.

**(b) Phase Margin calculation:** A two-pole op-amp has $A_0 = 10^4$ ($80\,\text{dB}$), $f_{p1} = 100\,\text{Hz}$ ($\text{UGF} = 1\,\text{MHz}$), and $f_{p2} = 2\,\text{MHz}$. It is configured for a noise gain of $10$ ($\beta = 0.1$). Find the loop crossover frequency $f_u$ and phase margin.

- Loop gain: $T(jf) = \dfrac{10^4 \times 0.1}{(1 + jf/100)(1 + jf/2\times 10^6)} = \dfrac{1000}{(1 + jf/100)(1 + jf/2\text{M})}$.
- Approximate $f_u \approx \text{UGF} \cdot \beta = 100\,\text{kHz}$ (exact check: $|T(100\text{k})| = \dfrac{1000}{1000\sqrt{1+0.05^2}} = 0.9988 \approx 1 \implies f_u \approx \mathbf{99.9\,\text{kHz}}$).
- Loop phase at $99.9\,\text{kHz}$: $\angle T = -\arctan\!\left(\frac{99.9\text{k}}{100}\right) - \arctan\!\left(\frac{99.9\text{k}}{2\text{M}}\right) = -89.94^\circ - 2.86^\circ = \mathbf{-92.80^\circ}$.
- Phase Margin: $\text{PM} = 180^\circ - 92.80^\circ = \mathbf{87.2^\circ}$ (very stable, zero overshoot).

---

### WN11 — Quarter-Wave Transformer, Lattice Diagram & Open Stub *(Part VIII)*

**(a) Quarter-wave transformer:** Match $50\,\Omega$ to $200\,\Omega$ at $2.4\,\text{GHz}$ on FR-4 microstrip ($\varepsilon_\text{eff} = 3.2$).
- $Z_{0,\lambda/4} = \sqrt{50 \times 200} = \mathbf{100\,\Omega}$.
- $v_p = \dfrac{3\times 10^8}{\sqrt{3.2}} = 1.677\times 10^8\,\text{m/s} \implies \lambda = \dfrac{v_p}{2.4\times 10^9} = 69.88\,\text{mm}$.
- Length: $l = \lambda/4 = \mathbf{17.47\,\text{mm}}$.

**(b) Multi-bounce lattice (resistive load):** A $5\,\text{V}$ step ($Z_S = 20\,\Omega$) drives a $50\,\Omega$ line terminated in $Z_L = 100\,\Omega$. Find $V_L$ at $t = t_d$ and $3t_d$, $V_S$ at $t = 2t_d$, and $V_\infty$.
- Initial launched wave: $V_0^+ = 5 \times \dfrac{50}{20+50} = \mathbf{3.571\,\text{V}}$.
- $\Gamma_L = \dfrac{100-50}{100+50} = \mathbf{+0.3333}$, $\quad \Gamma_S = \dfrac{20-50}{20+50} = \mathbf{-0.4286}$.
- At $t = 1t_d$ (load): $V_1^- = \Gamma_L V_0^+ = +1.190\,\text{V} \implies V_L = 3.571 + 1.190 = \mathbf{4.762\,\text{V}}$.
- At $t = 2t_d$ (source): $V_2^+ = \Gamma_S V_1^- = -0.510\,\text{V} \implies V_S = 4.762 - 0.510 = \mathbf{4.252\,\text{V}}$.
- At $t = 3t_d$ (load): $V_3^- = \Gamma_L V_2^+ = -0.170\,\text{V} \implies V_L = 4.252 - 0.170 = \mathbf{4.082\,\text{V}}$.
- DC limit: $V_\infty = 5 \times \dfrac{100}{20+100} = \mathbf{4.167\,\text{V}}$. *(Notice the damped oscillation $4.762 \to 4.082 \to 4.167$!)*

**(c) Open shunt stub (`EFE L9`):** An open $50\,\Omega$ stub with $t_d = 0.2\,\text{ns}$ branches off a $50\,\Omega$ main line. Find $f_\text{notch}$ and $|S_{21}|$ at $1\,\text{GHz}$.
- First notch: $f_\text{notch} = \dfrac{1}{4(0.2\,\text{ns})} = \mathbf{1.25\,\text{GHz}}$.
- At $1\,\text{GHz}$: $\beta l = 2\pi(1\text{G})(0.2\text{n}) = 1.2566\,\text{rad} \implies Z_s = -j50\cot(1.2566) = \mathbf{-j16.25\,\Omega}$.
- $S_{21} = \dfrac{2(-j16.25)}{50 - j32.5} \implies |S_{21}| = \dfrac{32.5}{\sqrt{50^2 + 32.5^2}} = \mathbf{0.545}$ (**$-5.27\,\text{dB}$**!).

---

### WN12 — L-Match, Even/Odd Modes, NEXT & Barrier $dV/dt$ *(Parts VIII–IX)*

1. **L-match (`AED L40`):** Match $R_\text{low} = 50\,\Omega$ to $R_\text{high} = 200\,\Omega$ at $100\,\text{MHz}$ using series $L$ (on the $50\,\Omega$ side) and shunt $C$ (on the $200\,\Omega$ side).
   - $Q = \sqrt{200/50 - 1} = \sqrt{3} = \mathbf{1.732}$.
   - $X_s = Q R_\text{low} = 86.60\,\Omega \implies L = \dfrac{86.60}{2\pi\cdot 10^8} = \mathbf{137.8\,\text{nH}}$.
   - $X_p = R_\text{high}/Q = 115.47\,\Omega \implies C = \dfrac{1}{2\pi\cdot 10^8\cdot 115.47} = \mathbf{13.78\,\text{pF}}$.
2. **Even-/odd-mode pair:** A differential microstrip has $Z_{0e} = 65\,\Omega$, $Z_{0o} = 40\,\Omega$.
   - $Z_\text{diff} = 2 Z_{0o} = \mathbf{80\,\Omega}$, $\quad Z_{cm} = Z_{0e}/2 = \mathbf{32.5\,\Omega}$. (Geometric single-ended $Z_0 = \sqrt{65\cdot 40} = \mathbf{51.0\,\Omega}$.)
3. **Near-end crosstalk (NEXT):** Two long coupled traces have $L_m'/L' = 0.08$, $C_m'/C' = 0.06$, aggressor step $3.3\,\text{V}$.
   - $K_\text{NE} = \frac{1}{4}(0.08 + 0.06) = \mathbf{0.035}$ (**$-29.1\,\text{dB}$**), pulse amplitude $= 0.035 \times 3.3 = \mathbf{115.5\,\text{mV}}$.
4. **Isolation barrier transient (`EFE L21`):** A digital isolator has $C_b = 2.5\,\text{pF}$ exposed to a $40\,\text{kV}/\mu\text{s}$ switch-node edge.
   - Displacement current: $i_\text{CM} = C_b \dfrac{dV}{dt} = (2.5\times 10^{-12})(40\times 10^9) = \mathbf{100\,\text{mA}}$!

---

## 11.2 Practice Exercises (40 Hand-Calculation Problems)

Solve on paper before checking the answer key below. **`E1`–`E20`** build core fluency across Parts I–IX; **`E21`–`E40`** close the remaining advanced gaps (mesh/Tellegen, dependent-source Thévenin, RL/SCT, ESR zero, noise, Laplace partial fractions/IVT/FVT, all-pass/RHP zero, PDN damping, PLL lag-lead, Colpitts, transformers, shunt $S_{21}$, Miller $R_Z$, lossy Friis, lossy FR-4 lines, Smith chart, LNA inductive degeneration, FEXT, CAN split termination, isolation bounce & Kelvin sensing).

### Part I — Laws, Dividers & Topology
- **E1.** A $5\,\text{V}$ supply feeds a $20\,\text{k}\Omega / 5\,\text{k}\Omega$ divider. Compute the output voltage unloaded and with a $10\,\text{k}\Omega$ load attached. What is the percentage loading error?
- **E2.** Use Millman's theorem to find the voltage of a node tied to $3.3\,\text{V}$ through $10\,\text{k}\Omega$, ground through $10\,\text{k}\Omega$, and $5.0\,\text{V}$ through $20\,\text{k}\Omega$.

### Part II — Network Theorems
- **E3.** A node is connected to ground through $6\,\text{k}\Omega$, to a $12\,\text{V}$ source through $4\,\text{k}\Omega$, and fed by a $2\,\text{mA}$ current source entering the node. Find the node voltage using superposition.
- **E4.** A $10\,\text{V}_\text{rms}$ AC source has impedance $Z_S = 50 + j30\,\Omega$. Find (a) the optimal load $Z_L$ and max power $P_{\max}$, and (b) the optimal *purely resistive* load $R_L$ and power delivered to it.

### Part III — Transients & Second-Order
- **E5.** A sensor with $R_s = 1\,\text{k}\Omega$ feeds a $C_s = 10\,\text{pF}$ sample-and-hold cap. Compute $\tau$, the 10–90% rise time, $-3\,\text{dB}$ frequency, and minimum acquisition time for $\frac{1}{2}\text{LSB}$ settling on a **16-bit** ADC.
- **E6.** A $20\,\text{mH}$ relay coil carrying $0.5\,\text{A}$ on a $12\,\text{V}$ bus is turned off with a $24\,\text{V}$ Zener clamp (ignoring diode drop). Find stored magnetic energy, peak MOSFET drain voltage, and approximate current decay time ($t \approx LI_0/V_z$).
- **E7.** *Design:* Choose $R$ to critically damp a series RLC hot-plug path with $L = 10\,\mu\text{H}$ and $C = 100\,\text{nF}$. What is $f_0$?

### Part IV — AC Power, Noise & Dynamic Range
- **E8.** A $230\,\text{V}_\text{rms}$ mains source drives an inductive load $Z = 30 + j40\,\Omega$. Find $|I|$, power factor, real power $P$, reactive power $Q$, and apparent power $S$.
- **E9.** An ADC achieves $\text{SINAD} = 72.5\,\text{dB}$. Calculate its ENOB. Separately, convert $+10\,\text{dBm}$ in a $50\,\Omega$ system into mW, $\text{V}_\text{rms}$, and $\text{V}_\text{pk}$.

### Part V — Laplace, Bode & Aliasing
- **E10.** For the lead network $H(s) = 10\dfrac{1 + s/(2\pi\cdot 1\,\text{kHz})}{1 + s/(2\pi\cdot 10\,\text{kHz})}$, calculate $|H|$ (linear and dB) and $\angle H$ at $f = 10\,\text{kHz}$.
- **E11.** An ADC samples at $f_s = 48\,\text{kHz}$ and takes a $1024$-point FFT. Where does an un-filtered $30\,\text{kHz}$ interferer alias? What is the FFT frequency bin spacing $\Delta f$?

### Part VI — Resonance, Bridges & 3-Phase
- **E12.** A parallel LC tank has $L = 100\,\text{nH}$, $C = 25\,\text{pF}$, and total parallel loss $R_p = 2\,\text{k}\Omega$. Find $f_0$, $Q$, and $-3\,\text{dB}$ bandwidth.
- **E13.** *(a)* Design $C$ for a Wien bridge oscillator at $1.592\,\text{kHz}$ with $R = 10\,\text{k}\Omega$, and state the minimum amplifier gain. *(b)* A $350\,\Omega$ Wheatstone quarter-bridge ($V_\text{exc} = 5\,\text{V}$) has $\Delta R = +1.4\,\Omega$. Find the exact and approximate $V_\text{diff}$.
- **E14.** A balanced star-connected 3-phase load has $Z_\phi = 20\,\Omega$ per phase at $\text{PF} = 0.8$ on a $400\,\text{V}_\text{rms}$ line-to-line supply. Find $V_\phi$, $I_L$, total real power $P$, and the equivalent delta impedance $Z_\Delta$.

### Part VII — Two-Ports, Miller, Feedback & Noise
- **E15.** *(a)* An inverting stage has $A_v = -40$, $C_{gd} = 2\,\text{pF}$, and source resistance $R_s = 500\,\Omega$. Find the Miller input capacitance and input pole $f_H$. *(b)* An LNA ($G_1 = 15\,\text{dB}$, $\text{NF}_1 = 2\,\text{dB}$) precedes a mixer ($\text{NF}_2 = 10\,\text{dB}$). Find the cascaded noise figure.
- **E16.** *(a)* A load produces $|S_{11}| = 0.2$. Calculate Return Loss (dB), VSWR, and % reflected power. *(b)* An op-amp ($\text{UGF} = 5\,\text{MHz}$) is wired as an inverting amplifier with gain $-4$. What is its closed-loop $-3\,\text{dB}$ bandwidth?

### Part VIII — Transmission Lines & Loss
- **E17.** A PCB trace has $L' = 250\,\text{nH/m}$ and $C' = 100\,\text{pF/m}$. Find $Z_0$, $v_p$, $t_{pd}'$, and the conservative critical length for a $t_r = 0.6\,\text{ns}$ edge.
- **E18.** *(a)* What $Z_0$ matches $50\,\Omega$ to $75\,\Omega$ with a quarter-wave line? *(b)* What electrical length of **shorted** stub presents an inductive reactance of $+jZ_0$? *(c)* Estimate copper skin depth $\delta$ at $500\,\text{MHz}$.

### Part IX — Coupled Lines, Skew & PDN
- **E19.** Two $50\,\Omega$ microstrip traces have spacing ratio $s/h = 1.5$. Estimate $Z_\text{diff}$ using the edge-coupled formula, and calculate the delay skew for a $12\,\text{mm}$ length mismatch on FR-4 ($t_{pd}' = 6\,\text{ns/m}$).
- **E20.** A digital rail allows $0.15\,\text{V}$ droop on a $1.5\,\text{A}$ step. Compute $Z_\text{target}$. If a $5\,\text{cm}\times 5\,\text{cm}$ PWR/GND plane pair is separated by $0.15\,\text{mm}$ of FR-4 ($\varepsilon_r = 4.2$), find $C_\text{plane}$. Finally, estimate ground bounce for a $2\,\text{A}$ edge switching in $5\,\text{ns}$ across a $3\,\text{nH}$ return loop.

### Extended Gap-Closing Set (`E21`–`E40`)

- **E21 *(Part I — Mesh & Tellegen)*.** Two meshes share a vertical $4\,\Omega$ resistor. Mesh 1 has a $10\,\text{V}$ source ($+$ up) and a $2\,\Omega$ top resistor. Mesh 2 has a $6\,\Omega$ top resistor and a $5\,\text{V}$ source ($+$ up) on the right. Solve for clockwise mesh currents $I_1, I_2$, the downward current in the $4\,\Omega$ resistor, and verify Tellegen's theorem ($\sum P_\text{delivered} = \sum P_\text{absorbed}$).
- **E22 *(Part II — Dependent-Source Thévenin)*.** A $2\,\text{A}$ current source enters node $x$, which connects to ground through $R_1 = 4\,\Omega$ (define $i_1$ downward through $R_1$) and to output port $a$ through $R_2 = 2\,\Omega$. A dependent current source $0.5\,i_1$ points from ground into port $a$. Find $V_\text{th}$, $I_N$, and $R_\text{th}$ at port $a$ (referenced to ground).
- **E23 *(Part III — RL Step & Gate-Drive Power)*.** *(a)* A $10\,\text{V}$ step drives $R = 50\,\Omega$ in series with $L = 10\,\text{mH}$. Compute $\tau$, inductor voltage at $t = \tau$, and current at $t = 5\tau$. *(b)* A MOSFET with $Q_g = 10\,\text{nC}$ switches at $f_{sw} = 100\,\text{kHz}$ with $V_{gs} = 12\,\text{V}$. Find gate-drive power dissipation.
- **E24 *(Part III — Short-Circuit Time Constants)*.** In a BJT amplifier, input coupling cap $C_1 = 1\,\mu\text{F}$ sees $R_{1\infty} = 10\,\text{k}\Omega$ and emitter bypass cap $C_E = 47\,\mu\text{F}$ sees $R_{E\infty} = 25\,\Omega$ (other caps shorted). Estimate the lower cutoff frequency $f_L$ via SCT.
- **E25 *(Part IV — ESR Zero & DC-Bias Derating)*.** A $10\,\mu\text{F}$ MLCC has $\text{ESR} = 50\,\text{m}\Omega$. Find its ESR zero frequency $f_z$ at nominal $10\,\mu\text{F}$, and again after DC bias derates it to $4\,\mu\text{F}$.
- **E26 *(Part IV — Thermal & Shot Noise)*.** At $T = 300\,\text{K}$: *(a)* compute the noise density and RMS noise across a $10\,\text{kHz}$ brick-wall bandwidth for a $100\,\text{k}\Omega$ resistor; *(b)* compute the shot noise RMS current for $I_C = 1\,\text{mA}$ over a $1\,\text{MHz}$ bandwidth.
- **E27 *(Part V — Laplace Partial Fractions, IVT & FVT)*.** For $H(s) = \dfrac{10s + 50}{s^2 + 6s + 8}$: *(a)* expand into partial fractions and write the impulse response $h(t)$ for $t \ge 0$; *(b)* apply IVT and FVT to its **unit-step** response $Y(s) = H(s)/s$.
- **E28 *(Part V — RHP Zero / All-Pass Phase)*.** Examine $H(s) = \dfrac{1 - s/\omega_0}{1 + s/\omega_0}$. Compute $|H(j\omega)|$ (dB) at all frequencies, and compute $\angle H(j\omega)$ at $\omega = \omega_0$ and $\omega \to \infty$.
- **E29 *(Part VI — PDN Anti-Resonance Damping)*.** A $22\,\mu\text{F}$ bulk cap (effective loop $L_b = 3\,\text{nH}$) sits in parallel with a $100\,\text{nF}$ ceramic cap. Find $f_{ar}$ and the minimum total series damping resistance $R_\text{tot}$ required to keep $Z_\text{peak} \le 0.20\,\Omega$.
- **E30 *(Part VI — PLL Lag-Lead Loop Filter)*.** A charge-pump PLL uses $R_2 = 10\,\text{k}\Omega$ in series with $C_2 = 10\,\text{nF}$, paralleled by $C_1 = 1\,\text{nF}$. Find the stabilizing zero $f_z$ and ripple-suppressing pole $f_p$.
- **E31 *(Part VI — Colpitts Oscillator)*.** A Colpitts tank uses $L = 1\,\mu\text{H}$, $C_1 = C_2 = 100\,\text{pF}$, and tank loss $R_p = 2\,\text{k}\Omega$. Find $f_0$ and the minimum transconductance $g_{m,\min}$ for startup.
- **E32 *(Part VI — Transformer Impedance Reflection)*.** Design the turns ratio $n = N_1/N_2$ of an ideal output transformer to match an $8\,\Omega$ speaker to a $2\,\text{k}\Omega$ amplifier load. At $V_\text{in} = 100\,\text{V}_\text{rms}$, find $V_\text{out}$, $I_\text{in}$, and $I_\text{out}$.
- **E33 *(Part VII — Shunt Capacitive $S$-Parameters)*.** A parasitic pad capacitance $C_s = 2\,\text{pF}$ sits shunt across a $50\,\Omega$ line at $2\,\text{GHz}$. Calculate $Z_s$, $|S_{21}|$ (linear and dB), $|S_{11}|$, and verify lossless energy balance $|S_{11}|^2 + |S_{21}|^2 = 1$.
- **E34 *(Part VII — Miller Nulling Resistor $R_Z$)*.** A two-stage op-amp has $g_{m2} = 4\,\text{mS}$ and $C_C = 5\,\text{pF}$. Compute the bare RHP zero frequency, the $R_Z$ value that pushes it to $\infty$, and the $R_Z$ value that places an LHP zero at $10\,\text{MHz}$.
- **E35 *(Part VII — Friis with Front-End Loss)*.** An LNA ($G_1 = 18\,\text{dB}$, $\text{NF}_1 = 1.5\,\text{dB}$) feeds a mixer ($\text{NF}_2 = 12\,\text{dB}$). Compare the cascaded NF *without* and *with* a $3\,\text{dB}$ passive RF filter placed *before* the LNA.
- **E36 *(Part VIII — Lossy FR-4 Attenuation)*.** A $50\,\Omega$ microstrip at $2\,\text{GHz}$ ($\varepsilon_\text{eff} = 3.2$, $\tan\delta = 0.02$) has total copper resistance $R' = 40\,\Omega/\text{m}$ (signal + return). Calculate $\alpha_c$ (dB/m), $\alpha_d$ (dB/m), total attenuation (dB/m), and loss across a $30\,\text{cm}$ trace.
- **E37 *(Part VIII — Smith Chart Coordinates)*.** A load $Z_L = 100 + j50\,\Omega$ terminates a $50\,\Omega$ line. Find normalized impedance $z$, complex reflection coefficient $\Gamma$ (rectangular and polar), VSWR, and Return Loss (dB).
- **E38 *(Part VIII — LNA Inductive Emitter Degeneration)*.** Design $L_E$ and series base inductor $L_B$ for a BJT LNA ($g_m = 40\,\text{mS}$, $C_\pi = 2\,\text{pF}$) to present a purely real $50\,\Omega$ input impedance at $1\,\text{GHz}$.
- **E39 *(Part IX — FEXT & CAN Split Termination)*.** *(a)* Two coupled microstrip lines have $C_m'/C' = 0.10$, $L_m'/L' = 0.06$, coupled delay $t_d = 0.5\,\text{ns}$, and edge time $t_r = 0.25\,\text{ns}$. Estimate the relative FEXT amplitude and polarity. *(b)* A CAN bus uses split termination (two $60\,\Omega$ resistors + $4.7\,\text{nF}$ to GND). Find the common-mode $-3\,\text{dB}$ corner frequency.
- **E40 *(Part IX — Isolation Bounce & Kelvin Sensing)*.** *(a)* A $500\,\text{V}$ common-mode step hits an isolation barrier with $C_b = 3\,\text{pF}$ feeding a floating board of capacitance $C_\text{iso} = 20\,\text{pF}$ to earth. Estimate the floating-ground voltage step. *(b)* A $10\,\text{m}\Omega$ shunt carries $20\,\text{A}$ with $1.5\,\text{m}\Omega$ of *shared* copper trace resistance on each side (non-Kelvin layout). Find the measurement error in mV and %.

<details>
<summary><b>Click to reveal Practice Exercise Answer Key (E1–E40)</b></summary>

- **E1.** Unloaded: $\mathbf{1.000\,\text{V}}$; loaded ($5\text{k}\parallel 10\text{k}=3.333\text{k}$): $\mathbf{0.7143\,\text{V}}$; error: **$-28.6\%$**.
- **E2.** $V = \dfrac{3.3/10\text{k} + 0 + 5/20\text{k}}{1/10\text{k} + 1/10\text{k} + 1/20\text{k}} = \mathbf{2.32\,\text{V}}$.
- **E3.** $12\text{V}$ alone: $7.20\,\text{V}$; $2\text{mA}$ alone: $2\text{m}\times(4\text{k}\parallel 6\text{k}) = 4.80\,\text{V}$; total: $\mathbf{12.00\,\text{V}}$.
- **E4.** (a) $Z_L = 50 - j30\,\Omega$, $P_{\max} = \mathbf{0.500\,\text{W}}$; (b) $R_L = |Z_S| = \mathbf{58.31\,\Omega}$, $P = \mathbf{0.462\,\text{W}}$.
- **E5.** $\tau = \mathbf{10\,\text{ns}}$; $t_r = \mathbf{22.0\,\text{ns}}$; $f_c = \mathbf{15.9\,\text{MHz}}$; 16-bit $\frac{1}{2}\text{LSB}$: $17\tau\ln 2 = \mathbf{117.8\,\text{ns}}$.
- **E6.** $E = \frac{1}{2}LI^2 = \mathbf{2.50\,\text{mJ}}$; $V_{D,\text{pk}} = 12 + 24 = \mathbf{36\,\text{V}}$; $t_\text{decay} \approx \mathbf{0.417\,\text{ms}}$.
- **E7.** $R_\text{crit} = 2\sqrt{L/C} = \mathbf{20.0\,\Omega}$; $f_0 = \mathbf{159.2\,\text{kHz}}$.
- **E8.** $|Z| = 50\,\Omega$; $|I| = \mathbf{4.60\,\text{A}}$; $\text{PF} = \mathbf{0.60}$ lagging; $P = \mathbf{634.8\,\text{W}}$; $Q = \mathbf{846.4\,\text{VAR}}$; $S = \mathbf{1058\,\text{VA}}$.
- **E9.** $\text{ENOB} = (72.5 - 1.76)/6.02 = \mathbf{11.75\,\text{bits}}$; $+10\,\text{dBm} = \mathbf{10.0\,\text{mW}}$, $V_\text{rms} = \mathbf{0.707\,\text{V}}$, $V_\text{pk} = \mathbf{1.000\,\text{V}}$.
- **E10.** $|H| = 10\sqrt{101/2} = \mathbf{71.06}$ (**$37.03\,\text{dB}$**); $\angle H = \arctan(10) - \arctan(1) = \mathbf{+39.3^\circ}$.
- **E11.** Alias: $|30 - 48| = \mathbf{18.0\,\text{kHz}}$; $\Delta f = 48{,}000 / 1024 = \mathbf{46.88\,\text{Hz/bin}}$.
- **E12.** $f_0 = \mathbf{100.7\,\text{MHz}}$; $Q = R_p\sqrt{C/L} = \mathbf{31.6}$; $\text{BW} = f_0/Q = \mathbf{3.18\,\text{MHz}}$.
- **E13.** (a) $C = \mathbf{10.0\,\text{nF}}$, min gain $A_v \ge \mathbf{3}$; (b) exact $V_\text{diff} = \mathbf{4.990\,\text{mV}}$ (approx $V_\text{exc}\Delta R/(4R) = \mathbf{5.000\,\text{mV}}$).
- **E14.** $V_\phi = 400/\sqrt{3} = \mathbf{230.9\,\text{V}}$; $I_L = \mathbf{11.55\,\text{A}}$; $P = \mathbf{6.40\,\text{kW}}$; $Z_\Delta = 3Z_Y = \mathbf{60\,\Omega}$.
- **E15.** (a) $C_\text{in} = 2(1+40) = \mathbf{82\,\text{pF}}$, $f_H = \mathbf{3.88\,\text{MHz}}$; (b) $F_\text{tot} = 1.585 + (10-1)/31.62 = 1.869 \implies \text{NF}_\text{tot} = \mathbf{2.72\,\text{dB}}$.
- **E16.** (a) $\text{RL} = \mathbf{13.98\,\text{dB}}$, $\text{VSWR} = \mathbf{1.50}$, $P_\text{refl} = \mathbf{4.0\%}$; (b) Noise gain $= 1 + 4 = 5 \implies f_{cl} = 5\text{M}/5 = \mathbf{1.00\,\text{MHz}}$.
- **E17.** $Z_0 = \mathbf{50.0\,\Omega}$; $v_p = \mathbf{2.00\times 10^8\,\text{m/s}}$; $t_{pd}' = \mathbf{5.00\,\text{ns/m}}$; $l_\text{crit} = \mathbf{2.00\,\text{cm}}$.
- **E18.** (a) $Z_0 = \sqrt{50\cdot 75} = \mathbf{61.2\,\Omega}$; (b) $\tan(\beta l)=1 \implies \beta l = \pi/4 \implies l = \mathbf{\lambda/8}$; (c) $\delta = 66/\sqrt{500} = \mathbf{2.95\,\mu\text{m}}$.
- **E19.** $Z_\text{diff} \approx 100(1 - 0.48 e^{-1.44}) = \mathbf{88.6\,\Omega}$; $\Delta t = 0.012 \times 6\,\text{ns} = \mathbf{72.0\,\text{ps}}$.
- **E20.** $Z_\text{target} = \mathbf{0.100\,\Omega}$; $C_\text{plane} = \mathbf{620\,\text{pF}}$; $V_\text{bounce} = 3\text{n}\cdot (2/5\text{n}) = \mathbf{1.20\,\text{V}}$.
- **E21.** $6I_1 - 4I_2 = 10$, $-4I_1 + 10I_2 = -5 \implies I_1 = \mathbf{1.818\,\text{A}}$, $I_2 = \mathbf{0.227\,\text{A}}$; shared $I_\text{down} = \mathbf{1.591\,\text{A}}$. Tellegen: $P_\text{del} = 10(1.818) - 5(0.227) = \mathbf{17.05\,\text{W}} = P_\text{res}$.
- **E22.** $V_\text{th} = \mathbf{20.0\,\text{V}}$; $I_N = I_{sc} = \mathbf{1.667\,\text{A}}$ ($5/3\,\text{A}$); $R_\text{th} = \mathbf{12.0\,\Omega}$.
- **E23.** (a) $\tau = \mathbf{200\,\mu\text{s}}$, $v_L(\tau) = 10e^{-1} = \mathbf{3.68\,\text{V}}$, $i(5\tau) = \mathbf{198.7\,\text{mA}}$; (b) $P_g = Q_g V_{gs} f_{sw} = \mathbf{12.0\,\text{mW}}$.
- **E24.** $f_{C1} = 15.92\,\text{Hz}$, $f_{CE} = 135.45\,\text{Hz} \implies f_L \approx f_{C1} + f_{CE} = \mathbf{151.4\,\text{Hz}}$.
- **E25.** Nominal: $\mathbf{318.3\,\text{kHz}}$; derated ($4\,\mu\text{F}$): $\mathbf{795.8\,\text{kHz}}$ ($2.5\times$ shift!).
- **E26.** (a) $e_n = \mathbf{40.7\,\text{nV}/\sqrt{\text{Hz}}}$, $v_{n,\text{rms}} = \mathbf{4.07\,\mu\text{V}_\text{rms}}$; (b) $i_\text{shot} = \sqrt{2qIB} = \mathbf{17.9\,\text{nA}_\text{rms}}$.
- **E27.** (a) $H(s) = \dfrac{15}{s+2} - \dfrac{5}{s+4} \implies h(t) = (15e^{-2t} - 5e^{-4t})u(t)$; (b) IVT $y(0^+) = \mathbf{0}$, FVT $y(\infty) = 50/8 = \mathbf{6.25}$.
- **E28.** All-pass: $|H| = \mathbf{0.0\,\text{dB}}$ everywhere; $\angle H(\omega_0) = -45^\circ - 45^\circ = \mathbf{-90^\circ}$; $\angle H(\infty) = \mathbf{-180^\circ}$.
- **E29.** $f_{ar} = \mathbf{9.19\,\text{MHz}}$; $R_\text{tot,min} = L_b/(C_c Z_\text{peak}) = \mathbf{150\,\text{m}\Omega}$.
- **E30.** $f_z = \mathbf{1.59\,\text{kHz}}$; $f_p = (C_1+C_2)/(2\pi R_2 C_1 C_2) = \mathbf{17.51\,\text{kHz}}$.
- **E31.** $C_\text{eq} = \mathbf{50.0\,\text{pF}}$; $f_0 = \mathbf{22.51\,\text{MHz}}$; $g_{m,\min} = (C_1/C_2)/R_p = \mathbf{0.50\,\text{mS}}$.
- **E32.** $n = \sqrt{2000/8} = \mathbf{15.81}$; $V_\text{out} = \mathbf{6.32\,\text{V}_\text{rms}}$; $I_\text{in} = \mathbf{50.0\,\text{mA}}$; $I_\text{out} = \mathbf{0.79\,\text{A}}$.
- **E33.** $Z_s = \mathbf{-j39.79\,\Omega}$; $|S_{21}| = \mathbf{0.847}$ (**$-1.45\,\text{dB}$**); $|S_{11}| = \mathbf{0.532}$; $0.8467^2 + 0.5320^2 = \mathbf{1.000}$.
- **E34.** Bare $f_{z,\text{RHP}} = \mathbf{127.3\,\text{MHz}}$; cancel: $R_Z = 1/g_{m2} = \mathbf{250\,\Omega}$; LHP at $10\,\text{MHz}$: $R_Z = 250 + 3183 = \mathbf{3.43\,\text{k}\Omega}$.
- **E35.** Without filter: $\text{NF} = \mathbf{2.17\,\text{dB}}$; with $3\,\text{dB}$ filter first: $\text{NF} = \mathbf{5.18\,\text{dB}}$ (loss adds almost dB-for-dB!).
- **E36.** $\alpha_c = (40/100)\times 8.686 = \mathbf{3.47\,\text{dB/m}}$; $\alpha_d = \mathbf{6.51\,\text{dB/m}}$; total $= \mathbf{9.98\,\text{dB/m}}$; $30\,\text{cm}$ loss $\approx \mathbf{3.00\,\text{dB}}$.
- **E37.** $z = 2 + j1$; $\Gamma = \mathbf{0.400 + j0.200} = \mathbf{0.447\angle 26.6^\circ}$; $\text{VSWR} = \mathbf{2.62}$; $\text{RL} = \mathbf{6.99\,\text{dB}}$.
- **E38.** $L_E = 50 C_\pi/g_m = \mathbf{2.50\,\text{nH}}$; $L_B = \frac{1}{\omega_0^2 C_\pi} - L_E = \mathbf{10.17\,\text{nH}}$.
- **E39.** (a) $K_\text{FE} \approx \frac{1}{2}(0.10-0.06)(0.5/0.25) = \mathbf{0.040}$ (**4.0%**, negative polarity); (b) CM sees $60\parallel 60 = 30\,\Omega \implies f_c = \dfrac{1}{2\pi(30)(4.7\text{n})} = \mathbf{1.13\,\text{MHz}}$.
- **E40.** (a) $V_\text{bounce} = 500 \times \dfrac{3}{3+20} = \mathbf{65.2\,\text{V}}$; (b) $V_\text{sig} = 200\,\text{mV}$, shared error $= 20\times 3\,\text{m}\Omega = \mathbf{60\,\text{mV}}$ (**30% error!**).

</details>

---

*Primary textbooks referenced across `AED` and `EFE`: Razavi, Fundamentals of Microelectronics & RF Microelectronics; Sedra & Smith, Microelectronic Circuits; Hajimiri, EE 44 Circuits & Systems; Johnson & Graham, High-Speed Digital Design; Bogatin, Signal and Power Integrity — Simplified; Pozar, Microwave Engineering.*
