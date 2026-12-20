"""Window return from the page in S45."""

from common import *


def light(s, n, setting):
    import cine, geo

    if not setting or setting == "base":
        return
    if n == 45:
        # A low, soft return in the direction of the open page on the table.
        desk = next(o for o in s.objects if o.name.startswith("阅览灯 / 纸上的暖光"))
        glow, level = {"low": (0.175, 0.77), "medium": (0.338, 0.688), "full": (0.52, 0.686)}[setting]
        desk.data.energy *= level
        bounce = cine.light(
            "桌面 / 纸页回光",
            "AREA",
            (0.267, -0.773, 0.797),
            "ffe7cd",
            glow,
            (0.162, 0.114),
            (0.064, -0.534, 0.871),
        )
        bounce.visible_glossy = False
        bounce.data.spread = math.radians(91.0)
        log("BOUNCE", bounce.data.energy, desk.data.energy)
    else:
        raise ValueError(n)
