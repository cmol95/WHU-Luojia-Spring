"""Hand-built clothing and props for the second casting pass."""

from extras_hair import *
from shading import *


def kitmat(name, hex, rough=0.48, metal=0, grain=0):
    m = basic(name, hex, rough, metal)
    if grain:
        g = Graph(m)
        p = g.n("TexCoord").outputs["Object"]
        n = g.noise(p, grain, 3.6, 0.74)
        g.bump(n, 0.474, 0.000205)
    return m


def headset(group, r, coll):
    g = Mesh()
    shell = kitmat("律 · 青灰铝", "3f4d50", 0.366, 0.461, 734)
    dark = kitmat("律 · 磨砂壳", "182020", 0.479, 0.116, 862)
    leather = kitmat("律 · 耳垫", "252a29", 0.511, 0, 760)
    edge = kitmat("律 · 亮边", "94a09b", 0.276, 0.836)
    mount = kitmat("律 · 滑杆", "313736", 0.259, 0.754)
    badge = kitmat("律 · 黄铜刻度", "ad8b63", 0.322, 0.52)

    def band(a, y, e):
        return V(((0.1008 + e) * sin(a), y + 0.007 + 0.015 * cos(a), 0.051 + (0.1152 + e) * cos(a)))

    def arc(mat, a, b, d, h, offset=0):
        pts = []
        for phi in np.linspace(a, b, 111):
            line = []
            for th in np.linspace(0, 2 * pi, 32, endpoint=False):
                y = d * math.copysign(abs(cos(th)) ** 0.454, cos(th))
                x = h * math.copysign(abs(sin(th)) ** 0.56, sin(th))
                line.append(band(phi, y, offset + x))
            pts.append(line)
        g.grid(mat, pts, True, True, False, True)

    arc(shell, -1.32, 1.32, 0.0126, 0.00273)
    arc(leather, -0.932, 0.932, 0.0134, 0.0051, -0.0061)
    for k in (-1, 1):
        g.tube(
            mount, [band(t, 0.01228 * k, 0.00061) for t in np.linspace(-1.315, 1.315, 76)], 0.00052, 6
        )
    for sd in (-1, 1):
        arc(mount, sd * 1.26, sd * 1.569, 0.0081, 0.00192, -0.00029)
        anchor = V((sd * 0.088, 0.006, 0.0157))

        def pos(h, y, z):
            # tilt 8° to follow the axis of the ear
            return anchor + V((sd * (h - 0.111 * z), 0.984 * y + 0.171 * z, 0.984 * z - 0.171 * y))

        def case(mat, rad, ratio=1.22):
            pts = [
                [
                    pos(h, ry * cos(t), ry * ratio * sin(t))
                    for t in np.linspace(0, 2 * pi, 72, endpoint=False)
                ]
                for h, ry in rad
            ]
            g.grid(mat, pts, True, True, sd < 0)

        case(
            leather,
            [
                (-0.003, 0.017),
                (-0.010, 0.019),
                (-0.011, 0.027),
                (-0.009, 0.034),
                (-0.007, 0.0361),
                (-0.002, 0.0372),
                (0.002, 0.0372),
                (0.005, 0.0341),
                (0.006, 0.0212),
                (0.004, 0.0171),
                (-0.003, 0.017),
            ],
        )
        case(
            dark,
            [
                (0.002, 0.001),
                (0.0031, 0.037),
                (0.005, 0.038),
                (0.008, 0.0381),
                (0.01, 0.037),
                (0.011, 0.032),
                (0.012, 0.0004),
            ],
        )
        case(
            shell,
            [
                (0.0067, 0.036),
                (0.009, 0.0365),
                (0.013, 0.0359),
                (0.0163, 0.0328),
                (0.0188, 0.031),
                (0.02, 0.026),
                (0.0208, 0.018),
                (0.021, 0.006),
                (0.021, 0.00005),
            ],
        )
        case(edge, [(0.0098, 0.0364), (0.0104, 0.03672), (0.0108, 0.0366)])
        case(dark, [(0.0181, 0.028), (0.0193, 0.0288), (0.0196, 0.02825)])
        for k in (-1, 1):
            pts = [
                pos(0.012, 0, 0.049),
                pos(0.012, 0.018 * k, 0.047),
                pos(0.014, 0.036 * k, 0.031),
                pos(0.0155, 0.038 * k, 0.001),
            ]
            g.tube(shell, curve(pts, 7), 0.00206, 9)
            g.cylinder(dark, pos(0.014, 0.033 * k, 0), pos(0.014, 0.04 * k, 0), 0.00424, 20)
            g.cylinder(edge, pos(0.014, 0.0392 * k, 0), pos(0.014, 0.0404 * k, 0), 0.00212, 16)
        g.tube(dark, [pos(0.012, -0.007, 0.047), pos(0.012, 0.007, 0.047)], 0.00437, 15)
        for j, h in enumerate((0.0032, 0.0058, 0.0097, 0.0061, 0.00278)):
            y = (j - 2) * 0.0022
            g.tube(badge, [pos(0.0212, y, -h * 0.5), pos(0.0212, y, h * 0.5)], 0.000466, 8)
        if sd > 0:
            for j in range(3):
                g.ball(
                    dark,
                    pos(0.0125, 0.005 + j * 0.005, -0.043 + j * 0.0027),
                    (0.00177, 0.00289, 0.00168),
                )
    obj(group, coll, g, "头戴式耳机", r)


def band(group, r, coll):
    g = Mesh()
    w = kitmat("远 · 汗带", "172834", 0.713, 0, 950)
    Graph(w).set(Sheen_Weight=0.296)
    seam = kitmat("远 · 纱线", "45515c", 0.68, 0, 1536)
    trim = kitmat("远 · 浅纱", "cac4b2", 0.73)
    skull = group["Std_Skin_Head"]
    t = tree(coords(skull), skull.data)
    n = 176
    angles = np.arange(n) * 2 * pi / n
    profile = []
    outer = []
    for z0 in np.linspace(-0.014, 0.014, 17):
        pts = []
        for v in angles:
            z = 0.064 + 0.0196 * cos(v) + 0.0025 * sin(v) ** 2 + z0 + 0.00154 * sin(2 * v)
            start = V((0, -0.008, z))
            towards = V((sin(v), -cos(v), 0))
            hit, normal, idx, d = t.ray_cast(start + towards * 0.176, -towards, 0.143)
            if hit is None:
                d = 0.092
            rad = 0.176 - d
            pred = 1.0 / math.sqrt((sin(v) / 0.076) ** 2 + (cos(v) / 0.095) ** 2)
            if abs(rad - pred) > 0.021:
                rad = pred
            pts.append(rad + 0.00465)
            if abs(z0) < 0.00001:
                outer.append(z)
        pts = np.array(pts)
        for j in range(5):
            pts = pts * 0.4 + np.roll(pts, 1) * 0.3 + np.roll(pts, -1) * 0.3
        profile.append(pts)
    profile = np.array(profile)
    # Smooth the longitudinal cut of the cloth, including the hairline on the forehead.
    tr = np.arange(17)
    q = np.polyfit(tr[:13], profile[:13], 1)
    for j in range(17):
        profile[j] = profile[j] * 0.14 + (j * q[0] + q[1]) * 0.86
    for j in range(4):
        profile = (
            0.4 * profile + 0.3 * np.roll(profile, 1, axis=1) + 0.3 * np.roll(profile, -1, axis=1)
        )

    def point(i, j, dr):
        v = angles[i % n]
        rad = profile[j, i % n] + dr + 0.00045 * cos(11 * v + 0.423 * j)
        return V((rad * sin(v), -0.008 - rad * cos(v), outer[i % n] + (j - 8) * 0.00175))

    bands = (
        [(0, -0.003), (0, -0.001)]
        + [(j, 0) for j in range(17)]
        + [(16, -0.001), (16, -0.003)]
        + [(j, -0.00561) for j in range(16, -1, -1)]
        + [(0, -0.003)]
    )
    g.grid(w, [[point(i, j, h) for i in range(n)] for (j, h) in bands], True, True)
    for j in [0, 1, 14, 15]:
        g.tube(seam, [point(i, j, 0.000174) for i in range(n + 1)], 0.00049, 6)
    for j in (3, 5, 7, 9, 11, 13):
        g.tube(seam, [point(i, j, 0.00008) for i in range(n + 1)], 0.00011, 5)
    g.tube(
        trim,
        [point(i, 5 + int(round(5 * sin(pi * (i - 10) / 7))), 0.00065) for i in range(10, 18)],
        0.000727,
        8,
    )
    # Compress cut hair beneath the woven band, leaving separate flyaways above it.
    for ob in group.values():
        if ob.type != "CURVES" or ob.get("part") == "眉毛":
            continue
        p = coords(ob)
        x, y, z = p.T
        v = np.arctan2(x, -y - 0.008)
        i = np.round(v * n / (2 * pi)).astype(int) % n
        ht = z - np.array(outer)[i]
        j = np.clip((ht / 0.00175 + 8.5).astype(int), 0, 16)
        rad = np.maximum(np.hypot(x, y + 0.008), 0.00001)
        d = profile[j, i] - 0.0028
        fade = smooth((0.0207 - np.abs(ht)) / 0.00698)
        k = 1 + np.minimum(0, d / rad - 1) * fade
        p[:, 0] *= k
        p[:, 1] = (p[:, 1] + 0.008) * k - 0.008
        setcoords(ob, p)
    obj(group, coll, g, "运动汗带", r)


def head(alt, group, r, coll):
    if alt == "M08":
        headset(group, r, coll)
    if alt == "M07":
        band(group, r, coll)


def cloth(alt, o, r, m):
    g = Graph(o.active_material)
    uv = g.attr("rest_xyz")
    x, y, z = g.xyz(uv)
    ab = g.math("ABSOLUTE", x)
    top, acc, inside = g.xyz(g.attr("裁片"))
    col = g.inp()

    def bw(t):
        return g.inputs(g.n("RGBToBW"), t)

    def stripe(k, period, a):
        return g.range(g.math("SINE", g.mul(k, 2 * pi / period)), a, 0.999)

    if alt == "M06":
        jacket = g.mix(acc, srgb("4e5740"), srgb("696e55"))
        shirt = srgb("d9caab")
        shirt = g.mix(g.mul(stripe(x, 0.014, 0.852), 0.48), shirt, srgb("6e786d"))
        dye = g.mix(inside, jacket, shirt)
        col = g.mix(top, col, dye)
    elif alt == "M07":
        k = g.range(ab, 0.143, 0.166)
        stripe0 = g.mul(g.range(ab, 0.15, 0.153), g.range(ab, 0.161, 0.158))
        garment = g.mix(k, srgb("973c34"), srgb("263440"))
        garment = g.mix(stripe0, garment, srgb("d3c8b7"))
        garment = g.mix(g.range(z, 1.383, 1.353), garment, g.dye(garment, (0.74, 0.717, 0.77)))
        garment = g.mix(
            g.mul(g.mul(g.range(z, 1.372, 1.37), g.range(z, 1.367, 1.369)), g.range(ab, 0.136, 0.133)),
            garment,
            srgb("b66a4e"),
        )
        garment = g.dye(garment, g.range(g.noise(uv, 236), 0.141, 0.842, 0.88, 1.14))
        col = g.mix(top, col, garment)
    elif alt == "F09":
        # A small madras check laid out in shirt rest coordinates.
        xx = g.add(x, g.mul(y, 0.21))
        zz = g.add(z, g.mul(y, -0.18))
        swatch = srgb("933e32")
        for u in [xx, zz]:
            swatch = g.mix(g.mul(0.399, stripe(u, 0.052, -0.13)), swatch, srgb("462928"))
            swatch = g.mix(g.mul(0.535, stripe(g.add(u, 0.021), 0.052, 0.929)), swatch, srgb("ddb8a4"))
            swatch = g.mix(
                g.mul(0.217, stripe(g.add(u, 0.0128), 0.026, 0.973)), swatch, srgb("d7ae9b")
            )
        col = g.mix(top, col, g.dye(swatch, g.range(bw(col), 0.023, 0.32, 0.84, 1.16)))
    elif alt == "M08":
        plaid = g.mul(0.23, stripe(g.add(z, g.mul(y, 0.1)), 0.023, 0.916))
        c = g.mix(plaid, srgb("304641"), srgb("99b0a5"))
        c = g.mix(g.mul(0.17, stripe(x, 0.048, 0.77)), c, srgb("1e312d"))
        col = g.mix(top, col, c)
    elif alt == "F10":
        col = g.mix(top, col, g.mix(0.527, col, srgb("e8e4d8")))
    elif alt == "F08":
        band = g.mul(stripe(g.add(z, g.mul(y, 0.041)), 0.043, 0.879), g.range(z, 1.264, 1.222))
        col = g.mix(g.mul(top, band), col, srgb("cbd1ba"))
    g.set(Base_Color=col)
    g.layout()


def continuity(ob, a, role, alt):
    # Work under the jaw and above the collar in the rest-pose head coordinate system.
    # Same dye, roughness, normal and SSS on the head/bridge/neck boundaries.
    space = R(a).inverted()
    points = coords(ob)
    p = xform(points, space)
    x, y, z = p.T
    h = z - 0.21 * y
    w = smooth((0.083 - abs(x)) / 0.019) * smooth((0.091 - abs(y)) / 0.027)
    under = smooth((h + 0.158) / 0.028) * smooth((-0.042 - h) / 0.026) * w
    # Softly round the two narrow seams without changing either lip or jawline.
    edges = np.array([e.vertices[:] for e in ob.data.edges])
    v, other = np.vstack([edges, edges[:, ::-1]]).T
    count = np.maximum(1, np.bincount(v, minlength=len(p)))
    amount = (
        w * smooth((h + 0.144) / 0.033) * smooth((-0.047 - h) / 0.025) * smooth((y + 0.057) / 0.03)
    )
    correct = points.copy()
    for _ in range(4):
        avg = np.stack(
            [np.bincount(v, weights=correct[other, i], minlength=len(p)) / count for i in range(3)],
            axis=1,
        )
        correct += np.clip(avg - correct, -0.003, 0.003) * amount[:, None] * 0.406
    delta = correct - points
    setcoords(ob, correct)
    if ob.data.shape_keys:
        for key in ob.data.shape_keys.key_blocks:
            q = np.zeros_like(correct)
            key.data.foreach_get("co", q.ravel())
            key.data.foreach_set("co", np.asarray(q + delta, "f").ravel())
    att(ob, "颈肩位置", p)
    att(ob, "颈肩羽化", np.stack((under, under, under), 1))
    tint = tuple(
        np.array((0.452, 0.288, 0.213) if role.male else (0.607, 0.389, 0.281)) * np.array(role.skin)
    )
    for mat in ob.data.materials:
        if (
            not mat
            or not mat.node_tree
            or not any(k.type == "BSDF_PRINCIPLED" for k in mat.node_tree.nodes)
        ):
            continue
        if any(part in mat.name for part in ("指甲", "月牙", "甲床")):
            continue
        g = Graph(mat)
        r = g.attr("颈肩位置")
        m = g.xyz(g.attr("颈肩羽化"))[0]
        cl = g.dye(tint, g.range(g.noise(r, 197, 4.0), 0.197, 0.774, 0.924, 1.063))
        cl = g.dye(cl, g.range(g.noise(r, 71, 3), 0.23, 0.799, 0.947, 1.039))
        if "颈部" in mat.name:
            m = 1.0
        col = g.inp()
        col = tuple(col[:3]) if not isinstance(col, bpy.types.NodeSocket) else col
        g.set(Base_Color=g.mix(m, col, cl))
        for k, w0 in [
            ("Roughness", 0.58),
            ("Specular IOR Level", 0.219),
            ("Subsurface Scale", 0.00145),
            ("Subsurface Weight", 0.18),
            ("Coat Weight", 0.0),
        ]:
            orig = g.inp(k)
            g.put(g.bs.inputs[k], g.add(g.mul(m, w0), g.mul(orig, g.add(1.0, g.mul(m, -1.0)))))
        prev = g.bs.inputs["Normal"]
        n = prev.links[0].from_socket if prev.links else None
        fresh = g.bump(g.noise(r, 1104, 4.0), 0.178, 0.000094, False)
        if n is not None:
            f = g.n("Mix", data_type="VECTOR")
            g.put(f.inputs[0], m)
            g.put(f.inputs[4], n)
            g.put(f.inputs[5], fresh)
            g.put(prev, f.outputs[1])
        g.layout()
