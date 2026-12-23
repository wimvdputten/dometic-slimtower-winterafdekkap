"""Dometic LS 230 winter cover (289055900). All sizes in mm.

Origin: bottom left corner seen from the inner face, outer face on the print bed (z = 0).
WIDTH and HEIGHT are catalogue values. All other values are measured from product
photos: verify on the grille.
"""
from pathlib import Path

from build123d import (
    Align, Box, Polygon, Pos, Rectangle, RectangleRounded,
    export_step, export_stl, extrude, offset,
)

OUT = Path(__file__).parent

WIDTH = 360
HEIGHT = 290
THICKNESS = 2
RIM = dict(thickness=2, height=6)       # height above the plate
RIB = dict(thickness=1.5, height=3, x=183, y=137.5)

# Left edge, bottom to top: lock notch between y = 215 and y = 270
OUTLINE = [
    (2, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT),
    (0, 270), (22, 270), (22, 215), (0, 215),
    (0, 63), (7, 63), (7, 21), (2, 21),
]

# x, y of the lower left corner, then width, height
SLOTS = [
    (42, 240.5, 123, 22),
    (201.5, 239.5, 134.5, 23),
    (46, 15, 97.5, 24),
    (228, 20, 108, 23),
]
SLOT_RADIUS = 2

# Pocket in the outer face, open at the bottom edge
POCKET = dict(x=163.5, width=42, height=68, wall=2)

MIN = (Align.MIN, Align.MIN)
TOTAL = THICKNESS + RIM["height"]


def cover():
    face = Polygon(*OUTLINE, align=None)
    inner = offset(face, -RIM["thickness"])
    part = extrude(face, TOTAL) - Pos(0, 0, THICKNESS) * extrude(inner, RIM["height"])

    ribs = (
        Pos(RIB["x"], HEIGHT / 2, THICKNESS)
        * Box(RIB["thickness"], HEIGHT, RIB["height"], align=(Align.CENTER, Align.CENTER, Align.MIN))
        + Pos(WIDTH / 2, RIB["y"], THICKNESS)
        * Box(WIDTH, RIB["thickness"], RIB["height"], align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    part += ribs & extrude(inner, TOTAL)

    wall = POCKET["wall"]
    part += extrude(Pos(POCKET["x"], 0) * Rectangle(POCKET["width"], POCKET["height"], align=MIN), TOTAL)
    part -= extrude(
        Pos(POCKET["x"] + wall, 0)
        * Rectangle(POCKET["width"] - 2 * wall, POCKET["height"] - wall, align=MIN),
        TOTAL - THICKNESS,
    )

    for x, y, w, h in SLOTS:
        part -= extrude(Pos(x, y) * RectangleRounded(w, h, SLOT_RADIUS, align=MIN), TOTAL)
    return part


if __name__ == "__main__":
    part = cover()
    export_stl(part, str(OUT / "cover.stl"), tolerance=0.01, angular_tolerance=0.1)
    export_step(part, str(OUT / "cover.step"))
    box = part.bounding_box()
    print("valid:", part.is_valid, "solids:", len(part.solids()))
    print("size:", round(box.size.X, 2), round(box.size.Y, 2), round(box.size.Z, 2))
    print("volume cm3:", round(part.volume / 1000, 1))
