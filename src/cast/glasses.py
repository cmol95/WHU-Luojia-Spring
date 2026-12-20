"""Hand-built spectacles with bevelled rims, inset lenses, hinges and pads."""

from shading import *
from geo import Mesh, curve


def power(x, q):
    return math.copysign(abs(x) ** q, x)


def fit(group, role, coll, style=""):
    tag = role.code
    female = not role.male
    rounder = role.glasses == "round"
    frame = basic(
        tag + " · 镜框",
        {"F08": "8f6039", "M06": "443c36"}.get(style, "513a2e" if female else "20232a"),
        0.254 if style else 0.286,
        0.76 if style else 0.685,
    )
    hinge = basic(tag + " · 铰链", "b28969" if female else "64717a", 0.253, 0.78)
    tip = basic(tag + " · 眼镜脚", "251812" if female else "15171b", 0.416, 0.019)
    clear = basic(tag + " · 透明鼻托", "dad4cc", 0.28, 0.088)
    Graph(clear).set(Alpha=0.415)
    g = Mesh()
    coords = []
    fc = []
    lens = basic(tag + " · 防反射镜片", (0.72, 0.87, 0.914), 0.078, 0.0)
    nt = lens.node_tree
    shader = Graph(lens)
    trans = shader.n("BsdfTransparent")
    trans.inputs[0].default_value = (0.989, 0.994, 0.996, 1)
    f = shader.n("Fresnel")
    f.inputs["IOR"].default_value = 1.428
    mix = shader.n("MixShader")
    shader.inputs(
        mix, shader.mul(f.outputs[0], 0.45 if style else 0.74), trans.outputs[0], shader.bs.outputs[0]
    )
    shader.put(next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0], mix.outputs[0])
    shader.layout()
    n = 92
    for sg in (-1, 1):
        w = 0.0264 if female else 0.028
        h = 0.0223 if rounder else 0.0186
        xc = 0.03365 if female else 0.0347
        zc = 0.0325 if female else 0.0321
        yc = -0.0961 if female else -0.0998
        if style == "M06":
            w, h, xc, zc, yc = 0.02434, 0.02053, 0.03305, 0.0338, -0.09422
        if style == "F08":
            w, h, xc, zc, yc = 0.02576, 0.02061, 0.03359, 0.03271, -0.09293

        def point(a, sz=1):
            x = w * power(
                cos(a),
                (0.742 if style == "F08" else 0.974 if style == "M06" else 0.908) if rounder else 0.54,
            )
            z = h * power(
                sin(a),
                (0.701 if style == "F08" else 0.98 if style == "M06" else 0.89) if rounder else 0.636,
            )
            y = yc + 0.143 * sz * x - 0.0031 * (1.0 - sz**2) - 0.095 * sz * z
            return V((sg * (xc + sz * x), y, zc + sz * (z + 0.062 * x)))

        path = [point(i * 2 * pi / n) for i in range(n + 1)]
        g.tube(
            frame,
            path,
            (0.000804 if female else 0.000912) if style else 0.00119 if female else 0.00164,
            9,
        )
        off = len(coords)
        coords.append(point(0, 0))
        for r1 in range(1, 10):
            for j in range(n):
                coords.append(point(j * 2 * pi / n, 0.981 * r1 / 9))

            def idx(k, j):
                return off + 1 + (k - 1) * n + j % n

            for j in range(n):
                poly = (
                    (off, idx(1, j), idx(1, j + 1))
                    if r1 == 1
                    else (idx(r1 - 1, j), idx(r1, j), idx(r1, j + 1), idx(r1 - 1, j + 1))
                )
                fc.append(poly[::sg])
        e = point(0.205)
        p = e + V((sg * 0.008, 0.003, 0.0015))
        g.tube(frame, [e, p], 0.00165, 10)
        g.ball(hinge, p, (0.00195, 0.00247, 0.00261), 10, 8)
        g.tube(
            frame,
            curve(
                [
                    p,
                    V((sg * 0.071, -0.080, 0.039)),
                    V((sg * 0.072, -0.034, 0.041)),
                    V((sg * 0.073, 0.005, 0.039)),
                ],
                5,
            ),
            0.00101 if female else 0.00134,
            10,
        )
        g.tube(
            tip,
            curve(
                [
                    V((sg * 0.073, 0.003, 0.039)),
                    V((sg * 0.073, 0.022, 0.036)),
                    V((sg * 0.07, 0.045, 0.018)),
                ],
                5,
            ),
            0.00185,
            9,
        )
        pad_y = {"M06": -0.08687, "F08": -0.08568}.get(style, yc + 0.006)
        g.ball(clear, V((sg * 0.0105, pad_y, 0.025)), (0.0026, 0.0037, 0.00593), 16, 10)
        g.tube(hinge, [point(pi + 0.36), V((sg * 0.0105, pad_y, 0.025))], 0.00065, 8)
    g.tube(
        frame,
        curve(
            [
                V((x, yc - 0.0014 - 0.0019 * cos(x * 130), zc + 0.005 + 0.0039 * cos(x * 167)))
                for x in np.linspace(-0.0104 if style else -0.0086, 0.0104 if style else 0.0086, 16)
            ],
            3,
        ),
        0.00094 if style else 0.00129,
        9,
    )
    lm = bpy.data.meshes.new(tag + " · 双镜片")
    lm.from_pydata(coords, [], fc)
    lm.materials.append(lens)
    for f in lm.polygons:
        f.use_smooth = True
    for k, m in [("镜架", g.mesh(tag + " · 镜架")), ("镜片", lm)]:
        o = bpy.data.objects.new(tag + " · " + k, m)
        coll.objects.link(o)
        o["part"] = k
        group[k] = o
