"""Spring wardrobe adjustments and hand finishing for the campus fittings."""

from shading import *


def extend_cuffs(o, a):
    """Add skin under each open shirt cuff, maintaining the forearm weighting."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    layer = bm.verts.layers.deform.verify()
    ct = 0
    for side in [".L", ".R"]:
        arm = a.data.bones["fore" + side]
        w = arm.tail_local
        axis = (arm.head_local - w).normalized()
        index = o.vertex_groups[arm.name].index
        edges = [
            e for e in bm.edges if e.is_boundary and all((v.co - w).length < 0.071 for v in e.verts)
        ]
        if len(edges) < 8:
            continue
        if (
            sum(((e.verts[0].co + e.verts[1].co) * 0.5 - w).dot(axis) for e in edges) / len(edges)
            > 0.029
        ):
            continue
        for j in range(6):
            items = bmesh.ops.extrude_edge_only(bm, edges=edges)["geom"]
            edges = [q for q in items if isinstance(q, bmesh.types.BMEdge) and q.is_boundary]
            for q in items:
                if isinstance(q, bmesh.types.BMFace):
                    q.smooth = True
                if not isinstance(q, bmesh.types.BMVert):
                    continue
                radius = (q.co - w) - axis * (q.co - w).dot(axis)
                q.co += axis * 0.0073 + radius * (-0.014 if j < 2 else -0.075)
                for k, v in list(q[layer].items()):
                    q[layer][k] = v * 0.33
                q[layer][index] = q[layer].get(index, 0) + 0.67
                ct += 1
    if ct:
        bm.to_mesh(o.data)
        o.data.update()
    bm.free()
    o["wrist_extension"] = ct


def islands(o):
    n = len(o.data.vertices)
    idx = list(range(n))

    def root(i):
        while idx[i] != i:
            idx[i] = idx[idx[i]]
            i = idx[i]
        return i

    for e in o.data.edges:
        a, b = e.vertices
        idx[root(b)] = root(a)
    return np.asarray([root(i) for i in range(n)])


def tailor(o, role, spec):
    from seam import unique

    unique(o)
    me = o.data
    p = coords(o)
    orig = p.copy()
    h = spec.stature
    q = p / h
    x, y, z = q.T
    u = np.abs(x)
    u1 = np.asarray([v.normal[:] for v in me.vertices])
    nm = spec.uniform
    tee = nm in ["male_casualsuit02", "male_casualsuit06", "female_casualsuit01"]
    broad = nm == "male_casualsuit05"
    woven = nm == "male_casualsuit01"
    top = np.zeros(len(p))
    contrast = np.zeros(len(p))
    other = np.zeros(len(p))
    if woven:
        # The whole suit shares one island. Vertex colour identifies the waist seam.
        tint = me.color_attributes.get("Tint")
        if tint:
            c = np.zeros((len(p), 4), "f")
            tint.data.foreach_get("color", c.ravel())
            c0 = c[z > 0.71].mean(0)[:3]
            c1 = c[z < 0.29].mean(0)[:3]
            top[:] = np.linalg.norm(c[:, :3] - c0, axis=1) < np.linalg.norm(c[:, :3] - c1, axis=1)
        else:
            top[:] = smooth((z - 0.55) / 0.04)
    else:
        ids = islands(o)
        for k in np.unique(ids):
            take = ids == k
            if z[take].max() < 0.66:
                continue
            top[take] = 1.0
            if broad and int(take.sum()) < 800:
                if int(take.sum()) < 330:
                    contrast[take] = 1.0
                else:
                    other[take] = 1.0
    att(o, "裁片", np.stack((top, contrast, other), 1))
    # Soft folds relax away from the shoulders, accentuating the shirt's texture at the waist.
    if tee or woven:
        belt = 0.568 if tee else 0.584
        waist = bell((z - belt - 0.021) / 0.075) * smooth((0.115 - u) / 0.039) * top
        side = bell((u - 0.089) / 0.036) * bell((z - 0.641) / 0.085) * top
        q1 = 156 * z + 22 * u + 18.1 * y + role.seed
        wrinkles = 0.00242 * waist * np.sin(q1 + 0.75 * np.sin(39.0 * x))
        wrinkles += side * 0.0021 * np.sin(154 * z - 62 * x + np.sin(19 * y))
        wrinkles += 0.00131 * waist * np.cos(63 * x - 64 * y + 116 * z + 1.2)
        p = p + wrinkles[:, None] * u1
        if tee:
            # A little room below the chest, and ease around the sleeves.
            rise = smooth((z - 0.502) / 0.056) * smooth((0.79 - z) / 0.108) * top
            p[:, 1] -= 0.0135 * rise * smooth(-y / 0.07) * smooth((0.118 - u) / 0.04)
            p[:, 0] += 0.0057 * np.sign(x) * rise * smooth(u / 0.077)
            if spec.name in ("雨", "寻桌", "舒"):
                p[:, 2] -= top * 0.0051 * smooth((0.758 - z) / 0.068)
            if role.code == "F02":
                # Both books rest at the padded shirt front. Smooth one triangular high point
                # while keeping the lower edge loose. Work in skinning rest space.
                face = smooth((-y - 0.052) / 0.062) * top
                press = bell((z - 0.729) / 0.044) * smooth((0.177 - u) / 0.061)
                p[:, 1] += face * (0.00819 * press + 0.00189 * bell((z - 0.687) / 0.045))
                back = smooth((y + 0.013) / 0.057) * smooth((0.17 - u) / 0.05) * top
                p[:, 1] += back * (
                    0.00921 * bell((z - 0.628) / 0.054) - 0.00832 * bell((z - 0.561) / 0.032)
                )
                p[:, 2] += 0.0031 * top * smooth((0.59 - z) / 0.044) * np.sin(37 * x + 18 * y + 0.36)
                p[:, 1] += (
                    0.00175 * top * bell((z - 0.602) / 0.063) * np.sin(93 * x + 27 * y + 49 * z + 1.5)
                )
        setcoords(o, p)
    if woven:
        for side in (".L", ".R"):
            a = o.parent.data.bones["fore" + side]
            d = a.tail_local - a.head_local
            d.normalize()
            p = sleeve(o, role, spec, side, p)
        setcoords(o, p)
    import styling

    if role.code == "M05":
        for side in (".L", ".R"):
            p = styling.jogger(o, p, side)
    p = styling.bottoms(p, o.parent, role, spec, top)
    setcoords(o, p)
    if role.code == "F04" and role.shot == 45:
        # Give the outside edge of the collar extra room at the trap.
        ab = np.abs(p[:, 0])
        f = (
            smooth((ab - 0.034) / 0.04)
            * smooth((0.16 - ab) / 0.051)
            * smooth((p[:, 2] - h + 0.347) / 0.125)
            * smooth((p[:, 1] + 0.057) / 0.084)
        )
        p[:, 2] += 0.012 * f
        p[:, 1] += 0.009 * f
        setcoords(o, p)
    if me.shape_keys:
        delta = coords(o) - orig
        for k in me.shape_keys.key_blocks:
            pts = np.zeros_like(delta)
            k.data.foreach_get("co", pts.ravel())
            k.data.foreach_set("co", (pts + delta).astype("f").ravel())
    # Cloth and trim. Dye is applied selectively and leaves the rig's trousers intact.
    m = o.active_material.copy()
    o.data.materials[0] = m
    g = Graph(m)
    t = g.attr("rest_xyz")
    xr, yr, zr = g.xyz(t)
    upper, piping, inner = g.xyz(g.attr("裁片"))
    z = g.mul(zr, 1 / h)
    xx = g.mul(xr, 1 / h)
    y = g.mul(yr, 1 / h)
    x = g.math("ABSOLUTE", xx)
    col = g.inp()
    tint = srgb(spec.jacket)

    def wave(v, f):
        return g.math("SINE", g.mul(v, f))

    def band(v, a, b, blur=0.0009):
        return g.mul(g.range(v, a - blur, a), g.range(v, b, b + blur, 1, 0))

    def plaid(v, period, l=0.74):
        return g.range(wave(v, 2 * pi / period), l, 0.99)

    def stripes(c, white, method="thin"):
        freq = 0.012 if method == "thin" else 0.0261
        return g.mix(
            g.mul(0.86, plaid(g.add(z, g.mul(y, 0.027)), freq, 0.79 if method == "thin" else 0.55)),
            c,
            white,
        )

    def location(x0, y0, w, h):
        return g.mul(band(xx, x0, x0 + w), band(z, y0, y0 + h))

    if tee:
        garment = tint
        if role.code == "F02":
            garment = g.mix(
                g.mul(band(x, 0.116, 0.223), 0.82), garment, stripes(garment, srgb("f5efdb"), "thin")
            )
            garment = g.mix(band(z, 0.55, 0.552), garment, srgb("82a4a1"))
        elif role.code == "F03":
            garment = g.mix(
                band(x, 0.111, 0.203), garment, g.mix(band(z, 0.713, 0.723), garment, srgb("eadfc6"))
            )
            garment = g.dye(garment, (1.066, 0.933, 0.876))
        elif role.code == "F07":
            # Keep the actual club print on the upper back.
            garment = g.mix(g.range(yr, 0.016, 0.073), tint, col)
        elif role.code == "M04":
            garment = stripes(srgb("d8dace"), srgb("566c70"), "thin")
            garment = g.mix(g.range(z, 0.745, 0.749), garment, srgb("d8dace"))
        elif role.code == "M05":
            garment = g.mix(g.range(x, 0.086, 0.127), tint, srgb("1e394d"))
            garment = g.mix(band(x, 0.117, 0.122), garment, srgb("d5ddd3"))
            garment = g.mix(band(x, 0.125, 0.127), garment, srgb("c2b497"))
            garment = g.mix(band(z, 0.64, 0.649), garment, srgb("256175"))
            panel = g.add(x, g.mul(z, -0.226))
            garment = g.mix(
                g.mul(g.range(panel, -0.092, -0.065), g.range(x, 0.169, 0.144)),
                garment,
                srgb("225161"),
            )
            garment = g.mix(
                g.mul(g.mul(band(panel, -0.071, -0.069), g.range(x, 0.169, 0.144)), 0.83),
                garment,
                srgb("d5d9c8"),
            )
            garment = g.mix(
                g.mul(band(z, 0.786, 0.79), g.range(x, 0.054, 0.031)), garment, srgb("b8cac6")
            )
        import jersey

        garment = jersey.knit(o, role, g, top, garment)
        col = g.mix(upper, col, garment)
    elif woven:
        c = col
        if role.code == "F05":
            c = g.mix(
                g.mul(0.302, g.math("MAXIMUM", plaid(z, 0.022, 0.18), plaid(xx, 0.022, 0.18))),
                c,
                srgb("e9e5d5"),
            )
            c = g.dye(c, (0.813, 1.026, 1.08), 0.66)
        if role.code == "F06":
            c = g.dye(c, (1.07, 0.875, 0.681), 0.52)
        if role.code == "F04":
            c = g.dye(c, (0.75, 0.844, 0.923), 0.64)
        if role.code == "M03":
            if role.shot == 25:
                # This seated rig borrows an orange shirt. Transfer its woven luminosity only.
                shade = g.range(g.inputs(g.n("RGBToBW"), c), 0.052, 0.47, 0.746, 1.24)
                c = g.dye(tint, shade)
            c = g.mix(g.mul(0.186, plaid(g.add(xx, g.mul(y, 0.27)), 0.007, 0.768)), c, srgb("bbcdda"))
        # Double topstitching along the placket.
        fg = g.mul(g.range(yr, -0.047, -0.084), g.range(z, 0.563, 0.611))
        pick = g.mul(band(x, 0.0066, 0.0071, 0.00024), g.range(wave(z, 2590.0), -0.11, 0.13))
        c = g.dye(c, (0.56, 0.618, 0.652), g.mul(pick, fg))
        col = g.mix(upper, col, c)
    elif broad:
        m2 = role.code == "M02"
        base = srgb("233548" if m2 else "354756")
        jacket = base
        if m2:
            jacket = g.mix(g.range(z, 0.765, 0.773), base, srgb("4a565e"))
            jacket = g.mix(band(z, 0.763, 0.767), jacket, srgb("bcc2bb"))
        mid = srgb("bcb5a6") if m2 else srgb("739293")
        stripe = srgb("e4ded0") if m2 else srgb("aec0b6")
        mid = g.mix(g.mul(0.41, plaid(xx, 0.008, 0.783)), mid, stripe)
        garment = g.mix(piping, jacket, g.dye(jacket, (1.22, 1.24, 1.23)))
        garment = g.mix(inner, garment, mid)
        col = g.mix(upper, col, garment)
    col = styling.recolour(g, col, upper, role, t, (xx, y, z))
    g.set(Base_Color=col, Roughness=0.708, Sheen_Weight=0.144)
    # Secondary weave with an independent frequency on the weft.
    grain = g.noise(t, 871, 3, 0.69)
    thread = g.mul(wave(xr, 11530.0), wave(zr, 10370.0))
    g.bump(g.add(grain, g.mul(0.184, thread)), 0.442, 0.000316)
    g.layout()


def sleeve(o, role, spec, side, p):
    a = o.parent
    name = "fore" + side
    bone = a.data.bones[name]
    axis = (bone.tail_local - bone.head_local).normalized()
    rel = p - np.array(bone.tail_local)
    h = rel @ np.array(axis)
    delta = rel - h[:, None] * np.array(axis)
    r = np.linalg.norm(delta, axis=1)
    mask = smooth((0.099 - r) / 0.03) * smooth((h + 0.128) / 0.103)
    towards = h * 0.72 - 0.012
    if (role.code == "M03" and role.shot == 25) or (role.code == "F05" and role.shot == 12):
        towards = np.minimum(h * 0.62 - 0.02, -0.015)
    # In the last 65mm the sleeve belongs to the forearm, never to the flexing palm.
    want = (0.033 + 0.0023 * np.sin(h * 146)) * (1.06 if role.male else 1.0)
    new = delta / np.maximum(0.0001, r[:, None]) * want[:, None]
    p += mask[:, None] * (new - delta + (towards - h)[:, None] * np.array(axis))
    band = np.flatnonzero((mask > 0.52) & (r > 0.006)).tolist()
    for g in o.vertex_groups:
        g.remove(band)
    o.vertex_groups[name].add(band, 1.0, "REPLACE")
    return p


def cuffs(a, role, spec, coll):
    from geo import Mesh, ortho

    for side in [".L", ".R"]:
        bone = a.data.bones["fore" + side]
        at = bone.tail_local
        axis = (at - bone.head_local).normalized()
        A, B, _ = ortho(axis)
        # Woven cuff with a folded lip, two thread rows and a pressed snap.
        g = Mesh()
        n = 52
        tag = role.code + " · 袖口" + side
        active = role.code == "M05"
        mat = basic(tag, tuple(np.array(srgb("163747" if active else spec.jacket)) * 0.827), 0.64)
        shader = Graph(mat)
        noise = shader.noise(shader.n("TexCoord").outputs["Object"], 1024)
        shader.bump(noise, 0.46, 0.00024)
        shader.set(Sheen_Weight=0.163)
        thread = basic(tag + " · 线", tuple(np.array(srgb(spec.jacket)) * 0.46), 0.718)
        metal = basic(tag + " · 扣", "8c8276", 0.367, 0.42)

        def vertex(angle, z, r):
            t = A * cos(angle) + B * sin(angle)
            return (
                at + axis * z + t * (r + 0.0008 * cos(5 * angle) + 0.00042 * sin(12 * angle + 48 * z))
            )

        r0 = 0.0366 if not role.male else 0.0388
        rings = [
            (-0.043, r0 - 0.0028),
            (-0.038, r0 + 0.0005),
            (-0.029, r0 + 0.0008),
            (-0.011, r0),
            (0.001, r0),
            (0.003, r0 - 0.0016),
            (0.001, r0 - 0.003),
            (-0.014, r0 - 0.004),
        ]
        for j, (z, r) in enumerate(rings):
            g.points([vertex(i * 2 * pi / n, z, r) for i in range(n)])
        for j in range(len(rings) - 1):
            for i in range(n):
                ib = j * n + i
                ia = j * n + (i + 1) % n
                g.f(mat, (ib, ia, ia + n, ib + n), True)
        for z, rad in [(-0.032, r0 + 0.00116), (-0.002, r0 + 0.00034)]:
            for i in range(n):
                g.tube(
                    thread,
                    [vertex((i + t) * 2 * pi / n, z, rad) for t in (0, 0.933 if active else 0.72)],
                    0.000346,
                    5,
                )
        angle = 2.183 if side == ".R" else 1.06
        point = vertex(angle, -0.017, r0 + 0.001)
        if not active:
            g.ball(metal, point, 0.00382, 14, 8)
        ob = bpy.data.objects.new(tag, g.mesh(tag))
        coll.objects.link(ob)
        ob.parent = a
        ob.vertex_groups.new(name="fore" + side).add(
            list(range(len(ob.data.vertices))), 1.0, "REPLACE"
        )
        md = ob.modifiers.new("随前臂", "ARMATURE")
        md.object = a
        md.use_deform_preserve_volume = True
        ob["p2_role"] = role.code
        ob["part"] = "cuff"


def undershirt(a, role, spec, coll):
    """A clipped knit insert made from the masked chest, weighted to the existing neck and chest."""
    import proxy

    vs = proxy.fit(spec.sex, spec.bias)
    ph = proxy.landmarks(vs)["head"]
    b = a.data.bones["head"]
    h = b.head_local.z
    scale = (b.tail_local - b.head_local).length / np.linalg.norm(ph[1] - ph[0])
    coords0 = proxy.reshape(vs - ph[0]) * scale + np.asarray(b.head_local)
    x, y, z = coords0.T
    mask = (z < h - 0.098) & (z > h - 0.307) & (np.abs(x) < 0.105) & (y < -0.012)
    labels, w = proxy.baseweights(True)
    _, f, uv, *_ = proxy.meshfile(proxy.BASE / "base.obj", "body")
    p, fc, u, w = proxy.restrict((coords0, f, uv, w), mask, all_=True)
    t = p[:, 0]
    p[:, 1] -= 0.00332
    p[:, 1] += 0.018 * smooth((np.abs(t) - 0.032) / 0.054) * smooth(
        (h - 0.151 - p[:, 2]) / 0.086
    ) + 0.013 * smooth((h - 0.256 - p[:, 2]) / 0.04)
    # Clip in a curved coordinate system to make a round neck edge.
    target = h - (0.138 if role.male else 0.134) + 0.022 * np.minimum((t / 0.066) ** 2, 1.74)
    p[:, 2] -= target
    me = bpy.data.meshes.new(role.code + " · 内搭")
    me.from_pydata(p.tolist(), [], fc)
    obj = bpy.data.objects.new(role.code + " · 棉质内搭", me)
    coll.objects.link(obj)
    obj.parent = a
    for j, label in enumerate(labels):
        if label not in a.data.bones or not (w[:, j] > 0.0001).any():
            continue
        g = obj.vertex_groups.new(name=label)
        for i in np.flatnonzero(w[:, j] > 0.0001):
            g.add([int(i)], float(w[i, j]), "REPLACE")
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(
        bm,
        geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
        dist=0.00001,
        plane_co=(0, 0, 0),
        plane_no=(0, 0, 1),
        clear_outer=True,
    )
    for v in bm.verts:
        v.co.z += h - (0.138 if role.male else 0.134) + 0.022 * min((v.co.x / 0.066) ** 2, 1.74)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.update()
    col = {
        "F04": "414e58",
        "M01": "c2c6bd",
        "M02": "b6bac1",
        "M03": "ddd9ca",
        "F06": "cdae81",
        "F05": "c6dedc",
        "F01": "d2c7b2",
    }[role.code]
    mat = basic(role.code + " · 圆领棉织", col, 0.74)
    me.materials.append(mat)
    g = Graph(mat)
    att(obj, "棉", coords(obj))
    q = g.attr("棉")
    noise = g.noise(q, 1367, 3)
    g.bump(noise, 0.478, 0.00026)
    g.set(Sheen_Weight=0.216)
    md = obj.modifiers.new("内搭随身", "ARMATURE")
    md.object = a
    md.use_deform_preserve_volume = True
    md = obj.modifiers.new("车边", "SUBSURF")
    md.render_levels = 2
    md.levels = 1
    md = obj.modifiers.new("厚度", "SOLIDIFY")
    md.thickness = 0.00155
    md.offset = 0.16
    md = obj.modifiers.new("领边", "BEVEL")
    md.width = 0.00067
    md.segments = 3
    obj["p2_role"] = role.code
    obj["part"] = "undershirt"
