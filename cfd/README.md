# Airflow simulation (CFD)

A small lattice-Boltzmann model of the air around a hand on the grip, with and without the guard. It is a screening estimate, not a validated CFD study.

![3D streamlines with and without the guard](images/streamlines_3d.png)

## Results

![Streamlines seen from the side](images/streamlines_side.png)

![Velocity slices](images/velocity_slices.png)

![Drag and air speed against riding speed](images/drag_and_air_speed.png)

| Quantity | No guard | With guard |
|---|---|---|
| Mean air speed just ahead of the hand, as a share of riding speed | 0.65 | 0.32 |
| Drag area (C<sub>d</sub>A) of the guard | n/a | 0.0207 m² |
| Drag on the guard at 30 / 80 km/h | n/a | 0.8 / 6.0 N |

Behind the guard the hand sits in slow, swirling air, partly flowing back towards the guard.

## Method

| Setting | Value |
|---|---|
| Solver | D3Q19 lattice Boltzmann (BGK) with a Smagorinsky turbulence model (C<sub>s</sub> = 0.17) |
| Grid | 124 × 150 × 100 cells of 3 mm (372 × 450 × 300 mm) |
| Reynolds number | 1.4 × 10⁵ on the 105 mm shield height |
| Steps | 3600, averaged over the second half |
| Geometry | Guard cells are those at least 35 % filled; hand and grip are cylinders |

## Read the numbers with care

- There is **one run per case**. Values at 30 to 80 km/h are scaled from it (drag with speed squared, air speed in proportion), not simulated separately.
- No grid-refinement study and no comparison with a wind tunnel or road test.
- The 3 mm cells are coarse for the Voronoi holes and thin walls.
- The guard fills about 12 % of the domain cross-section, which probably raises drag and the speed around the edges.
- No bike, rider or windscreen is modelled.

## Run it

```bash
cd cfd
pip install -r requirements.txt
python lbm.py 0     # hand only
python lbm.py 1     # hand + guard
python plot.py      # writes images/
```

Each run took about 15 minutes on 2 CPU cores. The flow fields go to `out/`, which is not committed.

| File | Purpose |
|---|---|
| [`voxelize.py`](voxelize.py) | Reads the STL parts and marks the filled cells |
| [`lbm.py`](lbm.py) | The flow solver |
| [`plot.py`](plot.py) | Streamlines, slices and charts |
| [`results/`](results) | Numbers from the runs shown above |

**Reproducibility note:** the results and images here come from the original runs, which built the guard cells from a mesh of the CAD (STEP) model. `voxelize.py` builds them from the published STL files instead; its cells overlap the original ones by 92 %. The solver has not been run to completion with this new input, so expect somewhat different numbers.
