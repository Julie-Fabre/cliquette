"""
Spoke length calculator for cliquette's wheels (Rohloff rear, SON 28 SL disc front).

Standard flange/ERD formula:
    L = sqrt(offset^2 + (ERD/2)^2 + (pcd/2)^2 - ERD*pcd/2*cos(theta)) - hole_diameter/2
    theta = (360 / spokes_per_side) * crosses

Sources:
- Rim ERD: ryde.nl spec sheet for Andra 321, 622 disc: 600 (599 in Ryde's
  catalogue and at bike24). NOT measured. Ryde's figure behaves like the nipple
  seat diameter; builders find Ryde rims ~3 mm larger in a normal calculator
  (Andra 30: Ryde 598, measured 601-603). Working range 600-605, so the
  lengths below are picked to work across that whole range.
- Rohloff: rohloff.de handbook, technical data: spoke hole circle 100 mm, flange
  distance 58 mm symmetrical (29 per side), spoke holes 2.7 mm. 2-cross is
  mandatory ("never 3 cross or more"). Rohloff's own table: 36 hole, 28",
  ERD 599-602 -> 264 mm (ERD 603-607 -> 266 mm).
- SON 28 disc 6-bolt: parts_docs/son28_son28disc_instructions_2013.pdf, table
  bottom right. LEFT (disc side) PCD 59, flange 22.5 from centre; RIGHT PCD 54,
  flange 25 from centre. (PCD 54 / 31 per side is the NON-disc hub.) Spoke hole
  2.8 mm read off the drawing in the same manual.
"""

import math

SPOKE_COUNT = 36
STOCK_STEP_MM = 2  # spokes are stocked in 2 mm steps

RIM_ERD_MM = 600  # Ryde Andra 321, 622 disc

HUBS = {
    "rear (Rohloff OEM, 135 OLD), 2x": dict(
        crosses=2, hole_diameter_mm=2.7,
        sides={"both sides": dict(pcd_mm=100, offset_mm=29)}),
    "front (SON 28 SL disc 6-bolt, 100 OLD), 3x": dict(
        crosses=3, hole_diameter_mm=2.8,
        sides={"left (disc)": dict(pcd_mm=59, offset_mm=22.5),
               "right": dict(pcd_mm=54, offset_mm=25)}),
}


def spoke_length(pcd_mm, offset_mm, crosses, hole_diameter_mm, erd_mm=RIM_ERD_MM,
                 spoke_count=SPOKE_COUNT):
    spokes_per_side = spoke_count / 2
    theta = math.radians((360 / spokes_per_side) * crosses)
    r_erd = erd_mm / 2
    r_pcd = pcd_mm / 2
    raw = math.sqrt(offset_mm**2 + r_erd**2 + r_pcd**2 - 2 * r_erd * r_pcd * math.cos(theta))
    return raw - hole_diameter_mm / 2


def stock_lengths(length_mm, step=STOCK_STEP_MM):
    """Stock sizes just below and just above the calculated length."""
    below = math.floor(length_mm / step) * step
    return below, below + step


if __name__ == "__main__":
    for erd in (RIM_ERD_MM, RIM_ERD_MM + 3, RIM_ERD_MM + 5):
        print(f"ERD {erd}" + ("  <- Ryde spec" if erd == RIM_ERD_MM else ""))
        for label, hub in HUBS.items():
            for side, flange in hub["sides"].items():
                raw = spoke_length(crosses=hub["crosses"],
                                   hole_diameter_mm=hub["hole_diameter_mm"],
                                   erd_mm=erd, **flange)
                below, above = stock_lengths(raw)
                print(f"  {label}, {side}: {raw:.1f} mm  ({raw - below:.1f} over {below}, "
                      f"{above - raw:.1f} under {above})")
    # ORDER (rim not measured, brass nipples):
    #   rear 264 both sides: Rohloff's own table (seat-referenced ERD 599-602),
    #     at worst ~2 mm below the nipple slot; 266 is too long if the rim is 600.
    #   front 286 disc side / 288 right side: across ERD 600-605 never more than
    #     ~1 mm long or ~2.5 mm short.
