"""Dometic SlimTower upper winter cover (A0030475L). All sizes in mm.

Origin: bottom edge centre, outer face on the print bed (z = 0).
"""
from pathlib import Path

from build123d import (
    Align, Axis, Box, Circle, Keep, Plane, Pos, Rectangle, SlotOverall,
    export_step, export_stl, extrude, fillet, split,
)

OUT = Path(__file__).parent

# Catalogue values
WIDTH = 400
HEIGHT = 220
THICKNESS = 2          # plate; total depth with channels is 2 * THICKNESS

# Values measured from the product photo: verify on the grille
RADIUS_TOP = 3
RADIUS_BOTTOM = 10
TOP_CHANNEL = dict(y=196, length=365, width=14)
BOTTOM_CHANNEL = dict(y=33, length=362, width=16)
CHANNEL_OVERLAP = 2
KEYHOLE_SPACING = 308  # centre to centre
KEYHOLE_Y = 195
KEYHOLE_LARGE_D = 6
KEYHOLE_SMALL_D = 3.5
KEYHOLE_TRAVEL = 4     # large hole centre to small hole centre
SLOT_SPACING = 248     # centre to centre
SLOT_Y = 8
SLOT_LENGTH = 35
SLOT_HEIGHT = 4.5

STRAP = dict(width=40, height=130, y=105)


def channel(y: float, length: float, width: float):
    """Recess in the outer face with a floor of plate thickness behind it."""
    recess = extrude(Pos(0, y) * SlotOverall(length, width), THICKNESS)
    floor = Pos(0, 0, THICKNESS) * extrude(
        Pos(0, y) * SlotOverall(length + 2 * CHANNEL_OVERLAP, width + 2 * CHANNEL_OVERLAP),
        THICKNESS,
    )
    return recess, floor


def keyhole(x: float):
    large_y = KEYHOLE_Y - KEYHOLE_TRAVEL / 2
    small_y = KEYHOLE_Y + KEYHOLE_TRAVEL / 2
    profile = (
        Pos(x, large_y) * Circle(KEYHOLE_LARGE_D / 2)
        + Pos(x, small_y) * Circle(KEYHOLE_SMALL_D / 2)
        + Pos(x, KEYHOLE_Y) * Rectangle(KEYHOLE_SMALL_D, KEYHOLE_TRAVEL)
    )
    return extrude(profile, 2 * THICKNESS)


def cover():
    outline = Rectangle(WIDTH, HEIGHT, align=(Align.CENTER, Align.MIN))
    outline = fillet(outline.vertices().group_by(Axis.Y)[-1], RADIUS_TOP)
    outline = fillet(outline.vertices().group_by(Axis.Y)[0], RADIUS_BOTTOM)
    part = extrude(outline, THICKNESS)

    for spec in (TOP_CHANNEL, BOTTOM_CHANNEL):
        recess, floor = channel(**spec)
        part = part - recess + floor

    for side in (-1, 1):
        part -= keyhole(side * KEYHOLE_SPACING / 2)
        part -= extrude(
            Pos(side * SLOT_SPACING / 2, SLOT_Y) * SlotOverall(SLOT_LENGTH, SLOT_HEIGHT),
            THICKNESS,
        )
    return part


def export(part, name: str) -> None:
    export_stl(part, str(OUT / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
    export_step(part, str(OUT / f"{name}.step"))


if __name__ == "__main__":
    full = cover()
    export(full, "cover-full")
    export(split(full, bisect_by=Plane.YZ, keep=Keep.BOTTOM), "cover-half-left")
    export(split(full, bisect_by=Plane.YZ, keep=Keep.TOP), "cover-half-right")
    # Glue the strap over the seam on the inner face, between the channels
    export(
        Pos(0, STRAP["y"], THICKNESS / 2) * Box(STRAP["width"], STRAP["height"], THICKNESS),
        "cover-seam-strap",
    )

    box = full.bounding_box()
    print("valid:", full.is_valid, "solids:", len(full.solids()))
    print("size:", round(box.size.X, 2), round(box.size.Y, 2), round(box.size.Z, 2))
    print("volume cm3:", round(full.volume / 1000, 1))
