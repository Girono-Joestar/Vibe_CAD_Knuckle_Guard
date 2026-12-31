# Vibe_CAD_Knuckle_Guard

3D-printable, bar-end mounted knuckle guard for the **Bajaj Pulsar N160 USD Single Seat**, with a Voronoi-patterned shield. Designed in Fusion 360.

![Front face of the shield, with Voronoi cut-outs and red accents](images/front_face.png)

> **Wind and splash protection only. Not crash protection.**
> Status: not yet printed or fit-tested.

## Why I made this

Ever since I bought my first bike, I've wanted to add knuckle guards, for both protection and looks. As a mechanical engineer I didn't want just any off-the-shelf part. I wanted to design my own.

Between academics and work, finding time to sit down and CAD it from scratch was always a challenge. That's where **vibe CADing** came in: I designed this one by prompting Claude inside Autodesk Fusion (through the Fusion connector), without modelling it by hand. Pair that with affordable 3D printing, and the gap between having an idea and holding it gets a lot smaller.

## The design

| Assembled | Inside, with the two screws |
|:---:|:---:|
| <img src="images/iso.png" alt="Isometric view of the guard" width="320"> | <img src="images/inside.png" alt="Inside view showing the backbone and screws" width="420"> |

<p align="center"><img src="images/top.png" alt="Top view showing the path of the backbone from bar end to shield" width="520"><br><em>Top view: from the bar end, around the lever, to the shield</em></p>

## Parts

| File | Size (mm) | Estimated print weight, with supports |
|---|---|---|
| [`stl/Backbone_6061.stl`](stl/Backbone_6061.stl) | 113 × 168 × 36 | ~60 g |
| [`stl/Shield.stl`](stl/Shield.stl) | 200 × 83.5 × 104.7 | ~77 g |

`6061` is the component name from the CAD model; the printing advice below is for plastic.

**Hardware:** 2 × M4 × 16 countersunk screws (ISO 10642). The bar-end bolt may need to be about 5 mm longer than stock, so check yours.

**Fit:** designed around a Pulsar P150 Single Disc, 2022-23 handlebar (JR151053 | 56JR9J4X) fitted to the N160. Measure your own bar before printing.

## Printing

| | Backbone | Shield |
|---|---|---|
| Material | PETG | PETG |
| Walls / infill | 100 % infill | 3 walls, 15 % infill |
| Orientation | Flat | Tilted, front face down |
| Supports and brim | Yes | Yes |

The STL files are in model orientation, so orient them in your slicer. Both fit a 220 × 220 mm bed.

## Assembly

1. Clip the shield onto the backbone, then heat each M4 screw and press it into place.
2. Mount the backbone ring at the bar end with the bar-end bolt.
3. Before riding, check full steering lock and lever travel.

## Strength

Fusion 360 static analysis with 100 N at the centre of the shield:

| Material | Safety factor | Displacement |
|---|---|---|
| PLA | 0.23 (fails) | 124 mm |
| Aluminium 6061 | 1.23 | 6.17 mm |

PETG was not simulated. A rough estimate puts failure of a printed backbone at 20 to 50 N, so expect it to break in a fall or a knock.

Full method, figures and Fusion reports: [analysis/](analysis/README.md).

## Airflow

[![3D streamlines with and without the guard](cfd/images/streamlines_3d.png)](cfd/README.md)

The air just ahead of the hand slows to about half. Code, results and limits: [cfd/](cfd/README.md).

## Licence

© 2026 Rishab Iyer. **All rights reserved.** Personal, non-commercial use is allowed under the terms in [LICENSE](LICENSE). Selling or redistributing the files or parts is not.
