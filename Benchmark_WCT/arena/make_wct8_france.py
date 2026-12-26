#!/usr/bin/env python3
"""Write the two WCT8 France arenas from the UBC40 measurements.

    python arena/make_wct8_france.py
    python arena/make_wct8_france.py --check

See measure/wct8_france.md for the broadcasts, scale and independent checks.
FIT = measured from multiple views. ONE = detail read in one view relative
to a measured board. EST = inferred construction, including hidden posts,
48 mm tubes, colours and the placement of the robot starts.
"""
import argparse
import json
import math
import runpy
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "measure" / "wct8_france_readings.py"
FIT = json.loads(SOURCE.with_suffix(".fit.json").read_text())
V = {**FIT["values"], **FIT["fixed"]}
LAYOUT = runpy.run_path(str(SOURCE))
LIMIT = V["side"] / 2
HALF = 6.0                       # competition lines, as in wct_quad_v4
R = 0.024                        # EST tube radius
T = 0.018                        # published board thickness
COLOURS = {"steel": ".40 .42 .44 1", "beam": ".16 .16 .18 1", "green": ".18 .65 .32 1",
           "blue": ".12 .33 .62 1", "red": ".67 .09 .12 1", "panel": ".13 .16 .30 1"}


def numbers(*values):
    return " ".join(f"{round(x, 5) or 0:g}" for x in values)


class Board:
    """FIT footprint and the heights at the two ends, including an incline."""

    def __init__(self, name):
        x, y, _, width, depth = LAYOUT["BOARDS"][name]
        self.name = name
        self.w, self.e = V[x] - V[width] / 2, V[x] + V[width] / 2
        self.s, self.n = V[y] - V[depth] / 2, V[y] + V[depth] / 2
        # EST trim projecting ends to the same equipment envelope as the Quad.
        # Keep the measured inner end of the east bench and its inset legs.
        self.w, self.e = max(-LIMIT, self.w), min(LIMIT, self.e)
        self.s, self.n = max(-LIMIT, self.s), min(LIMIT, self.n)
        self.x, self.y = (self.w + self.e) / 2, (self.s + self.n) / 2
        self.z = V[LAYOUT["TOP"][name]]
        self.other = V.get(name + ".other", self.z)
        self.along_y = name in ("step", "link")

    def add(self, world):
        # Offset the box by half the thickness along the local normal, so
        # the fitted points are on its top face even on the northern ramp.
        dx, dy, rise = self.e - self.w, self.n - self.s, self.other - self.z
        pitch = math.atan2(rise, dy if self.along_y else dx)
        shift = T / 2 * math.sin(pitch)
        h = (self.z + self.other - T * math.cos(pitch)) / 2
        if self.along_y:
            size, pos, turn = (dx, math.hypot(dy, rise)), (self.x, self.y + shift, h), (pitch, 0, 0)
        else:
            size, pos, turn = (math.hypot(dx, rise), dy), (self.x + shift, self.y, h), (0, -pitch, 0)
        colour = "beam"
        if self.name in ("red", "blue", "west", "east", "tray", "sled", "left", "right"):
            colour = "blue"
        if self.name in ("front_c", "bay", "bridge", "link", "catwalk", "step"):
            colour = "green"
        ET.SubElement(world, "geom", name=self.name, type="box", material=colour, pos=numbers(*pos),
                      size=numbers(size[0] / 2, size[1] / 2, T / 2), euler=numbers(*map(math.degrees, turn)))


def tube(world, name, a, b):
    ET.SubElement(world, "geom", name=name, type="capsule", material="steel",
                  size=numbers(R), fromto=numbers(*a, *b))


def post(world, name, x, y, z):
    tube(world, name, (x, y, R), (x, y, z))


def frame(world, board, *, west=None, east=None, closed=None):
    """EST four legs and two crossbars below each level top, open unless panelled."""
    name, z = board.name, board.z - T - R
    w = board.w + R if west is None else west
    e = board.e - R if east is None else east
    s, n = board.s + R, board.n - R
    for side, x in (("w", w), ("e", e)):
        post(world, name + "_s" + side, x, s, z)
        post(world, name + "_n" + side, x, n, z)
        tube(world, name + "_" + side, (x, s, z), (x, n, z))
    for side, y in (("s", s), ("n", n)):
        tube(world, name + "_rim_" + side, (w, y, z), (e, y, z))
    if name in ("west", "east", "left", "right", "sled", "tray"):
        for side, x in (("w", w), ("e", e)):
            tube(world, name + "_foot_" + side, (x, s, R), (x, n, R))
    if closed:
        for side, x in (("west", w), ("east", e)):
            ET.SubElement(world, "geom", name=name + "_" + side, type="box", material=closed,
                          pos=numbers(x, board.y, z / 2), size=numbers(T / 2, (n - s) / 2, z / 2))
        for side, y in (("south", s), ("north", n)):
            ET.SubElement(world, "geom", name=name + "_" + side, type="box", material=closed,
                          pos=numbers(board.x, y, z / 2), size=numbers((e - w) / 2, T / 2, z / 2))


def structures(world):
    boards = {name: Board(name) for name in LAYOUT["BOARDS"] if name != "floor"}
    world.append(ET.Comment(" FIT board tops, with the outer ends trimmed to the equipment envelope. "))
    for board in boards.values():
        board.add(world)
    world.append(ET.Comment(" EST supporting frames and panels. See make_wct8_france.py for the measured joints. "))
    for name in ("red", "blue", "west", "east", "left", "right", "tray", "sled", "front_e", "front_w",
                 "tower_w", "tower_e", "ridge", "south", "north"):
        inset = -LIMIT + .24 if name in ("south", "north") else None
        frame(world, boards[name], west=inset, closed={"red": "red", "blue": "panel"}.get(name))
    frame(world, boards["bench"], east=min(V["bench.legs"], LIMIT - R))
    scaffolds(world, boards)


def scaffolds(world, boards):
    # EST connect independently fitted ends with the tubes below their edges.
    # The ends differ by a few centimetres even where the boards meet in A.
    bridge, link, tray = boards["bridge"], boards["link"], boards["tray"]
    for i, y in enumerate((bridge.s + R, bridge.n - R)):
        z = bridge.z - T - R
        tube(world, f"bridge_support_{i}", (boards["left"].e - R, y, z), (boards["right"].w + R, y, z))
    for i, x in enumerate((link.w + R, link.e - R)):
        tube(world, f"link_support_{i}", (x, link.s, link.z - R), (x, tray.s + R, tray.z - R))
        tube(world, f"link_joint_{i}", (x, link.s, link.z - R), (x, link.s, boards["front_w"].z - R))

    # FIT height of the east hoop. ONE west hoop mirrored from D.
    for side, sign in (("e", 1), ("w", -1)):
        front = boards["front_" + side]
        x = front.x + sign * ((front.e - front.w) / 2 - R)
        s, n = front.s + R, front.n - R
        z = (V["front_se.z"] + V["front_ne.z"]) / 2
        for end, y in (("s", s), ("n", n)):
            tube(world, "hoop_" + side + end, (x, y, front.z - T - R), (x, y, z))
        tube(world, "hoop_" + side, (x, s, z), (x, n, z))
        tube(world, "stay_" + side, (x, s, front.z - T - R), (x, -HALF, R))
        # EST small change in level at the centre beam and the connecting rails.
        inner = 2 * front.x - x
        centre = boards["front_c"]
        for i, y in enumerate((s, n)):
            tube(world, f"join_{side}{i}", (inner, y, centre.z - R), (centre.x, y, centre.z - R))

    # FIT red corner height. ONE rails on its west side in E.
    red = boards["red"]
    x, s, n, z = red.w + R, red.s + R, red.n - R, V["red_sw.z"]
    for end, y in (("s", s), ("n", n)):
        tube(world, "red_post_" + end, (x, y, red.z - T - R), (x, y, z))
    for i, h in enumerate((red.z + .45, z - .5, z)):
        tube(world, f"red_rail_{i}", (x, s, h), (x, n, h))

    # FIT outboard rail heights. ONE lower rim in B and C. EST mirror the
    # middle rail on the west, brace positions and the inner diagonal.
    for side, sign in (("east", 1), ("west", -1)):
        deck = boards[side]
        if side == "east":
            x, z = (V["east_se.x"] + V["east_ne.x"]) / 2, (V["east_se.z"] + V["east_ne.z"]) / 2
        else:
            x, z = V["west_sw.x"], V["west_sw.z"]
        inner = deck.x - sign * ((deck.e - deck.w) / 2 - R)
        s, n = deck.s + R, deck.n - R
        for end, y in (("s", s), ("n", n)):
            post(world, side + "_outer_" + end, x, y, z)
            tube(world, side + "_base_" + end, (inner, y, R), (x, y, R))
        for i, h in enumerate((V["east_mid.z"], z)):
            tube(world, f"{side}_rail_{i}", (x, s, h), (x, n, h))
        tube(world, side + "_diagonal", (x, n, deck.z), (x, deck.y, z))
        tube(world, side + "_cross", (x, n, deck.z + .44), (inner, n, deck.z + .44))
        post(world, side + "_inner", inner, n, deck.z + .44)

    # ONE ladder and extensions of the Sisters in C. EST rung separation.
    south, north = boards["south"], boards["north"]
    for deck in (south, north):
        tube(world, deck.name + "_stub", (-LIMIT + .24, deck.s + R, .68), (-LIMIT + R, deck.s + R, .68))
    for i, h in enumerate((.35, .63, .91)):
        tube(world, f"rung_{i}", (south.e - R, south.n - R, h), (north.e - R, north.s + R, h))

    # ONE tray end panel in C, ridge rail in A, small side step in H.
    tray, ridge, sled = boards["tray"], boards["ridge"], boards["sled"]
    ET.SubElement(world, "geom", name="tray_panel", type="box", material="beam",
                  pos=numbers(tray.w + R, tray.y, tray.z / 2), size=numbers(T / 2, (tray.n - tray.s) / 2, tray.z / 2))
    tube(world, "ridge_rail", (ridge.w + R, ridge.s + R, 1.22), (ridge.w + R, ridge.n - R, 1.22))
    x = sled.w + .14
    ET.SubElement(world, "geom", name="side_step", type="box", material="green",
                  pos=numbers(x, sled.y, .76), size=numbers(.14, .86, T / 2))
    for end, y in (("s", sled.y - .83), ("n", sled.y + .83)):
        post(world, "step_" + end, x, y, .96)
    tube(world, "step_rail", (x, sled.y - .83, .96), (x, sled.y + .83, .96))

    # EST supports at the open ends of the inclines, and rails to the towers.
    for name in ("catwalk", "bay", "ramp"):
        b = boards[name]
        x, z = (b.w + R, b.z) if name == "catwalk" else (b.e - R, b.other)
        for end, y in (("s", b.s + R), ("n", b.n - R)):
            post(world, name + "_" + end, x, y, z - R)
        tube(world, name + "_foot", (x, b.s + R, R), (x, b.n - R, R))
    step = boards["step"]
    for side, x, table in (("w", step.w + R, "left"), ("e", step.e - R, "right")):
        tower, deck = boards["tower_" + side], boards[table]
        tube(world, "climb_" + side, (deck.x, deck.n, deck.z), (x, step.s, step.z - R))
        tube(world, "rise_" + side, (x, step.n, step.other - R), (tower.x, tower.s + R, tower.z - R))
        edge = tower.w + R if side == "w" else tower.e - R
        tube(world, "tower_rail_" + side, (edge, tower.s + R, 1.12), (edge, tower.n - R, 1.12))
        span = boards["catwalk" if side == "w" else "bay"]
        end = span.e if side == "w" else span.w
        for i, y in enumerate((span.s + R, span.n - R)):
            tube(world, f"span_{side}{i}", (edge, max(y, tower.s + R), span.other - R), (end, y, span.other - R))
        if side == "e":
            tube(world, "bay_post", (edge, tower.s + R, 1.12), (edge, span.y, span.other - R))
    ramp, tower = boards["ramp"], boards["tower_e"]
    for i, y in enumerate((ramp.s + R, ramp.n - R)):
        tube(world, f"ramp_support_{i}", (tower.e - R, y, tower.z - R), (ramp.e - R, y, ramp.other - R))


def document(walls):
    root = ET.Element("mujoco", model="wct8_france_walls" if walls else "wct8_france")
    root.append(ET.Comment(" Generated by make_wct8_france.py from measure/wct8_france_readings.fit.json. "))
    if walls:
        ET.SubElement(root, "include", file="wct8_france.xml")
        body = ET.SubElement(ET.SubElement(root, "worldbody"), "body", name="walls")
    else:
        ET.SubElement(root, "compiler", angle="degree", autolimits="true")
        ET.SubElement(root, "option", timestep="0.002", gravity="0 0 -9.81")
        visual = ET.SubElement(root, "visual")
        ET.SubElement(visual, "global", offwidth="1600", offheight="1200")
        ET.SubElement(visual, "headlight", ambient=".4 .4 .4", diffuse=".5 .5 .5", specular=".1 .1 .1")
        asset = ET.SubElement(root, "asset")
        for name, rgba in COLOURS.items():
            ET.SubElement(asset, "material", name=name, rgba=rgba, specular="0.1")
        ET.SubElement(ET.SubElement(root, "default"), "geom", friction="1.0 0.005 0.0001", condim="3",
                      contype="1", conaffinity="1", solref="0.005 1", solimp="0.95 0.99 0.001")
        body = ET.SubElement(root, "worldbody")
        ET.SubElement(body, "light", name="overhead", pos="0 0 14", dir="0 0 -1", cutoff="80", castshadow="false", diffuse=".55 .55 .55")
        ET.SubElement(body, "camera", name="top", pos="0 0 22", fovy="40")
        ET.SubElement(body, "camera", name="persp", pos="14 -14 11", xyaxes="1 1 0 -10.4 10.4 28", fovy="45")
        ET.SubElement(body, "geom", name="floor", type="plane", size="15 15 .1", rgba=".86 .81 .74 1")
    for side, dx, dy in (("north", 0, 1), ("south", 0, -1), ("east", 1, 0), ("west", -1, 0)):
        if walls:
            size = (.05, 7.25, 1) if dx else (7.25, .05, 1)
            ET.SubElement(body, "geom", name="wall_" + side[0], type="box", size=numbers(*size),
                          pos=numbers(dx * 7.10, dy * 7.10, 1), rgba=".5 .5 .5 0")
        else:
            size = (.025, 6.025, .001) if dx else (6.025, .025, .001)
            ET.SubElement(body, "geom", name="line_" + side, type="box", size=numbers(*size),
                          pos=numbers(dx * HALF, dy * HALF, .001), material="blue", group="2", contype="0", conaffinity="0")
    if not walls:
        structures(body)
        ET.SubElement(body, "site", name="spawn_chaser", pos="0 -2.5 0", size=".1", rgba="1 .2 .2 0")
        for i, (x, y) in enumerate(EVADERS):
            ET.SubElement(body, "site", name=f"evader_start_{i}", pos=numbers(x, y, 0), size=".1", rgba=".1 .2 1 0")
    ET.indent(root)
    return ET.tostring(root, encoding="unicode") + "\n"


EVADERS = [(-2.8, .6), (-5.4, 2), (-5.5, 5.4), (-2.5, 5.2), (-5.3, -1.9), (2.2, 4.7), (5.4, 4.7), (5.3, 1)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="verify the two checked-in XML files")
    args = parser.parse_args()
    for walls in (False, True):
        path = HERE / ("wct8_france_walls.xml" if walls else "wct8_france.xml")
        text = document(walls)
        if args.check:
            if not path.is_file() or path.read_text() != text:
                raise SystemExit(f"Run make_wct8_france.py to regenerate {path.name}")
            print(f"checked {path.name}")
        else:
            path.write_text(text)
            print(f"wrote {path.name}")
