"""Second call. A plait with three locks, pinned fringe and loose bun. Men's fringe variations."""

from grooms import *
from shading import basic, Graph
from geo import Mesh, curve


def obj(group, coll, g, name, role):
    full = role.code + " · " + name
    o = bpy.data.objects.new(full, g.mesh(full))
    coll.objects.link(o)
    o["part"] = name
    group[name] = o
    return o


def cord(g, center, direction, up, rad, hue, style="绒布发圈"):
    mesh = Mesh()
    n = 126
    m = 18
    mat = basic(g.a.code + " · " + style, hue, 0.66)
    graph = Graph(mat)
    t = graph.n("TexCoord").outputs["Object"]
    graph.bump(graph.noise(t, 798), 0.37, 0.00025)
    graph.set(Sheen_Weight=0.48)
    for i in range(n):
        a = i * 2 * pi / n
        radial = cos(a) * up + sin(a) * np.array((1.0, 0.0, 0.0))
        flute = 1 + 0.101 * sin(9 * a + 0.373 * cos(5 * a)) + 0.067 * cos(13 * a + 0.56 * sin(4 * a))
        for j in range(m):
            z = j * 2 * pi / m
            R = rad * flute + (0.0066 + 0.00098 * cos(7 * a)) * cos(z)
            h = 0.0074 * sin(z) + 0.0026 * cos(9 * a)
            mesh.points([V((center + radial * R + direction * h) * np.array(g.a.shape[:3]))])
    for i in range(n):
        for j in range(m):
            k = lambda k, t: k % n * m + t % m
            mesh.f(mat, (k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)), True)
    obj(g.group, g.coll, mesh, style, g.a)


class Plait(Groom):
    anchor = 0.276

    def pony(self, target, direction, up):
        rng = self.rng
        # Three thick locks weave at two depths. The crossing order reverses on every turn.
        n = 3510
        N = n * 3
        t = np.linspace(0, 1, 63)[None]
        U = lambda k: rng.uniform(-k, k, (N, 1))
        A = np.repeat(np.arange(3), n).reshape(-1, 1) * 2 * pi / 3
        u = t * (1.0 + U(0.006) + np.maximum(t - 0.85, 0) * U(0.52))
        guide = (
            target
            + plus(0.061 * (1 - np.exp(-7 * u)) - 0.016 * u**1.4 + 0.004 * np.sin(pi * u)) * [0, 1, 0]
            + plus(0.013 * np.sin(u * 8) + 0.0051 * u) * [1, 0, 0]
            + plus(0.013 * np.sin(5.4 * u) - 0.236 * u**1.58) * [0, 0, 1]
        )
        v = np.arctan2(
            0.404 * u**0.58 - 0.067 * np.cos(5.4 * u), 0.427 * np.exp(-7 * u) - 0.0224 * u**0.4
        )
        B = stack(np.zeros_like(v), np.sin(v), np.cos(v))
        phase = 2 * pi * 2.64 * (u**1.15) + A
        narrowing = (1 - 0.398 * u) * (1.0 - 0.27 * smooth((u - 0.691) / 0.13)) + 0.51 * smooth(
            (u - 0.85) / 0.08
        )
        pattern = np.sin(phase) * 0.0103 * narrowing
        crossing = 0.00617 * np.sin(2 * phase) * narrowing
        rand = U(pi) + u * 2.63
        rr = 0.0065 * np.sqrt(rng.uniform(0.002, 1.0, (N, 1))) * narrowing * (0.98 + U(0.14))
        wisp = (rng.random((N, 1)) < 0.021).astype(float)
        a = pattern + rr * np.sin(rand) + (0.00055 + wisp * 0.00256) * np.sin(22 * u + U(3.1))
        b = crossing + rr * np.cos(rand) + 0.00062 * np.sin(21 * u + U(3.0))
        q = guide + plus(a) * [1, 0, 0] + plus(b) * B
        # Past the small tie the three tails relax into one soft, tapered bundle.
        uend = smooth((t - 0.81) / 0.083)
        s0 = q[:, 51:52, :].copy()
        a0 = rng.uniform(0, pi * 2, (N, 1))
        radius = np.sqrt(rng.uniform(0.003, 1.0, (N, 1)))
        fall = plus(np.maximum(t - 0.82, 0) / 0.18)
        p0 = q[:, 51:52].mean(axis=0, keepdims=True)
        tail = p0 + (s0 - p0) * (1.0 - uend[:, :, None]) * 0.7
        rise = (0.0042 + 0.0051 * fall[:, :, 0]) * radius
        tail = tail + plus(rise * np.sin(a0)) * [1, 0, 0] + plus(rise * np.cos(a0)) * [0, 1, 0]
        tail += fall * (
            plus(0.008 + U(0.003)) * [1, 0, 0]
            + plus(0.006 + U(0.005)) * [0, 1, 0]
            - plus(0.054 + U(0.021)) * [0, 0, 1]
        )
        q = q * (1.0 - plus(uend)) + tail * plus(uend)
        ij = 51
        hold = q[:, ij, :].mean(0)
        flow = unit(q[:, ij + 1, :].mean(0) - q[:, ij - 1, :].mean(0))
        X = unit(np.cross(flow, [0, 1, 0]))
        Y = unit(np.cross(flow, X))
        pinch = smooth((0.029 - np.abs(t - 0.821)) / 0.024)
        midd = np.mean(q, axis=0, keepdims=True)
        q -= plus(pinch * 0.22) * (q - midd)
        # Small hair tie in the same animated strand object, so its pivot follows the braid.
        hold = q[:, ij : ij + 2, :].mean(axis=(0, 1))
        nband = 148
        theta = 2 * pi * t + np.arange(nband)[:, None] * 0.732
        tie = hold + (0.00732 + 0.00018 * np.sin(theta * 3))[:, :, None] * (
            plus(np.sin(theta)) * X + plus(np.cos(theta)) * Y
        )
        tie += plus(np.linspace(-0.004, 0.004, nband)[:, None]) * flow
        wd = np.concatenate(
            [(0.000058 + U(0.000012)) * (1 - 0.87 * t**6.8), np.full((nband, t.shape[1]), 0.000225)]
        )
        self.add(np.concatenate([q, tie]), wd, "马尾")
        cu = self.group["马尾"].data
        cu.materials.append(basic(self.a.code + " · 辫尾发圈", "734b39", 0.625))
        m = cu.attributes.get("material_index") or cu.attributes.new("material_index", "INT", "CURVE")
        m.data.foreach_set("value", np.r_[np.zeros(N, "i"), np.ones(nband, "i")])
        cord(self, target + direction * 0.002, direction, up, 0.0141, "756350", "咖啡色绒发圈")


class Topknot(Groom):
    anchor = 0.909

    def knot(self, target, direction, up):
        cord(self, target - direction * 0.0002, direction, up, 0.025, "ac7962")
        super().knot(target, direction, up)
        uo = self.group["发髻"]
        P = coords(uo)
        N = uo["strand_count"]
        p0 = P.reshape(N, -1, 3)
        f = np.linspace(0.0, 1.0, p0.shape[1])[None, :]
        # Wrap the final turn towards the pin, closing the crown of the bun.
        shift = plus(smooth((f - 0.616) / 0.376))
        points = (target + 0.033 * direction + 0.009 * up) * np.array(self.a.shape[:3])
        p0 += shift * ((points - p0) * 0.752)
        setcoords(uo, p0.reshape(-1, 3))
        rng = self.rng
        n = 890
        t = np.linspace(0, 1, 28)[None]
        K = lambda k: rng.uniform(-k, k, (n, 1))
        a = K(pi) + t * (0.39 + K(1.42))
        rr = 0.018 + (0.022 + K(0.006)) * np.sin(pi * t * 0.712)
        rr += K(0.0028)
        p = (
            target
            + plus(rr * np.sin(a)) * up
            + plus(rr * np.cos(a)) * [1, 0, 0]
            + plus(0.006 + (0.029 + K(0.009)) * np.sin(pi * t)) * direction
        )
        p[:, :, 2] -= t * t * (0.008 + K(0.018))
        self.add(p, 0.000032 * (1 - 0.87 * t**2), "发髻碎发")


def bangs(g):
    guides = []
    for k in np.linspace(-1, 1, 12):
        u = abs(k)
        e = 0.85 * k
        guides.append(
            [
                (11 + 10 * k, -18, 143),
                (5 + 31 * k, -81, 131),
                (1 + 49 * k, -105 + 12 * u, 105),
                (5 + 55 * k, -108 + 15 * u, 86),
                (4 + 55 * k, -107 + 15 * u, 70),
                (-2 + 57 * k, -100 + 14 * u, 55 - 7 * u**5 + 3.51 * sin(6 * k)),
            ]
        )
    section(g, guides, 5341, "轻薄齐刘海", 1.06, 0.946, 26, 0.146)
    for s in [-1, 1]:
        guides = []
        for k in [0, 0.5, 1]:
            guides.append(
                [
                    (s * (21 + 8 * k), -39, 134),
                    (s * (59 + 4 * k), -59, 104),
                    (s * (63 + 9 * k), -73, 61),
                    (s * (64 + 11 * k), -64, 24),
                    (s * (73 + 6 * k), -48, -4),
                    (s * (75 + 3 * k), -61, -30 + 24 * k),
                ]
            )
        section(g, guides, 573, "鬓边层次" + str(s), 0.79, 0.92, 28, 0.082)


def center_part(g):
    # Sail over the forehead in two passes, opening a narrow central part.
    for s in [-1, 1]:
        guides = []
        for u in np.linspace(0, 1, 11):
            guides.append(
                [
                    (s * (6 + 27 * u) - 6, -6, 144 - 8 * u),
                    (s * (10 + 34 * u) - 5, -53, 143 - 4 * u),
                    (s * (22 + 38 * u), -92 + 36 * u, 125 - 4 * u),
                    (s * (31 + 38 * u), -101 + 39 * u, 104 - 16 * u),
                    (s * (46 + 29 * u), -99 + 43 * u, 87 - u * 12),
                    (s * (51 + 23 * u), -86 + 48 * u, 59 + 11 * sin(5 * u)),
                ]
            )
        section(g, guides, 5514, "分界" + str(s), 1.528, 1.02, 29, 0.236)
        guides = []
        for u in [0, 0.5, 1.0]:
            guides.append(
                [
                    (s * (23 + 26 * u), -35, 139),
                    (s * (52 + 18 * u), -58, 121),
                    (s * (74 + 12 * u), -58 + 17 * u, 88),
                    (s * (81 + 2 * u), -38 + 16 * u, 67),
                    (s * (73 + 5 * u), -12 + 17 * u, 37),
                ]
            )
        section(g, guides, 2694, "分界 · 鬓边" + str(s), 1.112, 1.03, 26, 0.149)
        soft = [
            [
                (s * (7 + 19 * u), -21, 149),
                (s * (19 + 18 * u), -58, 142),
                (s * (22 + 30 * u), -92, 123),
                (s * (28 + 36 * u), -108 + 23 * u, 100),
                (s * (46 + 28 * u), -102 + 32 * u, 83),
                (s * (42 + 31 * u), -95 + 49 * u, 54 + 13 * sin(7 * u)),
            ]
            for u in np.linspace(0, 1, 12)
        ]
        section(g, soft, 1861, "分界 · 零散前额" + str(s), 1.95, 0.842, 29, 0.248)


def trim(old, alt, group, role, coll):
    if alt == "F08":
        brows(group, role, coll)
        g = Plait(group, role, coll)
        g.tie()
        fringe(g)
        wisp_correction(g)
    elif alt == "F09":
        wasted = group.pop("Hair_Transparency", None)
        if wasted:
            bpy.data.objects.remove(wasted, do_unlink=True)
        old(group, role, coll)
        bob = group.get("Hair_MAT_Transparency")
        if bob:
            pp = coords(bob)
            x, y, z = pp.T.copy()
            low = smooth((-0.017 - z) / 0.04)
            pp[:, 1] -= low * np.maximum(0, y - 0.065) * 0.909
            pp[:, 2] += low * (0.007 + 0.0089 * smooth((y - 0.014) / 0.051))
            setcoords(bob, pp)
        g = Groom(group, role, coll)
        bangs(g)
    elif alt == "F10":
        brows(group, role, coll)
        g = Topknot(group, role, coll)
        g.tie()
        wisp_correction(g)
        from dataclasses import replace

        g.a = replace(role, style="knot")
        fringe(g)
    else:
        brows(group, role, coll)
        from dataclasses import replace

        g = Groom(group, role, coll)
        if alt == "M06":
            g.a = replace(role, style="crew")
        g.cut()
        wisp_correction(g)
        if alt == "M06":
            center_part(g)
            # Break up the front wave at the part and let outer locks sweep back over the temple.
            for k, v in group.items():
                if "分界" not in k:
                    continue
                pp = coords(v)
                x, y, z = pp.T.copy()
                ab = np.abs(x)
                m = smooth((0.137 - z) / 0.057) * smooth((-y - 0.018) / 0.056)
                pp[:, 1] += m * (0.0092 + 0.0024 * np.sin(z * 78 + x * 72))
                pp[:, 0] -= np.sign(x) * smooth((ab - 0.071) / 0.02) * 0.0054
                setcoords(v, pp)
        if alt == "M08":
            import forelock

            g.a = replace(role, code="M04")
            forelock.combfront(g)
            g.a = role
