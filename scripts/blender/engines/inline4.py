"""What two inline-four diesels have in common (D122): everything inside, from the sizes in a Spec."""
from __future__ import annotations

import math
from dataclasses import dataclass

from mathutils import Vector

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


@dataclass
class Spec:
    bore: float
    stroke: float
    rod: float
    cyl: dict                       # cylinder number -> X
    deck: float                     # height of the block above the crankshaft
    head_top: float
    chain_x: float                  # where the camshaft drive runs
    pump_x: float
    pump_z: float                   # oil pump below the crankshaft
    pickup_z: float
    pump_drive: tuple = ()          # (y, z) of a high-pressure pump turned by the timing chain


def inside(k, s):
    """Crankshaft with five main bearings, rods, pistons with rings, liners, camshafts, valves, oil pump and timing chain."""
    c = "crankshaft"
    r = s.stroke / 2
    pitch = abs(s.cyl[1] - s.cyl[2])
    for x in (n * pitch for n in (2, 1, 0, -1, -2)):
        k.cyl(c, "machined", 30, 24, (x - 12, 0, 0), X, n=40)
        k.ring("main_bearings", "brass", 33, 30.2, 20, (x - 10, 0, 0), X, 40, .4)
    for i, x in s.cyl.items():
        up = 1 if i in (1, 4) else -1
        k.cyl(c, "machined", 24, 30, (x - 15, 0, r * up), X, n=36)
        for e in (-1, 1):
            k.plate(c, "steel", [(34, 74 * up), (-34, 74 * up), (-44, 20 * up), (-66, -40 * up), (-52, -74 * up), (0, -84 * up), (52, -74 * up), (66, -40 * up), (44, 20 * up)],
                    17, (x + e * 24.5 - 8.5, 0, 0), X, Y, 3)
        z = r * up + s.rod                                        # gudgeon pin above the crank pin
        rod = f"connecting_rod_{i}"
        k.ring(rod, "steel", 35, 24.5, 27, (x - 13.5, 0, r * up), X, 40, 1.5)
        k.ring(rod, "steel", 20, 14, 27, (x - 13.5, 0, z), X, 32, 1.5)
        k.plate(rod, "steel", [(-17, r * up + 30), (17, r * up + 30), (12, z - 16), (-12, z - 16)], 9, (x - 4.5, 0, 0), X, Y, 1)
        for e in (-1, 1):
            k.plate(rod, "steel", [(e * 11, r * up + 30), (e * 17, r * up + 30), (e * 12, z - 16), (e * 7, z - 16)], 21, (x - 10.5, 0, 0), X, Y, 1)
            k.bolt(rod, (x, e * 28, r * up - 22), -Z, 7, "steel_dark", washer=False)
        b = s.bore / 2 - .5
        p = f"piston_{i}"
        k.cyl(p, "steel", 14, 66, (x - 33, 0, z), X, n=28)
        k.lathe(p, "machined", [(b - 3, -30), (b, -28), (b, 10), (b - 1.8, 10.5), (b - 1.8, 13), (b, 13.5), (b, 19), (b - 1.8, 19.5), (b - 1.8, 22), (b, 22.5), (b, 28),
                                (b - 1.8, 28.5), (b - 1.8, 31), (b, 31.5), (b, 40), (30, 40), (27, 33), (14, 30), (0, 34)], (x, 0, z), Z, 56, 0)
        for h in (10.5, 19.5, 28.5):
            k.ring(p, "steel_dark", b + .4, b - 1.7, 2.4, (x, 0, z + h), Z, 56, 0)
        k.ring(f"cylinder_liner_{i}", "steel", b + 4, b + .6, s.stroke + 50, (x, 0, s.deck - s.stroke - 50), Z, 56, 1)
        k.slide(p, "piston", X, Z, r, s.rod, up)
        k.slide(rod, "rod", X, Z, r, s.rod, up)
    k.spin("crankshaft", (0, 0, 0), X)
    for y in (-36, 36):
        k.spin(f"camshafts#{1 if y < 0 else 2}", (0, y, s.head_top - 30), X, .5)
    for y in (-36, 36):
        c = f"camshafts#{1 if y < 0 else 2}"
        k.cyl(c, "machined", 13, 440, (s.chain_x - 428, y, s.head_top - 30), X, n=28)
        k.gear(c, "steel", 48, 14, (s.chain_x, y, s.head_top - 30), X, 40, 13)
        for i, x in s.cyl.items():
            t0 = {1: 0, 3: 1, 4: 2, 2: 3}[i] * math.pi / 2 + (0 if y < 0 else .9)
            for dx in (-20, 20):
                k.plate(c, "steel", [((17 + 9 * max(0, math.cos(t - t0)) ** 3) * math.cos(t), (17 + 9 * max(0, math.cos(t - t0)) ** 3) * math.sin(t))
                                     for t in (2 * math.pi * n / 36 for n in range(36))], 13, (x + dx - 6.5, y, s.head_top - 30), X, Y, .4)
    for i, x in s.cyl.items():
        v = f"valves_{i}"
        for dx in (-17, 17):
            for y in (-17, 17):
                k.lathe(v, "steel", [(0, 0), (14, 0), (14, 2), (5, 9), (3, 16), (3, 78), (0, 78)], (x + dx, y, s.deck + 3), (0, y * .004, 1), 28)
                k.pipe(v, "steel_dark", [(x + dx + 9 * math.cos(n * .9), y + 9 * math.sin(n * .9), s.deck + 36 + n * .75) for n in range(48)], 1.6, 0, 6, step=1)
    k.gear("timing_chain", "steel_dark", 26, 14, (s.chain_x, 0, 0), X, 22, 14)
    extra = [(*s.pump_drive, 27, 1)] if s.pump_drive else []
    if extra:
        k.gear("timing_chain", "steel_dark", 26, 14, (s.chain_x, *s.pump_drive), X, 22, 9)
        k.cyl("timing_chain", "steel", 9, 30, (s.chain_x - 14, *s.pump_drive), X, n=20)
    k.belt("timing_chain", [(0, 0, 27, 1), *extra, (36, s.head_top - 30, 49, 1), (-36, s.head_top - 30, 49, 1)], s.chain_x + 2, 10, thick=5, mat="steel_dark")
    c, x = "oil_pump", s.chain_x - 12                          # driven by its own short chain from the crankshaft
    k.cyl(c, "cast", 28, 34, (s.pump_x, 0, s.pump_z), X, n=36, bevel=2)
    k.cyl(c, "steel", 7, x + 10 - s.pump_x, (s.pump_x, 0, s.pump_z), X, n=20)
    k.gear(c, "steel", 20, 8, (x, 0, s.pump_z), X, 20, 8)
    k.gear("timing_chain", "steel_dark", 20, 8, (x, 0, 0), X, 20, 14)
    k.belt("timing_chain", [(0, 0, 20.5, 1), (0, s.pump_z, 20.5, 1)], x + 1, 6, thick=4, mat="steel_dark")
    foot = min(60, s.pump_x - 40)
    k.pipe(c, "steel", [(s.pump_x + 10, 0, s.pump_z - 20), (s.pump_x + 10, 0, s.pump_z - 34), (foot + 30, 0, s.pickup_z + 22), (foot, 0, s.pickup_z + 14)], 9, 20)
    k.cyl(c, "steel_dark", 32, 12, (foot, 0, s.pickup_z), Z, n=36, bevel=2)
