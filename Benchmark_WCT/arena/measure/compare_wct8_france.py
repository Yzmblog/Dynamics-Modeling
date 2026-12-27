"""Compare the two 2026 fits before either generator trims or rounds the boards.

    python arena/measure/compare_wct8_france.py

Both origins are at the floor centre, with the start to the south. Neither
fit is rescaled. The two cameras for the checks are fitted afresh for each
layout, leaving out the point that views.check is about to predict.
"""
import json
import math
from pathlib import Path
from statistics import median
from types import SimpleNamespace

import views

HERE = Path(__file__).resolve().parent
PAIRS = {
    "front_w": "fl_L", "front_c": "fl_C", "front_e": "fl_R",
    "tray": "lt", "link": "lt_plank", "red": "lzb", "north": "ss_N", "south": "ss_S",
    "west": "tc", "catwalk": "tcc", "tower_w": "mt_W", "tower_e": "mt_E",
    "step": "mt_lad", "bay": "bay_beam", "ramp": "ramp", "east": "lbay",
    "left": "ltb", "bridge": "tcn", "right": "rtb", "lower": "plank", "upper": "sl_w",
    "sled": "sl", "ridge": "rg", "bench": "bn", "blue": "rt",
}


def fit(name):
    path = HERE / (name + "_readings.py")
    data = json.loads(path.with_suffix(".fit.json").read_text())
    return views.load(path), {"0": 0, **data["fixed"], **data["values"]}


def compare():
    france, f = fit("wct8_france")
    wct7, p = fit("wct2026")
    assert set(PAIRS) == set(france.BOARDS) - {"floor"}
    assert set(PAIRS.values()) == set(wct7.BOARDS) - {"floor", "bank", "plate"}
    offsets, heights, widths, depths = [], [], [], []
    print("France       WCT 7        offset (cm)    dz (cm)    dE-W (cm)    dN-S (cm)")
    for a, b in PAIRS.items():
        x, y, _, width, depth = (f[k] for k in france.BOARDS[a])
        x7, y7, _, w7, d7 = (p[k] for k in wct7.BOARDS[b])
        if b in wct7.NORTHWARD:
            w7, d7 = d7, w7
        dw, dd = 100 * (width - w7), 100 * (depth - d7)
        widths.append(abs(dw))
        depths.append(abs(dd))
        dx = math.hypot(x - x7, y - y7)
        # Height at the centre of a slope is the mean of its two ends.
        z = f[france.TOP[a]]
        z8 = (z + f.get(a + ".other", z)) / 2
        levels = [p[b + "." + key] for key in wct7.GUESS[b][-1]]
        z7 = sum(levels) / len(levels)
        offsets.append(100 * dx)
        heights.append(100 * abs(z8 - z7))
        print(f"{a:12} {b:12} {100 * dx:10.1f} {100 * (z8 - z7):11.1f} {dw:11.1f} {dd:11.1f}")
    print(f"Median offset {median(offsets):.1f} cm, median absolute height change {median(heights):.1f} cm")
    print(f"Median absolute span changes, E-W {median(widths):.1f} cm, N-S {median(depths):.1f} cm")

    # WCT 7 uses local long and short axes. A board running north has its
    # first axis northward and its second westward. Preserve the fitted yaw.
    rows = []
    for view, part, east, north, height, u, v in france.CHECKS:
        board = "floor" if part == "floor" else PAIRS[part]
        if board in wct7.NORTHWARD:
            east, north = north, -east
        level = "0" if height == "0" else board + ".top"
        assert level in p, "Only level board tops and their feet occur in the check frames"
        rows.append((view, board, east, north, level, u, v))

    for name, geometry, held, readings in (("WCT 7", wct7, p, rows), ("France", france, f, france.CHECKS)):
        data = SimpleNamespace(SIZE=france.SIZE, CAMERAS=france.CAMERAS, PIXEL=france.PIXEL, CHECKS=readings)
        options = dict(boards=geometry.BOARDS, roll=getattr(france, "ROLL", None), last=france.LAST_STAGE)
        for view, result in views.check(data, held, france.START, options).items():
            print(f"{name} on {view}, {result['readings']} readings, median {result['median_px']} px")


if __name__ == "__main__":
    compare()
