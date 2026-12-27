# WCT8 France at UBC40, 24–25 October 2026

The [event report](https://www.worldchasetag.com/news/wct8-france-sauvages-end-parkour59s-reign-in-historic-final)
identifies the venue. Times below are seconds from the start of each linked recording at 1920 × 1080.
The two group-stage frames were set aside **before** measuring the knockout footage.
They test another day of filming, including any movement of equipment between days.
The [materials list](../../docs/MATERIALS.md) records the two publishers, the seconds read,
the event report and the Quad specification. No broadcast images are distributed here.

| Frame | Recording and time | What identifies the view |
|---|---|---|
| A | [Knockouts, 1708.5](https://youtu.be/j24g90Ji0M4?t=1708) | South-east, blue box nearest, green wall across the floor |
| B | [Knockouts, 1715.9](https://youtu.be/j24g90Ji0M4?t=1715) | North-east, black ramp on the right |
| C | [Knockouts, 1918.0](https://youtu.be/j24g90Ji0M4?t=1918) | North-west, elevated, two parallel beams on the right |
| D | [Knockouts, 7014.5](https://youtu.be/j24g90Ji0M4?t=7014) | South-west, red box and front strut |
| E | [Knockouts, 1745.8](https://youtu.be/j24g90Ji0M4?t=1745) | Lower view across the red box |
| F | [Knockouts, 7011.7](https://youtu.be/j24g90Ji0M4?t=7011) | Low view of the north-west platform from outside the line |
| G, check only | [Group stage, 3181.0](https://youtu.be/4-k6xHMNsZ0?t=3181) | South-east, blue box and ridge |
| H, check only | [Group stage, 3614.0](https://youtu.be/4-k6xHMNsZ0?t=3614) | North-west, tables and parallel beams |

South is the start side. The reference length is the [competition Quad's published 12.1 m side](https://www.worldchasetag.com/quad),
measured across the equipment envelope. The sloping apron outside the boundary is excluded.
The specification also gives the 18 mm board thickness. Check the reconstruction against the footage
before borrowing any other dimensions from the standard Quad. In particular the two central tables
are open underneath and connected by a narrow board.

## Reproduce the measurements

From `Benchmark_WCT`, with your own full-resolution frames:

```sh
python arena/measure/views.py arena/measure/wct8_france_readings.py
python arena/measure/look.py draw arena/measure/wct8_france_readings.py G G.jpg G-overlay.png
python arena/measure/look.py draw arena/measure/wct8_france_readings.py H H.jpg H-overlay.png
```

A–F give six camera poses from four corners of the floor. The joint fit of 337 readings has
a median residual of 4.65 pixels. Its largest residual (22.5 px) is on the green link to
the tray, where the end disappears behind the front beam in B. The top is modelled as a
single incline. Another 28 observations place seven rail joints and the two short green boards beside
the sled with the cameras fixed (median 1.21 px). In B and C the two tops can be distinguished
at 1.14 m and 0.96 m. The far end of the east bench in C is hidden by the wooden gantry.
The two posts were measured separately from the overhang.

| Independent frame | Points | Median miss | Largest miss |
|---|---:|---:|---:|
| G | 39 | 5.3 px / 3.7 cm | 16.2 px / 11.8 cm |
| H | 43 | 3.9 px / 3.8 cm | 20.9 px / 25.8 cm |

For each prediction, `views.py` holds the geometry fixed and fits the camera to the
other points in that frame. The centimetres convert the image residual at the point's
distance. They do not measure absolute 3D accuracy. The largest discrepancy in H is at
the junction of the bench and the high beam, where the edges overlap. These checks
cover visible corners. The two short green boards, hidden supports and tubular frames have no
independent error estimate.

## Comparison with WCT 7

The two broadcasts show the same arrangement of obstacles. Each of the 25 board tops
measured at UBC40 has a counterpart in the [WCT 7 fit](wct2026_readings.py).
Run `python arena/measure/compare_wct8_france.py` from `Benchmark_WCT` to see each pair
and repeat the checks below. The comparison uses the fitted dimensions before either
generator trims any boards. Both floors are centred at the origin with the start to
the south. There is no further alignment or change of scale.

The median horizontal distance between paired centres is **8.0 cm**. The largest is
**25.3 cm** at the north-west platform. The median absolute difference in centre
height is **3.4 cm**, taking the mean of the two end heights on a slope.
The corresponding differences in board dimensions are **2.5 cm** east–west and
**2.3 cm** north–south, using the nearest compass axis for each side. Signed changes
in the script are UBC40 minus WCT 7.

How well does the WCT 7 fit alone predict the two UBC40 frames? For each geometry
we repeat the same camera fit leaving out one point at a time, with the same starting
poses and pixel readings. Neither geometry uses G or H in its fit.

| UBC40 frame | Points | WCT 7 median miss | UBC40 median miss |
|---|---:|---:|---:|
| G | 39 | 6.7 px | 5.3 px |
| H | 43 | 4.9 px | 3.9 px |

The UBC40 fit improves both predictions by about a pixel. This gives little evidence
for a distinct layout. The WCT 7 scale is uncertain by about 3% and the UBC40 fit
assumes a square floor and axis-aligned boards. These choices can shift the estimated
centres. The two simulations also treat the bank and supports differently. WCT 7
includes a solid bank and a starter plate, both excluded from the UBC40 model
and from the board comparison.
