"""WCT8 France, UBC40. Fit with python arena/measure/views.py arena/measure/wct8_france_readings.py.

Fit A–F from https://www.youtube.com/watch?v=j24g90Ji0M4
Check G and H from https://www.youtube.com/watch?v=4-k6xHMNsZ0
See wct8_france.md for the exact seconds and scale.
Metres from the centre, x east, y north, z up. The Starter Plate is on the south side.
Pixels are on the full HD image. Only identifiable corners are included.
"""
SIZE, CAMERAS, READINGS, START, BOARDS, CHECKS = {}, {}, [], {}, {}, []
FIXED = {"side": 12.1}
PIXEL = 6.0
LAST_STAGE = True


def camera(view, x, y, z, yaw, pitch, focal):
    SIZE[view] = (1920, 1080)
    names = tuple(f"cam{view}.{k}" for k in "x y z yaw pitch roll focal bend".split())
    CAMERAS[view] = names
    START.update(zip(names, (x, y, z, yaw, pitch, 0, focal, 0)))


camera("A", 7, -7, 3, -0.73, 0.42, 1100)
camera("B", 7, 7, 3, -2.38, 0.43, 1100)
camera("C", -9, 9, 5, 2.35, 0.4, 1800)
camera("D", -7, -7, 2.5, 0.75, 0.32, 1100)


def board(name, x, y, span, depth, height):
    """Sides parallel to the lines. Equal dimensions share a parameter."""
    names = [f"{name}.x", f"{name}.y", "0"]
    START.update({names[0]: x, names[1]: y})
    for key, value in zip(("width", "depth", "top"), (span, depth, height)):
        if isinstance(value, str):
            names.append(value)
        else:
            param = f"{name}.{key}"
            START[param] = value
            names.append(param)
    BOARDS[name] = tuple(names[:5])
    TOP[name] = names[5]


TOP = {}
BOARDS["floor"] = ("0", "0", "0", "side", "side")
TOP["floor"] = "0"
board("red", -4, -3, 1.22, 1.22, 0.6)
board("blue", 4, -2.8, 1.22, 0.7, 0.68)
board("west", -4, 3.6, 1.22, 1.8, 0.6)
board("east", 3.9, 3.6, "west.width", "west.depth", "west.top")
board("left", -1.4, 1.4, 1.07, "left.width", "west.top")
board("right", 1.4, 1.4, "left.width", "left.width", "west.top")
board("tray", -2, -1, 1.2, 0.7, 0.85)
board("sled", 3, -0.8, 1.4, 0.8, 0.35)


def corners(view, part, sw=None, se=None, ne=None, nw=None, *, feet=False, loose=False):
    """SW, SE, NE, NW in world order, regardless of the camera."""
    target = CHECKS if view in ("G", "H") else READINGS
    if loose:
        target = LOOSE
    for (a, b), uv in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), (sw, se, ne, nw)):
        if uv is not None:
            target.append((view, part, a, b, "0" if feet else TOP[part], *uv))


def edge(view, side, *pixels):
    a, b = {"s": ("?", -1), "w": (-1, "?"), "e": (1, "?"), "n": ("?", 1)}[side]
    for u, v in pixels:
        READINGS.append((view, "floor", a, b, "0", u, v))


# The inner edge of the sloped apron where the flat floor ends.
corners("A", "floor", sw=(145, 476))
edge("A", "s", (212, 740), (269, 951))
edge("A", "e", (1483, 963), (1860, 686))
edge("A", "w", (640, 402), (878, 368))
edge("B", "e", (275, 889), (420, 1064))
edge("B", "n", (1460, 1050), (1900, 734))
edge("B", "s", (687, 285), (840, 267))
edge("B", "w", (1159, 305), (1860, 512))
corners("C", "floor", nw=(643, 1044))
edge("C", "n", (344, 891), (485, 966))
edge("C", "w", (1070, 876), (1640, 653))
edge("C", "s", (1370, 380), (1840, 495))
edge("C", "e", (433, 405), (710, 334))
edge("D", "s", (1080, 1058), (1820, 561))
edge("D", "w", (220, 681), (422, 1020))
edge("D", "e", (1660, 401), (1910, 451))

corners("A", "blue", (815, 634), (980, 727), (1091, 689), (923, 606))
corners("A", "blue", (826, 771), (980, 892), (1083, 840), feet=True)
corners("B", "blue", se=(178, 297), ne=(219, 323), nw=(389, 312))
corners("B", "blue", ne=(218, 438), nw=(378, 423), feet=True)
corners("C", "blue", sw=(925, 298), nw=(865, 311))
corners("C", "blue", sw=(921, 383), nw=(866, 398), feet=True)
corners("D", "blue", sw=(1503, 348), nw=(1431, 346))
corners("D", "blue", sw=(1497, 443), se=(1553, 430), nw=(1427, 422), feet=True)

corners("A", "red", (383, 428), (411, 449), (535, 431))
corners("A", "red", (388, 472), (424, 511), (533, 486), feet=True)
corners("B", "red", ne=(1000, 282), nw=(1100, 272))
corners("B", "red", se=(922, 315), ne=(1005, 338), feet=True)
corners("C", "red", (1629, 466), (1495, 442), (1391, 474), (1521, 505))
corners("C", "red", (1629, 531), None, (1393, 543), (1527, 577), feet=True)
corners("D", "red", (766, 609), (987, 555), None, (615, 530))
corners("D", "red", (763, 739), (988, 651), None, (613, 637), feet=True)

corners("C", "west", (998, 687), (856, 638), (617, 715), (750, 772))
corners("C", "west", sw=(997, 780), ne=(624, 807), nw=(752, 873), feet=True)
corners("B", "east", None, (561, 590), (821, 761), (1067, 686))
corners("B", "east", se=(569, 722), ne=(819, 904), nw=(1046, 811), feet=True)
corners("A", "east", sw=(1442, 494), se=(1600, 535))
corners("C", "east", sw=(408, 439), nw=(205, 475))

corners("A", "left", (911, 392), (991, 412), (1058, 398), None)
corners("B", "left", (1220, 365), (1140, 382), (1235, 420), (1321, 399))
corners("C", "right", (694, 445), (625, 420), (509, 445), (582, 471))
corners("A", "right", se=(1221, 487), ne=(1306, 459))
corners("B", "right", (923, 409), (798, 448), (904, 485), (1039, 461))
corners("C", "left", (951, 524), (839, 495), (736, 526), (834, 556))
corners("A", "tray", (675, 388), (739, 420), (803, 411), (732, 383))
corners("A", "tray", se=(748, 509), ne=(806, 506), feet=True)
corners("B", "tray", se=(945, 292), ne=(1010, 303), nw=(1122, 291))
corners("C", "tray", (1228, 451), (1122, 417), (1046, 437), (1169, 471))
corners("C", "tray", sw=(1225, 557), ne=(1052, 542), feet=True)
corners("A", "sled", (1010, 584), (1160, 651), (1249, 621), (1096, 558))
corners("B", "sled", (558, 380), (366, 402), (423, 433), (607, 405))
corners("C", "sled", se=(732, 364), ne=(679, 378), nw=(760, 403))

# Frontline. The two dark outer boards meet a lower green span.
board("front_w", -1.9, -3.7, 2.3, 0.34, 1.12)
board("front_e", 1.9, -3.7, "front_w.width", "front_w.depth", "front_w.top")
board("front_c", 0, -3.7, 1.55, "front_w.depth", 0.95)
corners("A", "front_w", (420, 382), (496, 444), (532, 437), (457, 379))
corners("B", "front_w", (928, 206), (741, 214), (761, 221), (958, 212))
corners("C", "front_w", (1484, 372), None, (1237, 336), (1454, 382))
corners("D", "front_w", (979, 428), (1288, 376), (1258, 365), (946, 413))
corners("A", "front_e", (571, 492), (744, 617), (797, 601), (618, 488))
corners("B", "front_e", sw=(576, 228), nw=(601, 232))
corners("C", "front_e", sw=(1126, 296), se=(950, 257), ne=(922, 264), nw=(1096, 305))
corners("D", "front_e", sw=(1435, 349), se=(1580, 324))
corners("A", "front_c", (499, 463), (571, 517), (609, 505), (539, 458))
corners("B", "front_c", sw=(747, 231), ne=(605, 248), nw=(759, 239))
corners("C", "front_c", sw=(1264, 345), ne=(1107, 322), nw=(1232, 351))
corners("D", "front_c", sw=(1288, 395), se=(1420, 372))

# High ridge and the transverse bench to the east.
board("ridge", 4.1, -1.4, 0.33, 2.15, 1.62)
board("bench", 5.05, -0.85, 1.8, 0.34, 1.1)
corners("A", "ridge", (1005, 476), (1054, 490), (1355, 424), (1312, 413))
corners("B", "ridge", ne=(401, 254), nw=(454, 250))
corners("C", "ridge", (809, 212), (780, 206), (584, 245), (616, 251))
corners("D", "ridge", sw=(1469, 230), nw=(1285, 207))
corners("A", "bench", (1280, 507), (1796, 660), (1825, 642), (1325, 499))
corners("C", "bench", (646, 278), None, None, (618, 284))

# The Sisters span the west edge. Measure the tops independently.
board("south", -4.9, -0.75, 2.0, 0.33, 1.1)
board("north", -4.9, 0.85, "south.width", "south.depth", 1.1)
corners("C", "south", (1564, 560), (1275, 487), (1248, 495), (1525, 572))
corners("C", "north", (1394, 622), (1116, 545), (1077, 551), (1359, 637))
corners("D", "south", (138, 422), (570, 369), (534, 361), (126, 411))
corners("D", "north", (100, 374), (478, 333), (442, 327), (86, 369))
corners("A", "south", sw=(611, 326), se=(695, 354), ne=(720, 351), nw=(637, 324))
corners("A", "north", sw=(733, 312), se=(827, 336), ne=(846, 334), nw=(757, 308))
corners("B", "north", se=(1359, 318), ne=(1400, 324), nw=(1520, 307))

# Bench legs are inset from its east end. At the line the two feet lie at
# opposite edges of the same narrow board. The board overhangs the posts.
START["bench.legs"] = 5.92
READINGS.extend([
    ("A", "bench.legs", "bench.y-0.14", "0", 1620, 871),
    ("A", "bench.legs", "bench.y+0.14", "0", 1650, 843),
    ("A", "bench.legs", "bench.y-0.14", "bench.top", 1678, 618),
    ("C", "bench.legs", "bench.y+0.14", "0", 491, 380),
    ("C", "bench.legs", "bench.y-0.14", "0", 518, 373),
    ("C", "bench.legs", "bench.y+0.14", "bench.top", 489, 252),
])

# Two low cameras see the undersides of the south-west and north-west structures.
camera("E", -6.5, -6, 1.65, 0.85, 0.20, 1120)
corners("E", "red", (750, 651), (1035, 602), (810, 542), (530, 579))
corners("E", "red", (749, 843), (1038, 754), None, (530, 740), feet=True)
corners("E", "front_w", sw=(1030, 438), se=(1389, 408), ne=(1339, 400))
corners("E", "front_c", sw=(1392, 437), se=(1541, 417))
corners("E", "south", se=(465, 405), ne=(435, 398))
corners("E", "south", se=(469, 621), ne=(437, 610), feet=True)
camera("F", -6.8, 5.8, 1.4, 2.2, 0.15, 950)
corners("F", "west", (948, 697), None, (334, 755), (521, 827))
corners("F", "west", sw=(949, 841), ne=(349, 919), nw=(524, 1044), feet=True)
corners("F", "north", nw=(1424, 597))

# Horizontal edges, obscured ends. The ladder beside the Sisters in E
# and the inset outer leg in F do not give the corners of a board.
READINGS.extend([
    ("B", "bench", "?", 1, "bench.top", 19, 354),
    ("B", "bench", "?", 1, "bench.top", 107, 343),
    ("E", "south", "?", -1, "south.top", 56, 427),
    ("E", "north", "?", -1, "north.top", 125, 385),
    ("F", "north", "?", 1, "north.top", 1116, 570),
])

# Mountain: two high narrow decks, joined to the two rear platforms.
board("tower_w", -1.15, 4.75, 0.32, 2.12, 1.64)
board("tower_e", 0.9, 4.75, "tower_w.width", "tower_w.depth", "tower_w.top")
corners("A", "tower_w", (1179, 278), (1204, 281), (1338, 267), (1316, 264))
corners("B", "tower_w", se=(1500, 333))
corners("C", "tower_w", (514, 453), None)
corners("D", "tower_w", sw=(643, 193), nw=(530, 187))
corners("A", "tower_e", (1355, 302), (1384, 306), (1510, 283), (1482, 280))
corners("B", "tower_e", (1353, 377), (1321, 390), (1802, 525), (1826, 511))
corners("B", "tower_e", sw=(1308, 686), se=(1277, 704), nw=None, feet=True)
corners("C", "tower_e", sw=(334, 391), se=(318, 386))
corners("D", "tower_e", sw=(808, 186), nw=(697, 174))
READINGS.extend([
    ("B", "tower_w", 1, "?", "tower_w.top", 1793, 416),
    ("C", "tower_w", 1, "?", "tower_w.top", 295, 495),
])

board("bay", 2.1, 3.75, 1.85, 0.33, 1.27)
corners("A", "bay", (1382, 343), (1540, 371), (1575, 364), (1404, 338))
corners("B", "bay", (1279, 443), (1053, 491), (1110, 511), (1325, 461))
corners("C", "bay", sw=(323, 420), se=None, nw=(279, 429))
board("bridge", 0, 1.0, 2.0, 0.36, "west.top")
corners("A", "bridge", (987, 411), (1124, 454))
corners("B", "bridge", sw=(1124, 382), se=(908, 414), ne=(961, 434), nw=(1167, 399))
corners("C", "bridge", sw=(837, 494), se=(695, 448), ne=(650, 457), nw=(799, 508))

# Sloping spans have a separate top elevation for the opposite end.
def slope(name, x, y, span, depth, low, high, axis, views):
    board(name, x, y, span, depth, low)
    START[name + ".other"] = high
    for view, pixels in views.items():
        for (a, b), uv in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), pixels):
            if uv is not None:
                z = name + (".top" if (a, b)[axis] < 0 else ".other")
                READINGS.append((view, name, a, b, z, *uv))


slope("step", 0, 3.1, 1.65, 0.5, 1.06, 1.24, 1, {
    "A": [(1134, 347), (1285, 378), (1316, 345), (1163, 320)],
    "D": [(694, 262), (871, 251), (849, 226), (676, 237)],
})
slope("catwalk", -2.26, 3.65, 1.9, 0.34, 1.17, 1.62, 0, {
    "A": [None, (1180, 278), (1204, 278), None],
    "F": [(416, 540), (251, 464), (193, 462), (341, 544)],
    "C": [(661, 569), (484, 459), (436, 472), (608, 590)],
})
slope("ramp", 2.3, 5.52, 2.4, 0.48, 1.6, 0.37, 0, {
    "A": [(1476, 289), (1705, 452), None, (1509, 282)],
    "B": [(1654, 486), (1284, 919), (1420, 990), (1761, 516)],
})
slope("link", -2, -2.45, 0.35, 1.67, 1.07, 0.82, 1, {
    "A": [(456, 405), (485, 414), (706, 409), (675, 399)],
    "B": [(851, 216), (813, 220), (988, 281), (1037, 278)],
    "C": [(1361, 363), (1323, 355), (1146, 429), (1199, 441)],
})

# Tube joints. The painted boards give cleaner corners than the scaffold.
# Locate the latter with the cameras fixed, taking the centre of each bend.
LOOSE = []


def joint(name, xyz, **pixels):
    names = tuple(f"{name}.{axis}" for axis in "xyz")
    START.update(zip(names, xyz))
    for view, uv in pixels.items():
        LOOSE.append((view, *names, *uv))


joint("east_se", (4.5, 2, 1.9), A=(1649, 338), B=(535, 293))
joint("east_ne", (4.5, 3.9, 1.9), A=(1768, 317), B=(809, 407))
joint("east_mid", (4.5, 3.9, 1.4), A=(1759, 385), B=(801, 545))
joint("west_sw", (-4.8, 2.4, 1.9), C=(1011, 470), F=(978, 366))
joint("red_sw", (-4.4, -4, 1.9), D=(764, 230), E=(764, 135))
joint("front_se", (3.1, -3.8, 1.8), A=(738, 461), C=(946, 185))
joint("front_ne", (3.1, -3.5, 1.8), A=(793, 454), C=(922, 187))

# The two short green boards beside the sled overlap in A. Their separate
# levels are visible in B and C. Place them without changing the main fit.
board("upper", 2.25, -1.2, .26, .7, 1.1)
board("lower", 2.1, -.1, .26, 1.1, .95)
corners("B", "upper", (585, 281), (553, 284), (610, 306), (645, 303), loose=True)
corners("C", "upper", (827, 315), (808, 309), (742, 325), (762, 329), loose=True)
corners("B", "lower", (674, 330), None, (745, 378), (780, 373), loose=True)
corners("C", "lower", (760, 354), None, (635, 377), (649, 380), loose=True)

# Day 1. No point in these frames enters READINGS or LOOSE. views.py fits
# only the camera and leaves out the point it is about to predict.
camera("G", 8, -6, 3.3, -0.94, 0.34, 1200)
camera("H", -16, 13, 6.6, 2.25, 0.31, 2600)
corners("G", "blue", (865, 625), (1026, 721), (1138, 683), (962, 601))
corners("G", "blue", (873, 769), (1024, 891), (1133, 850), feet=True)
corners("G", "red", (440, 421), (469, 441))
corners("G", "red", (444, 469), (476, 500), feet=True)
corners("G", "front_w", (474, 379), (549, 433), (594, 427), (505, 375))
corners("G", "front_e", (622, 487), (793, 603), (849, 590), (670, 478))
corners("G", "ridge", (1065, 470), (1110, 487), (1412, 424), (1368, 411))
corners("G", "bench", (1333, 504), (1862, 669), (1892, 652), (1376, 499))
corners("G", "east", (1495, 493), (1660, 536), (1785, 491))
corners("G", "tray", (730, 388), (791, 412), (854, 403), (787, 378))
corners("G", "sled", (1068, 575), (1212, 645), (1300, 618), (1145, 562))
corners("G", "floor", sw=(205, 459))

corners("H", "blue", (818, 380), None, None, (779, 395))
corners("H", "red", (1431, 491), (1319, 475), (1262, 507), (1374, 528))
corners("H", "front_c", sw=(1106, 408), nw=(1101, 415))
corners("H", "front_w", sw=(1311, 429), se=(1107, 397), nw=(1298, 440))
corners("H", "ridge", (734, 309), (708, 303), (567, 355), (590, 359))
corners("H", "bench", (593, 377), (479, 350), (438, 359), (592, 388))
corners("H", "tray", (1151, 500), (1039, 477), (996, 496), (1112, 519))
corners("H", "left", (951, 575), (860, 554), (778, 590), (871, 614))
corners("H", "right", (709, 514), (629, 499), (551, 527), (624, 549))
corners("H", "west", (1078, 722), (937, 683), (769, 776), (915, 822))
corners("H", "north", (1388, 644), (1119, 586), (1099, 597), (1368, 659))
corners("H", "south", (1473, 578), (1219, 528), (1200, 539), (1457, 589))
