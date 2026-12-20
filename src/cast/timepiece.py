"""A fitted, unbranded student watch. Vertices are built in rest space, in metres."""

import os, sys
from common import *
from mathutils.bvhtree import BVHTree


def axes(a, side):
    b = a.data.bones
    arm = b["fore" + side]
    axis = (arm.tail_local - arm.head_local).normalized()
    pivot = arm.tail_local - 0.041 * axis

    def base(j):
        return b["finger" + str(j) + "-1" + side].head_local

    radial = base(2) - base(5)
    radial = (radial - radial.dot(axis) * axis).normalized()
    n = axis.cross(radial).normalized()
    if side == ".R":
        n = -n
    return pivot, axis, radial, n


def fit(a, body, role, coll):
    from shading import basic, Graph
    from geo import Mesh

    if role.code != "F02":
        return
    code = role.code
    side = ".L"
    p, D, R, I = axes(a, side)
    N = -I
    # Handed watch. Crown points toward the hand. Offset 8 degrees toward the radius.
    angle = 0.116
    N = (N * cos(angle) + R * sin(angle)).normalized()
    Y = N.cross(D).normalized()
    X = D
    tree = BVHTree.FromPolygons(coords(body).tolist(), [f.vertices[:] for f in body.data.polygons])
    k = 96
    m = 0.001
    stations = np.linspace(-0.0077, 0.0077, 5).tolist()
    rad = np.empty((len(stations), k))
    for i, along in enumerate(stations):
        for j, t in enumerate(np.linspace(0, 2 * pi, k, endpoint=False)):
            hit = tree.ray_cast(p + along * D, N * cos(t) + Y * sin(t), 0.056)[3]
            assert hit and 0.011 < hit < 0.041, (i, j, hit)
            rad[i, j] = hit
    for _ in range(5):
        rad = 0.56 * rad + 0.22 * (np.roll(rad, 1, axis=1) + np.roll(rad, -1, axis=1))
    # Allow for the thin transition from skinning at the forearm to the wrist.
    rad += 0.00063
    g = Mesh()
    leather = basic(code + " · 栗色表带", "663f2b", 0.56)
    glass = basic(code + " · 表镜", "cad6d5", 0.057)
    bezel = basic(code + " · 磨砂不锈钢", "dfc8a4", 0.272, 0.936)
    dark = basic(code + " · 蓝钢", "202c38", 0.316, 0.41)
    ivory = basic(code + " · 月白搪瓷", "f4ebd3", 0.262, 0.018)
    thread = basic(code + " · 压线", "d1b995", 0.632)
    seconds = basic(code + " · 秒针", "a6492e", 0.341, 0.38)
    g1 = Graph(leather)
    pt = g1.n("TexCoord").outputs["Object"]
    noise = g1.noise(pt, 1618, 3, 0.7)
    g1.bump(noise, 0.382, 0.00021)
    g2 = Graph(glass)
    g2.set(Transmission_Weight=0.955, IOR=1.491, Alpha=0.255)
    layer = [(0, 0.24), (0, 1.6), (1, 1.88), (2, 1.95), (3, 1.88), (4, 1.6), (4, 0.24), (2, 0.0)]

    def pos(v, j, off):
        a = 2 * pi * j / k
        vec = N * cos(a) + Y * sin(a)
        return p + stations[v] * D + float(rad[v, j % k] + off * m) * vec

    g.points([pos(v, j, off) for v, off in layer for j in range(k)])
    for i in range(len(layer)):
        for j in range(k):
            k0 = i * k + j
            b = i * k + (j + 1) % k
            c = ((i + 1) % len(layer)) * k + (j + 1) % k
            d = ((i + 1) % len(layer)) * k + j
            g.f(leather, (k0, b, c, d), True)
    for v in (0, 4):
        for j in range(13, k - 13, 2):
            q = pos(v, j, 1.83) - D * (0.0012 if v else -0.0012)
            q1 = pos(v, j + 1, 1.83) - D * (0.0012 if v else -0.0012)
            g.tube(thread, [q, q.lerp(q1, 0.93)], 0.00019, 5)
    # Mechanical case with recessed enamel, sixty markers and independent hands.
    center = p + N * (float(rad[2, 0]) + 0.00213)

    def f(x=0.0, y=0.0, z=0.0):
        return center + (X * x + Y * y + N * z) * m

    def xy(phi, r, h):
        return f(sin(phi) * r, cos(phi) * r, h)

    g.cylinder(bezel, f(z=-0.67), f(z=4.15), 0.0151, 72, 0.01564)
    g.cylinder(dark, f(z=4.15), f(z=4.39), 0.01413, 72)
    g.cylinder(ivory, f(z=4.4), f(z=4.49), 0.01351, 72)
    g.ring(bezel, f(z=4.48), N, 0.01484, 0.00083, 76, 9)
    g.ring(dark, f(z=5.04), N, 0.01371, 0.000216, 76, 5)
    for j in range(60):
        angle = pi * j / 30
        w = 0.00029 if j % 5 else 0.00067
        g.beam(
            dark, xy(angle, 10.16 if j % 5 == 0 else 12.0, 4.55), xy(angle, 12.75, 4.55), w, 0.000116
        )
    for angle, length, h, radius, color in [
        (10.5 * pi / 6, 7.22, 4.71, 0.00103, dark),
        (pi, 10.74, 4.935, 0.00068, dark),
        (0.571 * pi, 11.39, 5.14, 0.00032, seconds),
    ]:
        g.beam(color, xy(angle, -1.28, h), xy(angle, length, h), radius, 0.00013)
    g.cylinder(bezel, f(z=5.12), f(z=5.37), 0.00089, 16)
    g.cylinder(glass, f(z=5.38), f(z=5.56), 0.014, 68)
    g.cylinder(bezel, f(14, 0, 1.7), f(16.85, 0, 1.7), 0.00147, 24)
    for side2 in (-1, 1):
        for v in (0, 4):
            g.beam(
                bezel,
                f(stations[v] * 1000, side2 * 11.77, 1.64),
                pos(v, (side2 * 11) % k, 1.15),
                0.00216,
                0.00205,
            )
        g.beam(bezel, pos(0, side2 * 11 % k, 1.09), pos(4, side2 * 11 % k, 1.09), 0.00139)
    ob = bpy.data.objects.new(code + " · 十点半", g.mesh(code + " · 腕表"))
    coll.objects.link(ob)
    ob.parent = a
    ob.vertex_groups.new(name="fore" + side).add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    md = ob.modifiers.new("时针随左腕", "ARMATURE")
    md.object = a
    md.use_deform_preserve_volume = True
    be = ob.modifiers.new("细磨边", "BEVEL")
    be.width = 0.000112
    be.segments = 2
    ob["dial"] = "10:30"
    ob["part"] = "watch"
    ob["p2_role"] = code
    return ob
