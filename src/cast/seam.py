"""Join the new head to a single existing animated body mesh. All joins happen in rest coordinates."""

from shading import *
from mathutils.bvhtree import BVHTree


def getof(rig, typ):
    return next(
        x for x in rig.children if x.type == "MESH" and x.name.split(" / ")[-1].split(".")[0] in typ
    )


def unique(o):
    if o.data.users > 1:
        o.data = o.data.copy()


def band(z):
    return "裁边A" if z else "裁边B"


def trim(o, local, z, upper):
    mesh = o.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    plane = V((0, -0.21, 1))
    O = V((0, 0, z))
    nm = local.to_3x3().transposed() @ plane
    bmesh.ops.bisect_plane(
        bm,
        geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
        dist=0.000004,
        plane_co=local.inverted() @ O,
        plane_no=nm,
    )

    def test(v):
        p = local @ v.co
        d = plane.dot(p - O)
        return d < -0.000008 if upper else d > 0.000008 and abs(p.x) < 0.167 and -0.21 < p.y < 0.205

    bmesh.ops.delete(bm, geom=[v for v in bm.verts if test(v)], context="VERTS")
    # Merge extremely short segments introduced at a vertex by a plane.
    close = [v for v in bm.verts if abs(plane.dot((local @ v.co) - O)) < 0.000016]
    bmesh.ops.remove_doubles(bm, verts=close, dist=0.00019)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    p = xform(coords(o), local)
    h = p[:, 2] - 0.21 * p[:, 1]
    ids = np.where((np.abs(h - z) < 0.000032) & (np.abs(p[:, 0]) < 0.123))[0]
    o.vertex_groups.new(name=band(upper)).add(ids.tolist(), 1.0, "REPLACE")
    att(o, "颈部过渡", np.stack((smooth((0.034 - np.abs(h - z)) / 0.033), h, h), 1))
    log("rim", o.name, len(ids), len(mesh.vertices))
    return ids


def fade(g, c):
    f = g.xyz(g.attr("颈部过渡"))[0]
    g.set(Base_Color=g.mix(f, g.inp(), c))


def bridge(o, rig, matindex):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    deform = bm.verts.layers.deform.verify()
    ring = []
    for tag in [band(False), band(True)]:
        n = o.vertex_groups[tag].index
        vs = [v for v in bm.verts if v[deform].get(n, 0) > 0.9 and v.is_boundary]
        # The boundary order, rather than the sample order, preserves the topology.
        nodes = set(vs)

        def neighbors(v):
            return [
                e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in nodes
            ]

        assert len(vs) > 20 and all(len(neighbors(v)) == 2 for v in vs), (
            tag,
            len(vs),
            [len(neighbors(v)) for v in vs][:66],
        )
        seq = [vs[0], neighbors(vs[0])[0]]
        while True:
            nxt = next(q for q in neighbors(seq[-1]) if q != seq[-2])
            if nxt == seq[0]:
                break
            seq.append(nxt)
            assert len(seq) <= len(vs)
        assert len(seq) == len(vs), (tag, len(vs), len(seq))
        pts = np.array([v.co for v in seq])
        cen = (pts.max(0) + pts.min(0)) * 0.5
        angles = np.arctan2(pts[:, 1] - cen[1], pts[:, 0] - cen[0])
        if np.unwrap(angles)[-1] < angles[0]:
            seq.reverse()
            angles = angles[::-1]
        j = int(np.argmin(angles))
        seq = seq[j:] + seq[:j]
        angles = np.unwrap(np.roll(angles, -j))
        ring.append((seq, angles, cen))
    low, la, lc = ring[0]
    high, ha, hc = ring[1]

    # A zipper triangulation between two loops with different tessellations.
    def patch(l, al, h, ah):
        i = j = 0
        n = len(l)
        m = len(h)
        while i < n or j < m:
            t = al[(i + 1) % n] + (2 * pi if i + 1 >= n else 0) if i < n else 1000.0
            q = ah[(j + 1) % m] + (2 * pi if j + 1 >= m else 0) if j < m else 1000.0
            if abs(t - q) < 0.051:
                vs = [l[i % n], l[(i + 1) % n], h[(j + 1) % m], h[j % m]]
                i += 1
                j += 1
            elif t < q:
                vs = [l[i % n], l[(i + 1) % n], h[j % m]]
                i += 1
            else:
                vs = [l[i % n], h[(j + 1) % m], h[j % m]]
                j += 1
            f = bm.faces.new(vs)
            f.material_index = matindex
            f.smooth = True

    def ring2(q):
        verts = []
        angles = np.linspace(-pi, pi, 36, endpoint=False) + 0.047

        def sample(vs, a, t):
            y = np.array([v.co for v in vs])
            return V([float(np.interp(t, a, y[:, i], period=2 * pi)) for i in range(3)])

        for a in angles:
            v = sample(low, la, a).lerp(sample(high, ha, a), q)
            v.x += (1 if v.x < 0 else -1) * 0.0019 * sin(q * pi) * abs(cos(a))
            vertex = bm.verts.new(v)
            # Interpolate every existing morph on the connector, including the neutral shape.
            for shapekey in bm.verts.layers.shape.values():
                vertex[shapekey] = v
            near = low[int(np.argmin(np.abs(np.angle(np.exp(1j * (a - la))))))]
            hd = rig.data.bones["head"].name
            index = o.vertex_groups[hd].index
            for name, w in near[deform].items():
                if not o.vertex_groups[name].name.startswith("裁边"):
                    vertex[deform][name] = (1.0 - q) * w
            vertex[deform][index] = q + vertex[deform].get(index, 0)
            verts.append(vertex)
        return verts, angles

    # Intermediate rings keep the neck rounded even during a head turn.
    v1, t1 = ring2(0.32)
    v2, t2 = ring2(0.71)
    patch(low, la, v1, t1)
    patch(v1, t1, v2, t2)
    patch(v2, t2, high, ha)
    assert all(v.is_manifold for v in low + high + v1 + v2), "unwelded neckline"
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    o["joined_neck"] = True
    for t in [band(True), band(False)]:
        o.vertex_groups.remove(o.vertex_groups[t])


def cloth_detail(o):
    unique(o)
    for i, m in enumerate(list(o.data.materials)):
        if not m or not m.node_tree or not any(n.type == "BSDF_PRINCIPLED" for n in m.node_tree.nodes):
            continue
        m = m.copy()
        o.data.materials[i] = m
        g = Graph(m)
        if "rest_xyz" not in o.data.attributes:
            att(o, "rest_xyz", coords(o))
        t = g.attr("rest_xyz")
        c = g.inp()
        if isinstance(c, bpy.types.NodeSocket):
            n = g.noise(t, 1053, 3, 0.668)
            g.set(Base_Color=g.dye(c, g.range(n, 0.28, 0.66, 0.818, 1.074)), Sheen_Weight=0.145)
            g.bump(n, 0.37, 0.00032)
            g.layout()


def hands(o, a, role, tone):
    m = o.active_material.copy()
    o.data.materials[0] = m
    g = Graph(m)
    p = coords(o)
    att(o, "Mesure", p)
    t = g.attr("Mesure")
    joint = np.zeros(len(p))
    tip = np.zeros(len(p))
    for b in a.data.bones:
        if not b.name.startswith("finger"):
            continue
        joint = np.maximum(joint, bell(np.linalg.norm(p - b.head_local, axis=-1) / 0.015))
        if "-3" in b.name:
            tip = np.maximum(tip, bell(np.linalg.norm(p - b.tail_local, axis=-1) / 0.011))
    att(o, "外周血色", np.stack([joint, tip, tip], 1))
    j, v, _ = g.xyz(g.attr("外周血色"))
    c = g.inp()
    c = g.dye(c, (1.074, 0.755, 0.705), j)
    c = g.dye(c, (1.135, 0.719, 0.693), v)
    warm = (0.998, 1.241, 1.357) if role.male else (1.077, 1.164, 1.226)
    c = g.dye(c, tuple(np.array(role.skin) * np.array(warm)))
    skin = g.noise(t, 1176, 4, 0.61)
    c = g.dye(c, g.range(g.noise(t, 176, 3, 0.69), 0.224, 0.782, 0.915, 1.064))
    g.bump(skin, 0.25, 0.000165)
    import finger

    c, rough = finger.finish(o, a, role, g, c)
    if role.code == "F05" and role.shot == 12:
        # The extension under the open cuff has no reliable UV. Fade to wrist tone.
        mask = np.zeros(len(p))
        for sd in "LR":
            bm = a.data.bones["fore." + sd]
            pw = p - np.array(bm.tail_local)
            along = pw @ np.array((bm.head_local - bm.tail_local).normalized())
            mask = np.maximum(
                mask,
                smooth((along + 0.007) / 0.014) * smooth((0.116 - np.linalg.norm(pw, axis=1)) / 0.03),
            )
        att(o, "袖底肤色", np.stack((mask, mask, mask), 1))
        raw = g.xyz(g.attr("袖底肤色"))[0]
        c = g.mix(raw, c, g.dye(tone, g.range(g.noise(t, 184, 4), 0.166, 0.814, 0.96, 1.035)))
        g.bump(skin, 0.24, 0.000163, False)
    g.set(Base_Color=c, Subsurface_Weight=0.201, Subsurface_Scale=0.00192, Roughness=rough)
    fade(g, tone)
    g.layout()


def join_head(a, head, body, role, offset):
    r = R(a)
    T = r @ offset
    unique(body)
    # Clip at closed rings below the mandible and above the shirt cutout.
    trim(body, r.inverted(), -0.110 if role.male else -0.108, False)
    trim(head, M.Identity(4), -0.081 if role.male else -0.068, True)
    skin = tuple(
        np.array((0.504, 0.36, 0.291) if role.male else (0.672, 0.45, 0.358)) * np.array(role.skin)
    )
    g = Graph(head.active_material)
    fade(g, skin)
    g.layout()
    hands(body, a, role, skin)
    log("UV", head.data.uv_layers.active.name, body.data.uv_layers.active.name)
    head.data.uv_layers.active.name = body.data.uv_layers.active.name
    head.data.transform(T, shape_keys=True)
    head.vertex_groups.new(name="head").add(list(range(len(head.data.vertices))), 1.0, "REPLACE")
    head.parent = a
    head.parent_type = "OBJECT"
    head.matrix_parent_inverse = M.Identity(4)
    head.matrix_basis = M.Identity(4)
    view()
    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    body.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.select_set(False)
    mat = basic(role.code + " · 颈部", skin, 0.46)
    g = Graph(mat)
    g.set(Subsurface_Weight=0.22, Subsurface_Scale=0.00185)
    index = len(body.data.materials)
    body.data.materials.append(mat)
    bridge(body, a, index)
    if role.shot == 45:
        # The base of the neck would otherwise break through at the left collar corner.
        p = coords(body)
        x, y, z = p.T
        f = np.exp(
            -(((x - 0.0475) / 0.019) ** 2) - ((y - 0.003) / 0.023) ** 2 - ((z - 1.426) / 0.021) ** 2
        )
        delta = f[:, None] * np.array([-0.007, 0.00065, -0.0011])
        setcoords(body, p + delta)
        for k in body.data.shape_keys.key_blocks:
            pts = np.zeros_like(p)
            k.data.foreach_get("co", pts.ravel())
            k.data.foreach_set("co", (pts + delta).astype("f").ravel())
    for m in body.modifiers:
        if m.type == "SUBSURF":
            m.render_levels = 2
            m.levels = 1
    body["p2_role"] = role.code
    return body
