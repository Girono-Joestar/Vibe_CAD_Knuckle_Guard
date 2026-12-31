# Analysis report

Static stress, impact and airflow checks on the knuckle guard. These are simulations only: **no physical test or on-bike fit check has been done.** They were run before the copyright notice was engraved on the parts.

## Verdict

The all-PLA guard is **not fit for road use**: the arm beside the bar-end ring overstresses at roughly 23–55 N. A 6061 aluminium backbone raises that to roughly 120–270 N and cuts maximum deflection at 100 N from 124 mm to 6 mm, but still misses the safety factor target of 2.

| Check | PLA backbone + PLA shield | 6061 backbone + PLA shield |
|---|---|---|
| Minimum safety factor at 100 N | 0.23 | 1.23 |
| Maximum deflection at 100 N | 124 mm | 6.2 mm |
| Estimated failure load, centre hit | 23–55 N, snaps | 120–270 N, bends |
| Mass with screws | 114 g | about 169 g |

## Design

![Guard views](figures/views.png)

| Item | Value |
|---|---|
| Bike and handlebar | Bajaj Pulsar N160 (USD forks), Pulsar P150 handlebar |
| Bar end to lever / grip / switch housing | 100 / 116 / 50 mm |
| Ring bore | 11.11 mm, interference fit on 11.14 mm |
| Backbone arm thickness | 5 mm |
| Backbone envelope (X × Y × Z) | 113 × 168 × 36 mm, 37.4 cm³ |
| Shield envelope (X × Y × Z) | 200 × 83.5 × 104.7 mm, 51.6 cm³ |
| Joint | Clips and 2 × M4 × 16 countersunk screws (ISO 10642) |

X runs outboard along the bar, Y forward and Z up, with the ring at the origin.

## Method

Ambient temperature 30 °C. PLA values are for flat-printed (XY) strength.

| Material | Young's modulus | Poisson's ratio | Yield strength | Density |
|---|---|---|---|---|
| PLA (printed) | 3.2 GPa | 0.36 | 51 MPa | 1.24 g/cm³ |
| Aluminium 6061 | 68.9 GPa | 0.33 | 276 MPa | 2.70 g/cm³ |
| Screw steel | 210 GPa | 0.30 | 207 MPa | 7.85 g/cm³ |

- **Fusion static stress:** linear study, parabolic elements (136,782 nodes and 81,525 elements in Study 1), no adaptive refinement, bonded contacts, bore fully fixed, 100 N rearward on a front face of the shield.
- **Independent check:** a custom quadratic-tetrahedron solver (242,388 nodes), five load cases.
- **Impact:** kinetic energy of a road stone against the energy the guard can store before failure.
- **Airflow:** a custom lattice-Boltzmann model, 3 mm cells, with simple cylinders for the hand and grip.

![Constraint and load](figures/setup.png)

## Static stress

Full Fusion reports (download and open in a browser): [Study 1, PLA](fusion/study1_pla.html) · [Study 2, 6061 backbone](fusion/study2_6061.html)

| Result at 100 N | Study 1: PLA arm | Study 2: 6061 arm |
|---|---|---|
| Minimum safety factor (target 2.0) | 0.228 | 1.234 |
| Peak von Mises stress | 223.6 MPa | 223.0 MPa |
| Maximum deflection (shield free tip) | 124.2 mm | 6.17 mm |
| Custom solver, maximum deflection | 115.7 mm | 5.4 mm |
| Custom solver, peak stress | 123 MPa | 119 MPa |

Both studies put the peak stress in the backbone arm, about 35–40 mm forward of the ring centre. Deflections agree within 15 %. Fusion's peak stress is about 1.8 times the custom solver's, so it is probably a local peak that needs a finer mesh. That gap is why failure loads are given as ranges. The 124 mm figure is beyond what a linear study can predict: the PLA arm would break first.

**Study 1, PLA**

![Study 1 results](figures/study1.png)

**Study 2, 6061 backbone**

![Study 2 results](figures/study2.png)

## Impact at 30 to 80 km/h

A 20 g stone carries more energy than the PLA guard can store at all five speeds. The guard stores about 0.1–0.5 J before failure, which such a stone reaches at roughly 11–25 km/h.

| Speed | Stone energy, 20 g | Energy into bending the PLA guard | Result |
|---|---|---|---|
| 30 km/h | 0.69 J | 0.65 J | breaks |
| 50 km/h | 1.93 J | 1.81 J | breaks |
| 60 km/h | 2.78 J | 2.61 J | breaks |
| 75 km/h | 4.34 J | 4.08 J | breaks |
| 80 km/h | 4.94 J | 4.64 J | breaks |

Other hit positions, per 100 N on the PLA guard (custom solver):

| Load case | Deflection at load | Arm stress | Shield stress |
|---|---|---|---|
| Shield centre | 36 mm | 101 MPa | 3 MPa |
| Upper mesh band | 38 mm | 103 MPa | 29 MPa |
| Free end | 201 mm | 235 MPa | 31 MPa |
| Side load, tip-over | 49 mm | 107 MPa | 73 MPa |

- A tip-over puts hundreds of joules into the guard and breaks either version's shield.
- The 6061 arm bends instead of snapping. Its elastic store (0.1–0.6 J) is still below a 20 g stone at 30 km/h; plastic bending was not modelled.
- This static-energy method ignores local denting and damping. Treat it as a screening estimate. No event simulation was run.

![Impact results](figures/impact.png)

## Airflow

The guard halves the air speed ahead of the hand, with under 6 N of drag up to 80 km/h. Air at 30 °C (1.164 kg/m³).

| Speed | Guard drag | Air speed ahead of hand, no guard | With guard |
|---|---|---|---|
| 30 km/h | 0.8 N | 19 km/h | 10 km/h |
| 50 km/h | 2.3 N | 32 km/h | 16 km/h |
| 60 km/h | 3.4 N | 39 km/h | 19 km/h |
| 75 km/h | 5.2 N | 49 km/h | 24 km/h |
| 80 km/h | 6.0 N | 52 km/h | 26 km/h |

Drag coefficient is about 1.54 on a 0.0134 m² frontal area, with about ±30 % uncertainty from the coarse grid. At 80 km/h, drag puts about 7 MPa in the arm and deflects the PLA guard about 3 mm.

![Airflow with and without the guard](figures/airflow.png)

![Drag and air speed](figures/airflow_charts.png)

## Before any road use

| Area | Status | Needed |
|---|---|---|
| Arm strength, PLA | Fails at 100 N | Do not fit on the road |
| Arm strength, 6061 | Marginal: 1.23 against a target of 2.0 | Thicken near the ring and re-simulate |
| Shield material | PLA can soften in sun (55–60 °C) | PETG, ASA or nylon, then re-check |
| Controls | Not verified | Full-lock, lever and throttle checks |
| Single bar-end mount | Rotation not analysed | Anti-rotation feature or second clamp |
| Width | Shield reaches about 40 mm past the bar end | Allow about 80 mm extra overall in traffic |
| Vibration and fatigue | Not analysed | Staged test rides with inspections |

Proposed checks before a first ride (not a certification standard):

- Hang 10 kg at the shield centre for 1 minute: no permanent bend, under 10 mm deflection.
- Turn to both locks: no contact with tank, mirrors, cables or fairing.
- Pull both levers fully: clear of the guard even when it is pushed rearward.
- Open and release the throttle: it snaps shut at every steering angle.
- Push down on the free end: the guard does not rotate on the bar.
- Ride 5 km off public roads, then inspect screws, clips and ring. Repeat at 50 km and 250 km.

## Limitations

Linear static studies with a rigidly fixed bore, bonded clips and screws, and uniform PLA. Clip strength, fatigue, vibration and screw pull-out were not analysed. Clearance at full lock, throttle gap and ring rotation are unverified on the bike.

## Material data sources

- [Prusament PLA technical data sheet](https://www.matterhackers.com/r/xFvGl8)
- [Polymaker PolyLite PLA](https://polymaker.com)
