"""Strand guides. Phi runs from the forehead to the nape, theta from the crown to the hairline."""

from common import *
from sculpt import *
from mathutils.bvhtree import BVHTree
from functools import lru_cache


def hairmat(role, label="发丝", rough=0.445, mel=None):
    m = basic(role.code + " · " + label, role.hair)
    nt = m.node_tree
    ph = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    ph.location = (0, 260)
    nt.links.new(ph.outputs[0], nt.nodes.get("Material Output").inputs["Surface"])
    ph.parametrization = "MELANIN"
    if mel is None:
        mel = 0.992 - (int(role.hair[:2], 16) - 21) * 0.00185
    for k, v in [
        ("Melanin", mel),
        ("Melanin Redness", 0.046),
        ("Roughness", rough),
        ("Radial Roughness", 0.485),
        ("Random Color", 0.056 if role.male else 0.088),
        ("Random Roughness", 0.22),
    ]:
        ph.inputs[k].default_value = v
    return m


def locks(coll, role, points, width, mat, part):
    assert np.isfinite(points).all() and np.isfinite(width).all(), part
    n, k, _ = points.shape
    label = role.code + " · " + part
    cu = bpy.data.hair_curves.new(label)
    cu.add_curves([k] * n)
    cu.attributes["position"].data.foreach_set(
        "vector", np.ascontiguousarray(points, dtype="f").ravel()
    )
    cu.attributes.new("radius", "FLOAT", "POINT").data.foreach_set(
        "value", np.ascontiguousarray(np.broadcast_to(width, (n, k)), dtype="f").ravel()
    )
    cu.materials.append(mat)
    o = bpy.data.objects.new(label, cu)
    coll.objects.link(o)
    o["part"] = part
    o["strand_count"] = n
    return o


def tree(p, me):
    return BVHTree.FromPolygons(p.tolist(), [list(f.vertices) for f in me.polygons])


def brows(group, role, coll):
    face = group["Std_Skin_Head"]
    p = coords(face)
    # Smooth skin surface for root placement; project from the front so roots do not float.
    view()
    d = face.evaluated_get(bpy.context.evaluated_depsgraph_get())
    tr = tree(coords(d), d.data)
    rng = np.random.default_rng(role.seed + 157)
    male = role.male
    n = 1640 if male else 685
    k = 7
    t = np.linspace(0, 1, k)[None]
    sg = rng.choice([-1, 1], (n, 1))
    u = rng.beta(1.1, 1.37, (n, 1))
    v = np.clip(rng.normal(0, 0.485, (n, 1)), -1.27, 1.27)
    # Short, random hairs fan upwards at the inner brow. Outer ends comb down.
    L = rng.uniform(3.1, 7.4, (n, 1))
    dx = (0.34 + 0.675 * smooth(u / 0.33)) * L
    q = u + 0.023 * t * dx
    arch = 4.28 + (role.seed % 7) * 0.274
    if male:
        arch = {"M01": 3.46, "M02": 1.93, "M03": 2.86, "M04": 3.21, "M05": 2.17}[role.code]
    zz = (
        (47.96 if male else 50.5)
        + (role.brow * 2.0)
        + arch * np.sin((q - 0.18) * 3.8)
        - smooth((q - 0.65) / 0.48) * 1.57
    )
    zz += (role.shape[2] - 1) * 49 + (role.seed % 11 - 5) * 0.19 + sg * 0.42
    span = (5.33 if male else 3.02) * np.maximum(0, 1.0 - q**2.39) ** 0.55
    zz += span * v * (1 - 0.5 * t) + L * (0.658 - 0.79 * smooth(u / 0.34)) * t + 1.06 * np.sin(t * pi)
    xx = sg * ((13.43 if male else 13.2) + q * (38.33 if male else 39.4)) * role.shape[0]
    if male:
        width, degree, tail = {
            "M01": (1.083, -0.56, -1.13),
            "M02": (0.99, -0.28, 0.38),
            "M03": (1.01, 0.37, 0.81),
            "M04": (1.027, 0.53, 0.07),
            "M05": (1.056, -1.3, 0.82),
        }[role.code]
        xx *= width
        zz += degree + q * tail - 0.631 * sg * q * (1.2 - q) + 0.49 * (1.0 - q)
        zz += 0.494 * np.sin(6.0 * q + sg)
    zz += rng.normal(0, 0.53, (n, 1))
    yy = np.zeros_like(xx)
    # Front projection for first, middle and last points, then a gentle arch.
    for j in (0, 3, 6):
        for i, (x, z) in enumerate(zip(xx[:, j], zz[:, j])):
            a = tr.ray_cast((x * 0.001, -0.24, z * 0.001), (0, 1, 0))[0]
            yy[i, j] = a.y if a else -0.076
    tt = t * 2.0
    w0 = (tt - 1) * (tt - 2) * 0.5
    w1 = tt * (2 - tt)
    w2 = (tt - 1) * tt * 0.5
    yy = (
        yy[:, 0:1] * w0
        + yy[:, 3:4] * w1
        + yy[:, 6:7] * w2
        + 0.00009
        - 0.00036 * t
        - rng.uniform(0.00013, 0.00063, (n, 1)) * np.sin(t * pi)
    )
    xyz = np.stack((xx * 0.001, yy, zz * 0.001), -1)
    widths = rng.uniform(0.000027, 0.000054, (n, 1)) * (1 - 0.89 * t**1.8)
    if not male:
        widths *= 0.76
    else:
        widths *= 0.96
    group["brows"] = locks(
        coll, role, xyz, widths, hairmat(role, "眉毛", 0.51, 0.936 if male else 0.864), "眉毛"
    )


@lru_cache(maxsize=1)
def get_radii(me_name):
    cache = D / "scalp.npy"
    if cache.exists():
        return np.load(cache)
    me = bpy.data.meshes[me_name]
    p = data()["face_base"]
    bvh = tree(p, me)
    origin = (0, 0.001, 0.048)
    a = np.zeros((241, 142))
    for i, phi in enumerate(np.linspace(-pi, pi, 241)):
        for j, theta in enumerate(np.linspace(0, 2.82, 142)):
            dx = sin(phi) * sin(theta)
            dy = -cos(phi) * sin(theta)
            dz = cos(theta)
            q = bvh.ray_cast(origin, (dx, dy, dz))
            ell = 1 / math.sqrt((dx / 0.073) ** 2 + (dy / 0.095) ** 2 + (dz / 0.099) ** 2)
            radius = q[-1] if q[0] is not None else ell
            if radius < 0.05 or radius > 0.136:
                radius = ell
            if abs(dx) > 0.25 and abs(dy) < 0.52:
                radius = min(radius, 0.073 / abs(dx))
            a[i, j] = min(ell + 0.005, radius)
    for _ in range(4):
        b = a.copy()
        b[1:-1, 1:-1] = 0.38 * a[1:-1, 1:-1] + 0.155 * (
            a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, 2:] + a[1:-1, :-2]
        )
        a = b
    np.save(cache, a)
    return a


def line(phi):
    a = np.abs((phi + pi) % (2 * pi) - pi)
    return np.interp(
        a,
        [
            0,
            0.22,
            0.42,
            0.66,
            0.804,
            0.91,
            1.05,
            1.127,
            1.196,
            1.248,
            1.314,
            1.547,
            1.8,
            1.948,
            2.085,
            2.25,
            2.47,
            2.81,
            pi,
        ],
        [
            1.113,
            1.095,
            1.127,
            1.213,
            1.304,
            1.48,
            1.54,
            1.82,
            1.907,
            1.795,
            1.594,
            1.503,
            1.497,
            1.611,
            2.121,
            2.233,
            2.33,
            2.412,
            2.432,
        ],
    )


def stack(*v):
    return np.stack(np.broadcast_arrays(*v), axis=-1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)


def plus(x):
    return x[..., None]


class Groom:
    def __init__(self, group, role, coll):
        self.group = group
        self.a = role
        self.coll = coll
        self.rng = np.random.default_rng(role.seed)
        self.hm = hairmat(role, rough=0.412 if role.male else 0.404)
        self.table = get_radii(group["Std_Skin_Head"].data.name)

    def surface(self, ph, th, lift):
        nq = np.clip(th * 50, 0.001, 140.99)
        na = ((ph + pi) % (2 * pi)) * (120 / pi)
        i = na.astype(int)
        j = nq.astype(int)
        a = na - i
        b = nq - j
        t = self.table
        rad = (1 - a) * ((1 - b) * t[i, j] + b * t[i, j + 1]) + a * (
            (1 - b) * t[i + 1, j] + b * t[i + 1, j + 1]
        )
        rad += lift
        x = np.sin(ph) * np.sin(th) * rad
        y = -np.cos(ph) * np.sin(th) * rad
        z = np.cos(th) * rad
        return stack(x, y + 0.001, z + 0.048)

    def add(self, p, wd, name, world=False):
        if not world:
            p = p * np.array(self.a.shape[:3])
        self.group[name] = locks(self.coll, self.a, p, wd, self.hm, name)

    def roots(self, count, n, frac=1):
        rng = self.rng
        groups = count // n
        ph = rng.uniform(-pi, pi, (groups, 1))
        a = line(ph) * frac
        th = np.arccos(1 - rng.uniform(0.003, 1, (groups, 1)) * (1 - np.cos(a)))
        jitter = lambda z, k: np.repeat(z, n, axis=0) + rng.normal(0, k, (groups * n, 1))
        p = jitter(ph, 0.036)
        t = jitter(th, 0.031)
        t = np.clip(t, 0.016, line(p) * frac)
        return p, t, lambda k=1: np.repeat(rng.uniform(-k, k, (groups, 1)), n, axis=0)

    def short(self):
        rng = self.rng
        name = self.a.style
        crew = name == "crew"
        sport = name == "sport"
        wave = name == "wave"
        part = name == "part"
        fringe = name == "fringe"
        p, root, F = self.roots(66600, 36)
        n = len(p)
        t = np.linspace(0, 1, 15)[None]
        U = lambda k=1: rng.uniform(-k, k, (n, 1))
        sep = {"crew": 0, "sport": -0.12, "part": 0.45, "wave": -0.18, "fringe": -0.33}[name]
        front = (1 - smooth((np.abs(p) - 0.72) / 0.69)) * smooth((1.62 - root) / 0.64)
        side = 1 - front
        # Root lengths vary smoothly through the parting, crown, nape and temples.
        side_len = 0.198 if crew else (0.302 if sport else 0.492)
        height = 0.006 if crew else (0.012 if sport else (0.025 if wave else 0.019))
        cap = line(p)
        space = cap - root
        goal = (
            cap
            + (
                (0.123 if crew else 0.141 if sport else 0.296 if part else 0.443 if wave else 0.423)
                + F(0.065)
                + U(0.051)
                + 0.045 * np.sin(13 * p)
            )
            * front
            + (0.083 + F(0.04)) * side
        )
        slope = 0.25 if crew else 0.414 if sport else (0.887 if wave else 0.815)
        L = (side_len * side + slope * front) * (1 + F(0.21) + U(0.14))
        L = np.maximum(0.036, np.minimum(L, goal - root + 0.014))
        # Divide the locks at a lateral part, broaden the wave through its arc.
        gap = np.tanh((np.sin(p) * np.sin(root) - sep) * 5.38)
        sweep = (
            -0.31 + 0.282 * gap
            if part
            else -0.084 + 0.23 * gap
            if wave
            else 0.245 - 0.056 * gap
            if fringe
            else 0.092
        )
        sweep = sweep * front + 0.066 * side * np.sin(p)
        swing = (0.18 * front + 0.062 * side) * gap
        theta = root + L * (0.64 * t + 0.36 * t * t)
        phi = p + (sweep + F(0.104) + U(0.043)) * t + swing * np.sin(pi * t)
        fly = (rng.random((n, 1)) < 0.029).astype(float)
        phase = F(pi)
        arch = np.maximum(0, np.sin(t * 2.68)) ** 0.82
        lift = (
            height
            * (0.86 + F(0.29) + U(0.116))
            * (0.48 + 0.59 * front)
            * arch
            * (0.78 + 0.22 * smooth(space / 0.47))
        )
        lift += 0.00055 + 0.00154 * t - 0.00176 * (1 - t) ** 3 + 0.007 * fly * t * t
        lift += F(0.0024) * t * t + (0.0014 + 0.0028 * wave) * np.sin(t * (6.2 + wave * 3) + phase) * t
        phi += (0.016 + 0.051 * wave) * np.sin(t * (7.2 + wave * 3) + phase) * t
        q = self.surface(phi, theta, lift)
        q[:, :, 2] += (0.006 if part else 0.004 if wave else 0.003) * front * np.sin(t * pi) + (
            0.0018 + 0.003 * fly
        ) * np.sin(t * 6 + U(pi)) * t
        if not crew:
            q[:, :, 1] -= front * np.maximum(0, theta - 1.17) * (0.019 if sport else 0.029)
        q[:, :, 0] += U(0.0018) * np.sin(7.05 * t) + U(0.0023) * t
        widths = (0.000044 + U(0.000012)) * (1 - 0.91 * t**2.78)
        self.add(q, widths, "短发")

    def cut(self):
        rng = self.rng
        style = self.a.style
        # Crown rosette and a continuous underlayer close to the head; drape falls tangentially.
        p, root, F = self.roots(44000, 16)
        n = len(p)
        t = np.linspace(0, 1, 13)[None]
        U = lambda k: rng.uniform(-k, k, (n, 1))
        crew = style == "crew"
        sport = style == "sport"
        front = 1 - smooth((np.abs(p) - 0.9) / 0.47)
        k = F(0.054) + U(0.015)
        dest = line(p) + 0.032 + k + front * (0.028 if crew else 0.099)
        theta = root + np.clip(dest - root, 0.047, (0.23 if crew else 0.382) + F(0.05)) * t
        ph = p + (F(0.08) + U(0.014) + 0.084) * t
        rad = (-0.00134 + 0.00226 * t + np.sin(t * 2.47) * (0.004 + F(0.002))) + 0.00038 * np.sin(
            t * 9.1 + F(pi)
        ) * t
        rad += smooth((np.abs(p) - 1.8) / 0.31) * 0.0021 * t
        base = self.surface(ph, theta, rad)
        base[:, :, 1] += 0.0035 * smooth((np.abs(p) - 1.72) / 0.65)
        self.add(base, (0.000052 + U(0.000008)) * (1 - 0.8 * t * t), "发根")
        # Locks form across rather than down the scalp. Each lock has a distinct arc and endpoint.
        tons = {
            "part": (970, 46, 0.83),
            "crew": (1130, 38, 0.324),
            "sport": (580, 62, 0.49),
            "wave": (880, 51, 0.75),
            "fringe": (810, 52, 0.751),
        }
        c, z, L = tons[style]
        if crew:
            L = 0.21
        if sport:
            L = 0.478
        n = c * z
        t = np.linspace(0, 1, 21)[None]
        batch = lambda v: np.repeat(v, z, axis=0)
        F = lambda a: batch(rng.uniform(-a, a, (c, 1)))
        U = lambda k: rng.uniform(-k, k, (n, 1))
        pat = style == "part"
        wave = style == "wave"
        fringe = style == "fringe"
        origin = F(pi)
        facing = 1.0 - smooth((np.abs(origin) - 0.83) / 0.666)
        rear = smooth((np.abs(origin) - 1.89) / 0.435)
        axis = F(1.0)
        root = (line(origin) - 0.14) * np.sqrt((1 + axis) * 0.5)
        splay = 0.034 if crew else 0.044
        phi = origin + U(splay * 1.57)
        root = np.maximum(0.006, root + U(0.04))
        front = facing * smooth((1.62 - root) / 0.67)
        parting = 0.285 if pat else -0.12 if wave else -0.33 if fringe else 0.085
        delta = np.sin(origin) * np.sin(root) - parting
        side = np.tanh(8.45 * delta)
        # Each clump turns back on itself as its tips fall. The whole part runs up and over the temple.
        unit_len = np.clip(L * (1.0 + F(0.235)) * (0.58 + 0.44 * front + 0.23 * rear), 0.115, 1.28)
        lift_gap = np.exp(-((delta / 0.24) ** 2))
        wave_shape = 0.094 * np.sin(6.1 * origin + 0.18) + 0.047 * np.cos(12.1 * origin)
        fringe_cut = (
            (0.039 if crew else 0.095 if sport else 0.362 if pat else 0.314 if fringe else 0.426)
            + wave_shape
            + F(0.124)
        )
        end = (
            line(origin)
            + front * (fringe_cut - (0.134 if pat else 0.05 if wave else 0.074) * lift_gap)
            + 0.066 * (1 - front)
            + F(0.063)
        )
        tail = np.minimum(unit_len, np.maximum(0.082, end - root)) + U(0.036)
        roll = F(0.07)
        if pat:
            twist = front * (0.37 * side - 0.39 - 0.278 * root + 0.089 * lift_gap)
        elif fringe:
            twist = front * (0.15 + 0.17 * np.cos(4.8 * origin + 0.36) + 0.095 * side)
        elif wave:
            twist = front * (0.29 * side - 0.099)
        elif sport:
            twist = front * (0.03 * side + 0.47)
        else:
            twist = front * 0.05
        twist += (1 - front) * np.sin(origin) * 0.169 + F(0.118) + U(0.023)
        arc = np.sin(pi * t)
        theta = root + tail * (t - 0.119 * arc)
        angular = phi + twist * t + arc * ((0.14 if pat else 0.11) * side * front + roll)
        velvet = F(0.0038)
        free = rng.random((n, 1)) < 0.026
        # Tips converge within a tuft, but loose hairs leave the silhouette.
        angular += (origin - phi) * t * 0.684 + 0.72 * free * U(0.079) * t
        freq = F(1.4)
        phase = F(pi)
        angular += np.sin(t * (6.0 + 3 * wave + freq) + phase) * t * (0.024 + 0.047 * wave)
        high = 0.0021 if crew else 0.012 if sport else 0.014 if pat else 0.017 if wave else 0.010
        rad = (high + velvet) * (0.48 + 0.52 * front + 0.15 * rear) * np.sin(t * 2.64)
        rad += (
            front * (0.004 + F(0.005)) * arc + U(0.00155) * arc + (0.0024 + velvet) * t * t + 0.00113
        )
        rad += 0.00163 * np.sin(6.5 * t + phase) * t + free * U(0.009) * t * t - 0.0031 * (1 - t) ** 4
        if crew:
            rad = rad * 0.45 + 0.0017 * t
            theta = root + tail * t * 0.982
        if sport:
            rad += 0.0064 * front * t * t * front
            theta -= 0.16 * t * t * front
        q = self.surface(angular, theta, rad)
        q[:, :, 1] += rear * 0.004
        q[:, :, 1] -= front * np.maximum(0, theta - 1.17) * 0.021
        q[:, :, 2] += front * (F(0.0038) + (0.002 if pat else 0.001 if sport else 0.002)) * arc
        q[:, :, 2] -= front * t * t * (0.004 + F(0.0035) + U(0.002))
        # Taper the central crown. Keep the directional whorl from lifting as a single cone.
        h0 = (
            (0.1508 if pat else 0.1559 if wave else 0.1501 if crew else 0.154)
            - 3.87 * (q[:, :, 0] + (0.013 if pat else 0.002)) ** 2
            - 2.56 * (q[:, :, 1] + 0.012) ** 2
        )
        crown = 0.005 * np.logaddexp(0.0, (q[:, :, 2] - h0) / 0.005)
        q[:, :, 2] -= (0.613 if pat or crew else 0.406) * crown
        # Blend the lifted tips of the crown smoothly into the neighbouring lock.
        crown_z = q[:, :, 2].copy()
        q[:, :, 2] -= (
            0.67
            * np.maximum(0.0, crown_z - np.mean(crown_z, axis=1)[:, None] - 0.012)
            * smooth((crown_z - 0.143) / 0.017)
        )
        q[:, :, 0] += t * t * smooth((crown_z - 0.148) / 0.014) * F(0.0014)
        q[:, :, 0] -= (0.51 if pat else 0.236) * crown
        if pat:
            top = smooth((q[:, :, 2] - 0.108) / 0.04)
            q[:, :, 0] -= 0.0051 * top
            q[:, :, 1] -= 0.002 * top
        q[:, :, 0] += (
            U(0.00082) * np.sin(t * 6.54) + U(0.00072) * t + (wave * 0.004) * np.sin(t * 9 + phase) * t
        )
        self.add(q, (0.00004 + U(0.00001)) * (1 - 0.92 * t**2.26), "发顶与刘海")

    def tie(self):
        style = self.a.style
        rng = self.rng
        knot = style in ("knot", "loop")
        # The path curves around the skull into a small ring at the elastic.
        anchor = getattr(
            self, "anchor", {"knot": -0.24, "loop": 0.535, "tail": 0.064, "ponytail": 0.394}[style]
        )
        direction = np.array([0, cos(anchor), sin(anchor)])
        right = np.array([1, 0, 0])
        up = np.cross(right, direction)
        y0, z0 = direction[1:]
        target = self.surface(np.array([pi]), np.array([pi / 2 - anchor]), 0.0105)[0]
        p, th, F = self.roots(57120, 24)
        n = len(p)
        t = np.linspace(0, 1, 23)[None]
        U = lambda k: rng.uniform(-k, k, (n, 1))
        x = np.sin(p) * np.sin(th)
        y = -np.cos(p) * np.sin(th)
        z = np.cos(th)
        az = np.arctan2(x, y * up[1] + z * up[2])
        phi = np.arccos(np.clip(y * y0 + z * z0, -1, 1))
        # Sweep back the fringe; strands near the part curl away to opposite sides.
        part = -0.172 if style in ("knot", "tail") else 0.16
        offset = (0.305 if knot else 0.177) * np.tanh((x - part) * 8) * smooth((phi - 1.4) / 1.28)
        az = az + np.sin(t * pi) * (offset + F(0.066) + U(0.023)) + 0.081 * t
        u = phi * (1.0 - t) + (0.096 + F(0.032) + U(0.028)) * t
        a = np.sin(u) * np.sin(az)
        b = np.cos(u) * y0 + np.sin(u) * np.cos(az) * up[1]
        c = np.cos(u) * z0 + np.sin(u) * np.cos(az) * up[2]
        p2 = np.arctan2(a, -b)
        th2 = np.arccos(np.clip(c, -1, 1))
        phase = F(pi)
        fly = (rng.random((n, 1)) < 0.038).astype(float)
        lift = (
            -0.0011
            + 0.0013 * t
            + 0.0126 * t**6
            + (0.0072 + F(0.0039) + U(0.0015) + fly * 0.007) * np.sin(pi * t) ** 0.53
        )
        lift += 0.00274 * np.sin(6 * t + phase) * np.sin(t * pi)
        lift += 0.00202 * smooth((np.abs(p2) - 1.73) / 0.5) + 0.0044 * bell(
            (u - 2.34) / 0.54
        ) * np.sin(t * pi)
        q = self.surface(p2, th2, lift)
        # Gather into the elastic, preserving the density seen on the back.
        knotc = (
            target + plus(np.sin(az[:, -1:]) * 0.009) * right + plus(np.cos(az[:, -1:]) * 0.009) * up
        )
        q = q * (1.0 - plus(smooth((t - 0.82) / 0.18))) + knotc * plus(smooth((t - 0.82) / 0.18))
        q[:, :, 0] += np.sin(t * pi) * 0.0019 * np.sin(t * 8 + phase)
        self.add(q, (0.000045 + U(0.000011)) * (1 - 0.36 * t), "梳拢")
        # Back and crown detail, a few flyaways lifting above the part.
        jj = rng.choice(n, 2090, replace=False)
        fine = q[jj].copy()
        fine += unit(fine - [0, 0.002, 0.048]) * plus(
            rng.uniform(0.001, 0.008, (len(jj), 1)) * np.sin(pi * t) ** 0.43
        )
        self.add(fine, 0.000032 * (1 - 0.78 * t), "浮发")
        self.elastic(target, direction, up)
        if knot:
            self.knot(target, direction, up)
        else:
            self.pony(target, direction, up)
        # The sideburns are fitted separately.

    def elastic(self, target, direction, up):
        n = 78
        m = 16
        u = np.linspace(0, 2 * pi, n, endpoint=False)[:, None]
        w = np.linspace(0, 2 * pi, m, endpoint=False)[None]
        ring = plus(np.sin(u)) * [1, 0, 0] + plus(np.cos(u)) * up
        rad = 0.012 + 0.0012 * np.sin(u * 13)
        p = target + plus(rad + 0.0031 * np.cos(w)) * ring + plus(0.0052 * np.sin(w)) * direction
        p = p.reshape(-1, 3) * np.array(self.a.shape[:3])
        me = bpy.data.meshes.new("针织发圈")

        def vertex(i, j):
            return (i % n) * m + (j % m)

        me.from_pydata(
            p.tolist(),
            [],
            [
                (vertex(i, j), vertex(i, j + 1), vertex(i + 1, j + 1), vertex(i + 1, j))
                for i in range(n)
                for j in range(m)
            ],
        )
        mat = basic(
            self.a.code + " · 针织发圈",
            {"knot": "8a6646", "tail": "3f3d32", "loop": "583c2b", "ponytail": "484444"}[self.a.style],
            0.76,
        )
        me.materials.append(mat)
        ob = bpy.data.objects.new(self.a.code + " · 发绳", me)
        self.coll.objects.link(ob)
        self.group["tie"] = ob
        ob["part"] = "tie"
        for g in me.polygons:
            g.use_smooth = True

    def pony(self, target, direction, up):
        rng = self.rng
        n = 18880
        t = np.linspace(0, 1, 26)[None]
        U = lambda k: rng.uniform(-k, k, (n, 1))
        F = lambda k: np.repeat(rng.uniform(-k, k, (n // 40, 1)), 40, axis=0)
        high = self.a.style == "ponytail"
        side = 0.014 if high else -0.019
        length = 0.227 if high else 0.196
        a = F(pi) + U(0.11)
        r0 = np.sqrt((1 + F(1.0)) * 0.5)
        u = t * (0.9 + F(0.115) + U(0.064))
        y = (0.083 if high else 0.071) * (1.0 - np.exp(-6 * u)) - (0.018 if high else 0.009) * u
        z = (0.069 if high else 0.051) * (1.0 - np.exp(-5 * u)) - (length + 0.071) * u**1.275
        x = side * (np.sin(pi * u * 1.03) + 1.13 * u) + 0.004 * np.sin(2 * pi * u) * u
        path = stack(x, y, z)
        tangent = unit(np.gradient(path, axis=1))
        ax = unit(np.cross(tangent, [1, 0, 0]))
        s = r0 * (0.009 + 0.017 * np.sin(u * 2.55)) + 0.0055 * u + 0.004 * np.sin(8 * u) * u
        tx = a + 0.35 * np.sin(4 * u) + u * F(0.32)
        noise = (0.003 + U(0.0017)) * u
        pos = path + target + plus(s * np.sin(tx)) * [1, 0, 0] + plus(s * np.cos(tx)) * ax
        pos[:, :, 0] += u * (U(0.003) + F(0.008)) + noise * np.sin(12 * u + U(pi))
        pos[:, :, 1] += u * (U(0.003) + F(0.012)) + noise * np.cos(11 * u + U(pi))
        pos[:, :, 2] += u * (U(0.005) + F(0.01))
        self.add(pos, (0.000042 + U(0.000013)) * (1 - 0.91 * t**2.75), "马尾")

    def knot(self, target, direction, up):
        n = 24600
        t = np.linspace(0, 1, 27)[None]
        rng = self.rng
        U = lambda k: rng.uniform(-k, k, (n, 1))
        F = lambda k: np.repeat(rng.uniform(-k, k, (n // 60, 1)), 60, axis=0)
        a = F(pi) + U(0.134)
        r0 = np.sqrt(np.maximum(0.005, (1 + F(0.85) + U(0.158)) * 0.5))
        r = 0.032 if self.a.style == "knot" else 0.028
        # Curving coiled locks around an oblate bun. The axis points away from the head.
        theta = (1.72 + F(0.39) + U(0.06)) * pi * t
        phi = a + (3.48 + F(0.55)) * t
        radius = (
            0.008 + r * (0.72 + 0.33 * r0) * (np.sin(0.92 * pi * t) ** 0.77) + 0.003 * np.sin(theta)
        )
        radius += 0.0036 * np.sin(10 * t + F(pi)) + U(0.0017)
        h = 0.019 * (1 - np.cos(theta)) + 0.012 * r0 + 0.0042 * np.cos(t * 8 + F(pi))
        p = (
            target
            + plus(radius * np.cos(phi)) * [1, 0, 0]
            + plus(radius * np.sin(phi)) * up
            + plus(h) * direction
        )
        p += plus(t * t * U(0.004)) * up
        self.add(p, (0.000041 + U(0.000013)) * (1.0 - 0.92 * t**2.6), "发髻")

    def temple(self):
        n = 1520
        t = np.linspace(0, 1, 17)[None]
        rng = self.rng
        U = lambda k: rng.uniform(-k, k, (n, 1))
        F = lambda k: np.repeat(rng.uniform(-k, k, (n // 10, 1)), 10, axis=0)
        s = np.sign(F(1.0))
        long = self.a.style in ["knot", "loop"]
        u = t * (0.89 + F(0.22) + U(0.062))
        part = F(0.108)
        ph = s * (1.101 + 0.035 * u + 0.1 * np.sin(pi * u * 1.93) + part + U(0.034))
        theta = 1.135 + U(0.088) + (0.98 if long else 0.704) * u
        rad = 0.0032 + (F(0.00185) + U(0.00088)) + 0.0068 * np.sin(t * pi)
        p = self.surface(ph, theta, rad)
        p[:, :, 0] += s * (0.012 * u + 0.0122 * u * u + F(0.0057) * t)
        p[:, :, 1] += -0.004 + F(0.007) * t + U(0.002) + 0.005 * np.sin(t * 7.2)
        p[:, :, 2] -= u * (0.016 if long else 0.007)
        self.add(p, (0.000036 + U(0.00001)) * (1 - 0.94 * t**1.8), "鬓角")


# Draw a comb section from several authored guides in head space.
def section(g, guides, n, name, spread=1.0, width=1.0, steps=27, variation=0.08):
    ctrl = np.array(guides, dtype="f") * 0.001
    rng = g.rng
    U = lambda k: rng.uniform(-k, k, (n, 1))
    seeds = max(12, n // 38)
    sec = rng.integers(seeds, size=n)
    F = lambda k: rng.uniform(-k, k, (seeds, 1))[sec]
    f = np.clip((F(0.5) + 0.5 + U(0.039)) * (len(ctrl) - 1), 0, len(ctrl) - 1.00001)
    ids = np.floor(f).astype(int).ravel()
    t = f - ids[:, None]
    q = (1 - t[:, :, None]) * ctrl[ids] + t[:, :, None] * ctrl[ids + 1]
    q += (
        rng.normal(size=q.shape) * 0.0013 + rng.normal(size=(seeds, ctrl.shape[1], 3))[sec] * 0.00177
    ) * spread
    q[:, 0, 2] -= 0.0145
    q[:, 1, 2] -= 0.0067
    q[:, 1, 1] += 0.0036
    q = np.concatenate([2 * q[:, :1] - q[:, 1:2], q, 2 * q[:, -1:] - q[:, -2:-1]], 1)
    t = np.linspace(0, 1, steps)[None]
    k = t * (ctrl.shape[1] - 1) * (1.0 - 0.024 + F(variation) + U(0.036))
    idx = np.clip(k.astype(int), 0, ctrl.shape[1] - 2)
    h = plus(k - idx)
    a, b, c, d = [q[np.arange(n)[:, None], idx + i] for i in range(4)]
    xyz = 0.5 * (
        2 * b
        + (-a + c) * h
        + (2 * a - 5 * b + 4 * c - d) * h * h
        + (-a + 3 * b - 3 * c + d) * h * h * h
    )
    loose = (rng.random((n, 1)) < 0.057).astype(float)
    xyz[:, :, 0] += (U(0.00114) + F(0.002)) * np.sin(t * 7 + U(0.553)) * t * spread
    xyz[:, :, 1] -= (0.00025 + U(0.00049) + loose * U(0.0032)) * np.sin(t * pi) + U(
        0.0008
    ) * t * spread
    xyz[:, :, 2] += U(0.00232) * t * t * spread
    g.add(xyz, (0.00004 + U(0.000013)) * width * (1 - 0.94 * t**2.26), name)


def fringe(g):
    style = g.a.style
    if style in ["loop", "ponytail", "tail", "knot"]:
        # Tapered long side sections. The broad sheets around the temple are divided into locks.
        coverage = 1.0 if style in ["tail", "knot"] else 0.57
        direction = 1 if style in ["loop", "tail"] else -1
        for sign in (-1, 1):
            p = sign * direction
            u = np.array(
                [
                    [
                        (6 + 14 * p, -41, 144),
                        (21 + 8 * p, -77, 121),
                        (48, -81, 92),
                        (65, -52, 59),
                        (69, -36, 24),
                        (64, -46, -8),
                        (72, -30, -39),
                    ],
                    [
                        (24 + 17 * p, -38, 138),
                        (46, -68, 113),
                        (58, -66, 92),
                        (67, -43, 54),
                        (73, -39, 21),
                        (70, -43, -6),
                        (70, -28, -27),
                    ],
                    [
                        (38, -30, 137),
                        (49, -57, 116),
                        (65, -53, 91),
                        (74, -32, 65),
                        (74, -23, 40),
                        (66, -30, 8),
                        (69, -24, -14),
                    ],
                ],
                dtype="f",
            )
            u[:, :, 0] *= sign
            if style == "ponytail":
                u[:, -2:, 2] += 13
                u[:, -2:, 1] += 6
            if style == "tail":
                u[:, -2:, 2] -= 23
            if style == "knot":
                u[:, -3:, 1] -= 9
            section(g, u, int((1120 if p > 0 else 729) * coverage), "鬓边 " + str(sign), 0.98, 0.747)
    if style == "loop":
        q = [
            [(-15, -34, 146), (-37, -77, 126), (-57, -77, 93), (-64, -64, 62), (-61, -56, 21)],
            [(-12, -31, 146), (-23, -82, 122), (-36, -101, 95), (-44, -97, 73), (-53, -83, 53)],
            [(-8, -41, 146), (-11, -86, 122), (-11, -106, 95), (-17, -106, 72), (-30, -103, 53)],
            [(-2, -42, 146), (8, -86, 121), (15, -104, 95), (13, -105, 72), (10, -98, 57)],
            [(5, -42, 146), (22, -85, 121), (31, -101, 94), (29, -103, 73), (21, -101, 54)],
            [(13, -42, 146), (31, -80, 121), (48, -91, 95), (49, -88, 71), (55, -74, 44)],
            [(22, -34, 142), (44, -67, 116), (64, -59, 92), (68, -44, 65), (68, -33, 26)],
        ]
        section(g, q, 1684, "薄刘海", 0.92, 0.89, variation=0.053)
    elif style in ["ponytail", "knot", "tail"]:
        sign = 1 if style != "knot" else -1
        wisps = np.array(
            [
                [
                    (14, -28, 143),
                    (4, -68, 135),
                    (-21, -103, 104),
                    (-42, -101, 77),
                    (-66, -72, 55),
                    (-67, -44, 16),
                ],
                [
                    (18, -28, 143),
                    (-7, -76, 130),
                    (-32, -100, 106),
                    (-58, -81, 83),
                    (-76, -49, 54),
                    (-74, -25, 20),
                ],
                [
                    (11, -28, 143),
                    (-26, -66, 128),
                    (-51, -75, 101),
                    (-68, -52, 75),
                    (-73, -32, 55),
                    (-71, -20, 32),
                ],
            ],
            dtype="f",
        )
        wisps[:, 0, 2] -= 8.0
        wisps[:, 1, 2] -= 3.4
        wisps[:, 2, 1] += 4.6
        wisps[:, :, 0] *= sign
        section(
            g, wisps, 3650 if style == "tail" else 853 if style == "knot" else 620, "侧分", 0.99, 0.977
        )
        wisps[:, :, 0] *= -1
        wisps[:, 0:2, 0] -= 23 * sign
        wisps[:, 2:, 2] += 8.1
        section(g, wisps, 878 if style != "ponytail" else 398, "另一侧", 1.01, 0.938)
        if style == "ponytail":
            q = [
                [(8, -30, 144), (5, -75, 124), (-12, -101, 100), (-23, -103, 76), (-20, -99, 52)],
                [(10, -30, 144), (14, -77, 127), (17, -102, 100), (11, -106, 73), (14, -103, 55)],
                [(15, -30, 141), (20, -72, 123), (39, -92, 101), (44, -97, 69), (47, -91, 47)],
            ]
            section(g, q, 234, "风中碎发", 1.21, 0.825)


def third_length(group, role):
    k = "Hair_MAT_Transparency"
    o = group.get(k)
    if not o:
        return
    p = coords(o)
    x, y, z = p.T.copy()
    f = smooth((0.012 - z) / 0.087)
    if role.style == "page":
        p[:, 2] = (
            z
            + f
            * (-0.058 - 0.014 * smooth((y - 0.018) / 0.089) + 0.0065 * np.sin(y * 42 + x * 18) - z)
            * 0.753
        )
        p[:, 0] = x * (1 - 0.148 * f) + 0.0035 * f * np.sin(y * 82)
        p[:, 1] -= 0.016 * f
    elif role.style == "natural":
        p[:, 2] = z - (0.03 + 0.012 * np.sin(39 * x - 21 * y)) * f
        p[:, 0] += np.sign(x) * (0.005 * np.sin(52 * y + 123 * z) + 0.006) * f
        p[:, 0] -= 0.007 * smooth((z - 0.089) / 0.055)
        p[:, 1] -= 0.023 * f
    setcoords(o, p)


def wisp_correction(g):
    # Ease flyaways round the upper root of the ear rather than straight across it.
    for nm in ("梳拢", "浮发", "发根"):
        o = g.group.get(nm)
        if not o:
            continue
        p = coords(o)
        x, y, z = p.T.copy()
        hard = (
            smooth((0.069 - z) / 0.032)
            * smooth((z + 0.018) / 0.022)
            * smooth((y + 0.03) / 0.028)
            * smooth((0.056 - y) / 0.026)
        )
        p[:, 0] -= np.sign(x) * np.maximum(0, np.abs(x) - 0.063) * hard
        setcoords(o, p)


def comb(group, role, coll):
    brows(group, role, coll)
    if role.male:
        g = Groom(group, role, coll)
        g.cut()
        wisp_correction(g)
        import forelock

        forelock.combfront(g)
    elif role.style in ("ponytail", "knot", "loop", "tail"):
        g = Groom(group, role, coll)
        g.tie()
        fringe(g)
        wisp_correction(g)
    elif role.style in ("page", "natural"):
        third_length(group, role)
