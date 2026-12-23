"""Dometic LS 230 winter cover (289055900). All sizes in mm.

Origin: bottom left corner seen from the inner face, outer face on the print bed (z = 0).
All values are measured from product photos and scaled to WIDTH: verify on the grille.
"""
from pathlib import Path

from build123d import (
    Align, Box, Polygon, Pos, Rectangle, RectangleRounded,
    export_step, export_stl, extrude, offset,
)

OUT = Path(__file__).parent

WIDTH = 353.6
HEIGHT = 276
THICKNESS = 2
RIM = dict(thickness=2, height=6)       # height above the plate
RIB = dict(thickness=1.5, height=3, x=180, y=131)

# Left edge, bottom to top: lock notch between y = 205 and y = 257
OUTLINE = [
    (2, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT),
    (0, 257), (22, 257), (22, 205), (0, 205),
    (0, 60), (7, 60), (7, 20), (2, 20),
]

# x, y of the lower left corner, then width, height
SLOTS = [
    (41, 229, 121, 21),
    (198, 228, 132, 22),
    (45, 14.5, 96, 23),
    (224, 19, 106, 22),
]
SLOT_RADIUS = 2

# Pocket in the outer face, open at the bottom edge
POCKET = dict(x=160.5, width=41.5, height=65, wall=2)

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
