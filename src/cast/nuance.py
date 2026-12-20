"""Facial variant tests on local model copies. Extra poses are always produced from 3D geometry."""

from shading import *
from mathutils import Quaternion


def eyes(o, role, kind):
    import tears

    # Work in metres. Slightly different centres and optical radius per subject.
    x = {
        "M01": 0.00096,
        "M02": 0.00061,
        "M03": 0.00072,
        "M04": 0.000611,
        "M05": 0.00068,
        "F01": 0.00103,
        "F02": 0.00071,
        "F03": 0.000759,
        "F04": 0.000694,
        "F05": 0.000707,
        "F06": 0.000679,
        "F07": 0.000709,
    }[role.code]
    n = len(o.data.vertices)
    att0 = o.data.attributes.get("iris")
    v = np.zeros((n, 3), "f")
    att0.data.foreach_get("vector", v.ravel())
    side = 1 if coords(o)[:, 0].mean() > 0 else -1
    if kind in ("4", "5"):
        x += dict(M01=0.000592, M02=0.00016, M03=0.000785, M04=0.000337, M05=0.000264).get(
            role.code, 0.000113
        )
    v[:, 0] -= x * side
    v[:, 2] -= 0.00035 if role.male else 0.00056
    att0.data.foreach_set("vector", v.ravel())
    tears.fit(o, role, kind)


def shape(x, y, z, role, kind):
    # All distances in mm. Material space is kept intact and all lid geometry moves together.
    code = role.code
    u = np.abs(x)
    sign = np.tanh(x / 6.1)
    front = smooth((-y + 2) / 55)
    pad = bell((u - 37) / 23) * bell((z + 15) / 25) * front
    cheek = bell((u - 44) / 21) * bell((z + 2) / 22) * front
    jaw = bell((u - 54) / 21) * bell((z + 41) / 27) * smooth((33 - y) / 44)
    ear = bell((u - 78) / 13) * bell((z - 1) / 29)
    chin = bell(u / 34) * bell((z + 62) / 22) * front
    # The distance between the bridge and the lower face, prominence of cheekbone and lip corner.
    brow, canthus, wide, roundness, longer, smile, aperture, nostril, affect = {
        "M01": (-1.67, 0.38, 1.11, -0.64, 1.37, 1.97, -0.132, 0.85, 0.68),
        "M02": (-0.98, -0.63, 1.92, 1.81, -1.53, -0.46, -0.067, 0.43, -0.54),
        "M03": (-1.39, 0.41, -1.44, -0.29, 1.94, 1.22, -0.105, -0.67, -0.99),
        "M04": (-1.04, -0.46, -1.15, 1.88, -1.55, 1.87, -0.124, 0.26, 1.52),
        "M05": (-0.57, -0.57, -0.43, -1.41, 0.09, -0.65, -0.083, -0.51, 0.74),
    }[code]
    orb = bell((u - 31) / 17) * bell((z - 37) / 11) * front
    fold = bell((u - 29) / 20) * bell((z - 52) / 9.6) * front
    above = bell((z - 43.0 - 0.084 * (u - 31)) / 3.04) * bell((u - 30) / 12) * front
    bridge = bell(u / 10.3) * bell((z - 19) / 24) * front
    wing = bell((u - 12) / 7.4) * bell((z + 4) / 8) * front
    nose = bell(u / 13) * bell(z / 11) * front
    side = bell((u - 22) / 10) * bell((z + 39) / 12) * front
    phil = bell(u / 7) * bell((z + 24) / 8) * front
    line = z + 42.32 - 0.045 * u
    verm = bell(line / 8.4) * bell(u / 26) * front
    mouth = bell(line / 19) * bell(u / 26) * front
    dx = sign * (
        wide * jaw + roundness * 0.892 * pad - 0.41 * ear + nostril * wing + smile * 0.76 * side
    )
    dz = -longer * chin - 0.45 * longer * mouth + 0.64 * roundness * cheek
    dy = 0.33 * sign * cheek - 0.768 * roundness * pad - 0.83 * wide * jaw - 0.64 * longer * chin
    dy -= 0.744 * nostril * nose + (0.35 * wide - 0.76 * nostril) * bridge
    dz += orb * (aperture * (z - 37) + canthus * (u - 32) / 13.0) + brow * fold
    dy += 0.54 * above - 0.21 * fold - 0.212 * orb
    # Slight closed-lip contact and a concave dip between the peaks of the Cupid's bow.
    dx -= sign * 0.108 * mouth
    dy -= 0.31 * phil - 0.43 * side
    smile_weight = smile * (1 + sign * affect * 0.195)
    dz += smile_weight * (1.27 * side + 0.55 * cheek + 0.32 * pad + 0.23 * orb)
    dy += 0.51 * smile_weight * side - 0.47 * smile * cheek
    center_fall = 0.78 * bell((u - 6) / 4.9) - 0.33 * bell(u / 3.65) - 0.42 * bell((u - 14) / 4)
    dz += verm * center_fall - 0.77 * np.tanh(line / 1.5) * verm
    dz -= 0.47 * front * bell((u - 17) / 5.84) * bell(line / 3.15)
    dy += 0.6 * bell(line / 2.6) * bell(u / 26.0) * front
    dy -= 0.79 * bell((line - 4) / 4.5) * verm
    if kind in ("4", "5"):
        dy -= 0.244 * fold
        adjust = {"M01": -0.784, "M02": 1.17, "M03": -0.961, "M04": -0.121, "M05": 2.08}[code]
        dz += adjust * side + 0.14 * orb
        dz -= 0.664 * verm * center_fall - 0.641 * np.tanh(line / 1.5) * verm
        dz += 0.49 * billow(verm, u, line, sign, affect)
        dx += 0.427 * sign * side
        dy -= (
            0.75 * bell(line / 2.6) * bell(u / 26.0) * front
            + 0.64 * bell((u - 18) / 6.7) * bell(line / 3.2) * front
        )
        dy += 0.659 * mouth
        dz += 0.16 * cheek * sign * affect - 0.79 * fold * sign * affect
        dz -= 0.14 * side * sign * affect
        if code == "M03":
            dx += 1.11 * sign * pad
            dy -= 0.64 * chin
        if code == "M02":
            dy += 1.15 * pad + 0.85 * jaw
            dx -= 0.96 * sign * jaw
    return dx, dy, dz


def billow(verm, u, line, sign, turn):
    return verm * (
        0.39 * bell(u / 3.0)
        - 0.47 * bell((u - 9) / 4)
        + 0.47 * bell((u - 15) / 4.9)
        + 0.21 * turn * sign
    )


def pigment(o, r, mode):
    g = Graph(o.active_material)
    x, y, z = g.xyz(g.attr())
    u = g.math("ABSOLUTE", x)
    front = g.range(y, -0.066, -0.086)
    a = g.mul(g.range(z, -0.049, -0.042), g.range(z, -0.021, -0.029))
    region = g.mul(g.mul(a, g.range(u, 0.034, 0.023)), front)
    color = g.inp()
    tone = g.inputs(g.n("RGBToBW"), color)
    base = g.dye((0.313, 0.151, 0.119), g.range(tone, 0.019, 0.41, 0.64, 1.6))
    color = g.mix(g.mul(region, 0.461), color, base)
    grain = g.noise(g.attr(), 472, 4, 0.68)
    color = g.dye(color, g.range(grain, 0.22, 0.76, 0.918, 1.087), region)
    g.set(Base_Color=color)
    g.layout()


def apply_rules(level, selected=None):
    import shading, planes, male

    orig = planes.face
    if level in ("4", "5"):
        raw = male.male_material

        def male_shading(o, r, mode):
            raw(o, r, mode)
            if selected is None or r.code == selected:
                pigment(o, r, mode)

        male.male_material = male_shading

    def contour(x, y, z, r):
        d = orig(x, y, z, r)
        if selected is not None and r.code != selected:
            return d
        extra = shape(x, y, z, r, level)
        return tuple(a + b for a, b in zip(d, extra))

    planes.face = contour
    ele = shading.eye

    def eye(o, role, adapt=True):
        ele(o, role, adapt)
        if "Cornea" not in o["part"] and (selected is None or role.code == selected):
            eyes(o, role, level)

    shading.eye = male.eye = eye
