"""Additional cloth silhouette and surface details. Dimensions are in metres."""

from shading import *


def jogger(o, p, side):
    a = o.parent
    b = a.data.bones["fore" + side]
    e = (b.tail_local - b.head_local).normalized()
    q = p - np.array(b.tail_local)
    t = q @ np.asarray(e)
    offset = q - t[:, None] * e[:]
    r0 = np.linalg.norm(offset, axis=1)
    arm = smooth((0.101 - r0) / 0.021) * smooth((0.206 + t) / 0.123)
    # Place each ring on the forearm axis before tightening the elastic.
    shift = np.array([0.015 * (1 if side == ".L" else -1), 0.004, 0.01])
    shift -= np.asarray(e) * shift.dot(e)
    diff = offset - shift
    radius = np.linalg.norm(diff, axis=1)
    direction = diff / np.maximum(radius[:, None], 0.0004)
    dest = 0.0113 + 0.53 * (t - 0.04) - 0.176 * np.minimum(t - 0.017, 0.0)
    dest -= 0.0031
    target = 0.0337 + np.clip(-dest, 0, 0.156) * 0.163 + 0.0018 * np.sin(dest * 212.0)
    p = p + arm[:, None] * (direction * target[:, None] - offset + (dest - t)[:, None] * np.asarray(e))
    idx = np.where((arm > 0.44) & (r0 < 0.092))[0].tolist()
    for g in o.vertex_groups:
        g.remove(idx)
    o.vertex_groups[b.name].add(idx, 1.0, "REPLACE")
    return p


def bottoms(p, a, role, spec, top):
    # Per-role hem and volume through the knee and ankle. The shoe and its contact rig are unchanged.
    key = role.code
    line = {
        "F02": (0.012, 0.007, 0.004),
        "F03": (0.024, 0.016, 0.019),
        "F05": (0.005, 0.005, 0.002),
        "F07": (0.018, 0.013, 0.013),
        "M04": (0.01, 0.006, 0.004),
        "M05": (-0.006, 0.0, 0.016),
    }
    if key not in line:
        return p
    hem, knee, drop = line[key]
    z = p[:, 2].copy()
    for side in (".L", ".R"):
        b = a.data.bones["shin" + side]
        lower = np.array(b.tail_local)
        upper = np.array(b.head_local)
        mid = (
            (np.clip((z - lower[2]) / (upper[2] - lower[2]), 0, 1)[:, None]) * (upper - lower) + lower
        )
        q = p - mid
        q[:, 2] = 0
        r0 = np.linalg.norm(q, axis=1)
        influence = smooth((0.141 - r0) / 0.067) * smooth((upper[2] + 0.186 - z) / 0.229) * (1 - top)
        line = smooth((z - lower[2]) / 0.302)
        polar = np.arctan2(q[:, 1], q[:, 0])
        fold = (
            0.00258
            * np.sin(4.0 * polar + 0.715 * np.sin(29 * z) + role.seed)
            * bell((z - lower[2] - 0.08) / 0.17)
        )
        fold += (
            0.00246
            * np.sin(z * 114.56 + 1.51 * np.cos(polar * 2.1))
            * bell((z - upper[2] + 0.024) / 0.091)
        )
        extend = (knee * line + hem * (1.0 - line) + fold) * influence
        p[:, :2] += q[:, :2] * extend[:, None] / np.maximum(r0[:, None], 0.016)
        p[:, 2] -= drop * influence * (1.0 - line)
    return p


def recolour(g, c, top, role, t, xyz):
    x, y, z = xyz
    xx = g.math("ABSOLUTE", x)
    base = {
        "F01": ("354858", 0.37),
        "F02": ("464b55", 0.717),
        "F03": ("39403c", 0.814),
        "F04": ("c3b298", 0.88),
        "F05": ("525442", 0.78),
        "F06": ("24324d", 0.67),
        "F07": ("517a92", 0.68),
        "M01": ("435266", 0.46),
        "M02": ("272c31", 0.87),
        "M03": ("494740", 0.666),
        "M04": ("9a8368", 0.897),
        "M05": ("222d40", 0.691),
    }
    hue, level = base[role.code]
    l = g.inputs(g.n("RGBToBW"), c)
    # Retain the weave and wear in the original UV map.
    tone = g.range(l, 0.008, 0.19, 0.49, 1.71)
    pigment = g.dye(srgb(hue), tone)
    n = g.noise(t, 244, 4, 0.713)
    pigment = g.dye(pigment, g.range(n, 0.15, 0.82, 0.862, 1.11))
    factor = g.mul(g.range(top, 0.74, 0.23), g.range(z, 0.609, 0.522))
    c = g.mix(g.mul(factor, level), c, pigment)
    return c


def shoes(a, spec, role):
    from seam import getof, unique

    o = getof(a, [spec.shoe])
    unique(o)
    m = o.active_material.copy()
    o.data.materials[0] = m
    g = Graph(m)
    p = coords(o)
    att(o, "鞋履", p)
    t = g.attr("鞋履")
    x, y, z = g.xyz(t)
    c = g.inp()
    q = role.code
    tone = {
        "F01": "f5ece1",
        "F02": "4d5757",
        "F03": "f3ecd9",
        "F04": "8e969a",
        "F05": "f5edd8",
        "F06": "d3cccc",
        "F07": "eff3f2",
        "M01": "625745",
        "M02": "383e47",
        "M03": "5f4438",
        "M04": "dadcd3",
        "M05": "dce9e7",
    }[q]
    stripe = {
        "F01": "5d766e",
        "F02": "9eafa4",
        "F03": "96745b",
        "F04": "fdfcf7",
        "F05": "96a290",
        "F06": "a07556",
        "F07": "506880",
        "M01": "756656",
        "M02": "8895a2",
        "M03": "544337",
        "M04": "748586",
        "M05": "0e4953",
    }[q]
    # Foot-local elevation from the heel, rather than a world-space stripe.
    h = g.mul(z, 1.73 / spec.stature)
    lum = g.inputs(g.n("RGBToBW"), c)
    light = spec.shoe == "shoes05"
    val = g.range(lum, 0.019, 0.526 if light else 0.197, 0.25, 1.26)
    dye = g.dye(srgb(tone), val)
    if spec.shoe == "shoes06":
        dye = g.mix(g.range(lum, 0.147, 0.375), dye, c)
    c = g.mix(g.mul(0.872 if q != "F01" else 0.427, g.range(h, 0.022, 0.032)), c, dye)

    def stripe_at(s, a):
        return g.mul(g.range(h, s, s + 0.0008), g.range(h, s + a + 0.0009, s + a))

    c = g.mix(g.mul(stripe_at(0.021, 0.0026), 0.74), c, srgb(stripe))
    if spec.shoe == "shoes06":
        c = g.mix(g.range(h, 0.088, 0.112), c, srgb("ebe7df" if q != "M02" else "393b38"))
        c = g.mix(stripe_at(0.122, 0.0056), c, srgb(stripe))
    if q == "M05":
        # Use a textile running upper, keeping the original lacing, stitching and flexible outsole.
        c = g.mix(g.mul(0.86, g.range(h, 0.016, 0.032)), c, g.dye(c, (0.917, 1.003, 1.039)))
    noise = g.noise(t, 986, 3, 0.71)
    g.set(Base_Color=g.dye(c, g.range(noise, 0.2, 0.8, 0.831, 1.126)), Roughness=0.66)
    g.bump(noise, 0.3, 0.00021)
    g.layout()
