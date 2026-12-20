"""Warm iris, tear film and softened upper lid occlusion, evaluated on a packed model copy."""

import sys, os
from shading import *


def fit(o, role, take):
    attr = o.data.attributes.get("iris")
    assert attr is not None
    m = basic(role.code + " · 眼底及泪膜", (0.15, 0.04, 0.013), 0.165)
    o.data.materials[0] = m
    g = Graph(m)
    t = g.attr("iris")
    x, y, z = g.xyz(t)
    s = 1 if coords(o)[:, 0].mean() > 0 else -1
    alt = take == "2"
    low = take in ("3", "4")
    limbus = (0.00535 if alt else 0.00568) + 0.000086 * cos(role.seed)
    if low:
        limbus = (0.00583 if role.male else 0.00594) + 0.000064 * cos(role.seed)
    u = g.mul(1 / limbus, g.math("SQRT", g.add(g.mul(x, x), g.mul(z, z))))
    ray = g.vec("NORMALIZE", g.inputs(g.n("CombineXYZ"), x, z, 0))
    n = g.noise(g.vec("ADD", ray, g.vec("MULTIPLY", t, (26.0, 25.0, 27.0))), 41, 4.0)
    d = g.noise(g.vec("ADD", ray, g.vec("MULTIPLY", t, (18.0, 16.0, 19.0))), 12, 3.0)
    b = 0.359 + 0.037 * cos(role.seed * 0.31)
    iris = g.ramp(
        u,
        [
            (0.145, (0.0014, 0.0009, 0.0007)),
            (b, (0.002, 0.001, 0.0009)),
            (b + 0.036, (0.037, 0.012, 0.004)),
            (0.517, (0.115, 0.055, 0.023)),
            (0.758, (0.087, 0.038, 0.014)),
            (0.919, (0.041, 0.018, 0.008)),
            (1.0, (0.012, 0.007, 0.004)),
        ],
    )
    iris = g.dye(iris, g.range(n, 0.246, 0.76, 0.34, 1.34))
    iris = g.dye(iris, g.range(d, 0.24, 0.8, 0.64, 1.1))
    iris = g.dye(
        iris,
        (
            (0.87 if alt else 0.66) + 0.121 * cos(role.seed * 0.561),
            0.756 if alt else 0.649,
            0.653 if alt else 0.565,
        ),
    )
    # Slightly warm in the lacrimal corner, cool in the outer globe.
    xnorm = g.mul(x, -s)
    corner = g.range(xnorm, 0.00695, 0.0136)
    sclera = g.mix(g.range(u, 1.44, 2.66), (0.633, 0.642, 0.611), (0.447, 0.359, 0.326))
    sclera = g.dye(sclera, g.range(g.noise(t, 540, 4.0), 0.217, 0.786, 0.897, 1.004))
    sclera = g.dye(sclera, (1.0, 0.547, 0.497), corner)
    net = g.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    g.put(
        net.inputs["Vector"],
        g.vec(
            "ADD",
            g.vec("MULTIPLY", t, (147.0, 651.0, 632.0)),
            g.vec("MULTIPLY", (0.115, 0.125, 0.13), g.noise(t, 712, 3)),
        ),
    )
    cap = g.mul(g.range(net.outputs[0], 0.0, 0.026, 0.321, 0.0), g.range(u, 1.1, 1.927))
    sclera = g.dye(sclera, (0.95, 0.36, 0.27), cap)
    if not alt:
        sclera = g.dye(sclera, (0.893, 0.84, 0.774))
    if low:
        sclera = g.dye(sclera, (0.849, 0.853, 0.875) if role.male else (0.904, 0.913, 0.946))
        iris = g.dye(iris, (0.846, 0.81, 0.886))
    col = g.mix(g.range(u, 0.927, 1.057), iris, sclera)
    col = g.dye(col, (0.574, 0.52, 0.461), g.mul(0.762, g.range(z, -0.00294, 0.0059)))
    rough = g.mix(g.range(u, 1.0, 1.67), (0.117, 0.117, 0.117), (0.177, 0.177, 0.177))
    g.set(
        Base_Color=g.cavity(
            col, 0.0075, (0.557 if role.male else 0.501) if low else 0.274 if alt else 0.394
        ),
        Specular_IOR_Level=0.355,
        Roughness=rough,
        Subsurface_Weight=0.084,
        Subsurface_Scale=0.000576,
        Coat_Weight=0.216,
        Coat_Roughness=0.075,
    )
    g.layout()


def update(c, take):
    from roles import ROLES

    role = ROLES[c]
    eyes = [
        o
        for o in scene().objects
        if o.type == "MESH" and o.data.attributes.get("iris") and "Eye" in o.get("part", "")
    ]
    assert len(eyes) == 2, [o.name for o in eyes]
    for o in eyes:
        fit(o, role, take)
