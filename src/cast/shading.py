from common import *
from sculpt import *


class Graph:
    def __init__(self, m):
        self.mat = m
        self.nt = m.node_tree
        self.bs = next(n for n in self.nt.nodes if n.type == "BSDF_PRINCIPLED")
        self.sockets = {}

    def n(self, name, **kw):
        n = self.nt.nodes.new("ShaderNode" + name)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def put(self, i, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, i)
        else:
            for l in list(i.links):
                self.nt.links.remove(l)
            if i.type == "RGBA":
                i.default_value = tuple(v) + (1,) if isinstance(v, (tuple, list)) else (v, v, v, 1)
            elif i.type == "VECTOR":
                i.default_value = tuple(v) if isinstance(v, (tuple, list)) else (v, v, v)
            else:
                i.default_value = v

    def inputs(self, n, *args):
        for i, v in enumerate(args):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def set(self, **kw):
        for k, v in kw.items():
            self.put(self.bs.inputs[k.replace("_", " ")], v)

    def inp(self, k=0):
        j = self.bs.inputs[k]
        return j.links[0].from_socket if j.links else j.default_value

    def math(self, op, a, b=None):
        return self.inputs(self.n("Math", operation=op), a, b)

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def add(self, a, b):
        return self.math("ADD", a, b)

    def vec(self, op, a, b=None):
        return self.inputs(self.n("VectorMath", operation=op), a, b)

    def mix(self, f, a, b, op="MIX"):
        return self.inputs(self.n("MixRGB", blend_type=op), f, a, b)

    def dye(self, c, color, f=1):
        return self.mix(f, c, color, "MULTIPLY")

    def xyz(self, a):
        n = self.n("SeparateXYZ")
        self.put(n.inputs[0], a)
        return list(n.outputs)[:3]

    def attr(self, k="surface", prop="Vector"):
        return self.n("Attribute", attribute_name=k).outputs[prop]

    def ramp(self, a, pairs, interp="EASE"):
        n = self.n("ValToRGB")
        self.put(n.inputs[0], a)
        ra = n.color_ramp
        ra.interpolation = interp
        for i, (u, v) in enumerate(pairs):
            e = ra.elements[0] if i == 0 else ra.elements[1] if i == 1 else ra.elements.new(u)
            e.position = u
            e.color = tuple(v) + (1,) if isinstance(v, (list, tuple)) else (v, v, v, 1)
        return n.outputs[0]

    def range(self, v, a, b, c=0, d=1):
        n = self.n("MapRange")
        n.clamp = True
        n.interpolation_type = "SMOOTHSTEP"
        return self.inputs(n, v, a, b, c, d)

    def noise(self, v, scale, detail=3, rough=0.63):
        n = self.n("TexNoise")
        self.put(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        return n.outputs[0]

    def bump(self, v, strength, distance, connect=True):
        n = self.n("Bump")
        self.put(n.inputs["Strength"], strength)
        self.put(n.inputs["Distance"], distance)
        self.put(n.inputs["Height"], v)
        no = self.bs.inputs["Normal"]
        if connect and no.links:
            self.put(n.inputs["Normal"], no.links[0].from_socket)
        self.put(no, n.outputs[0])

    def cavity(self, c, d=0.009, v=0.31):
        ao = self.n("AmbientOcclusion", samples=6)
        self.put(ao.inputs["Distance"], d)
        return self.dye(c, ao.outputs[0], v)

    def layout(self):
        # Arrange upstream material nodes by distance to output.
        d = {}
        ns = self.nt.nodes

        def walk(node, k):
            if k <= d.get(node, -1) or k > 62:
                return
            d[node] = k
            for z in node.inputs:
                for l in z.links:
                    walk(l.from_node, k + 1)

        walk(next(n for n in ns if n.type == "OUTPUT_MATERIAL"), 0)
        y = {}
        for node, k in sorted(d.items(), key=lambda a: a[1]):
            node.location = (460 - 295 * k, y.get(k, 0))
            y[k] = y.get(k, 0) - max(292, 90 + len(node.inputs) * 22)


def att(o, n, p):
    m = o.data
    t = m.attributes.get(n) or m.attributes.new(n, "FLOAT_VECTOR", "POINT")
    t.data.foreach_set("vector", np.ascontiguousarray(p, dtype="f").ravel())


def skin(o, actor):
    g = Graph(o.active_material)
    t = g.attr()
    male = actor.male
    # The original glTF tint layer relies on an active color attribute. Material slots on
    # the joined body must not inherit another mesh's active vertex color.
    src = next(n for n in g.nt.nodes if n.type == "TEX_IMAGE" and "diffuse" in n.image.name)
    g.put(next(n for n in g.nt.nodes if n.type == "HUE_SAT").inputs["Color"], src.outputs[0])
    p = data()["face_base"]
    att(o, "surface", p)
    x, y, z = (p * 1000).T
    u = np.abs(x)
    front = smooth((-y - 17) / 43)
    shadow = bell((u - 32) / 21) * bell((z - 34) / 12) * front
    lid = smooth((z - 19) / 6) * smooth((53 - z) / 9) * smooth((65 - u) / 9) * front
    brow = (
        smooth((u - 6) / 7)
        * smooth((65 - u) / 12)
        * smooth((z - 39) / 9)
        * smooth((69 - z) / 12)
        * front
    )
    lip = bell((z + 28) / 11) * bell(u / 27) * front
    beard = smooth((-z - 6) / 28) * smooth((66 - u) / 21) * smooth((-y + 13) / 67) * (1 - lip)
    glow = smooth((-y - 30) / 30) * bell((z - 1) / 18) * (bell((u - 43) / 22) + bell(u / 13) * 0.52)
    att(o, "eyes_width", np.stack([lid, brow, lip], 1))
    att(o, "climate", np.stack([beard, glow, shadow], 1))
    liner, brow, lip = g.xyz(g.attr("eyes_width"))
    beard, glow, shadow = g.xyz(g.attr("climate"))
    c = g.inp()
    luma = g.inputs(g.n("RGBToBW"), c)
    # Deliberately suppress the baked cosmetic wing for front-facing portraits. Eyelashes stay modelled.
    eye_mask = g.mul(liner, g.range(luma, 0.005, 0.152, 1, 0))
    c = g.mix(
        g.mul(eye_mask, 0.96 if male else (0.26 if actor.code == "F01" else 0.779)),
        c,
        (0.354, 0.188, 0.121),
    )
    c = g.mix(
        g.mul(g.mul(brow, g.range(luma, 0.015, 0.29, 1, 0)), 0.77 if male else 0.46),
        c,
        (0.327, 0.179, 0.115),
    )
    c = g.mix(
        g.mul(lip, 0.555 if male else 0.165),
        c,
        (0.415, 0.165, 0.112) if male else (0.584, 0.207, 0.144),
    )
    # Soften the original eyeliner beyond the outer canthus.
    if actor.code != "F01":
        px, py, pz = g.xyz(t)
        ab = g.math("ABSOLUTE", px)
        spot = g.mul(
            g.mul(g.range(ab, 0.0395, 0.047), g.range(ab, 0.062, 0.054)),
            g.mul(g.range(pz, 0.025, 0.032), g.range(pz, 0.048, 0.041)),
        )
        spot = g.mul(spot, g.range(py, -0.038, -0.057))
        c = g.mix(g.mul(spot, g.range(luma, 0.027, 0.357, 1, 0.08)), c, (0.477, 0.269, 0.178))
    c = g.dye(c, actor.skin)
    if male:
        c = g.dye(c, (0.69, 0.721, 0.754), g.mul(beard, 0.37))
        c = g.dye(c, (0.82, 0.746, 0.7), g.mul(shadow, 0.52))
    mid = g.noise(t, 117, 5, 0.7)
    coarse = g.noise(t, 43, 3, 0.58)
    micro = g.noise(t, 1065, 4, 0.67)
    tone = g.ramp(
        mid, [(0.2, (0.59, 0.412, 0.341)), (0.49, (1, 0.979, 0.964)), (0.8, (1.12, 1.13, 1.08))]
    )
    c = g.dye(c, tone, 0.31 if male else 0.22)
    c = g.dye(c, (1.08, 0.81, 0.76), g.mul(glow, g.add(0.24, g.mul(coarse, 0.5))))
    # Sparse freckles/shadow in beard. Kept in undeformed metres, so noise follows skin.
    speck = g.range(g.noise(t, 398, 2, 0.67), 0.63, 0.724)
    c = g.dye(c, (0.41, 0.18, 0.103), g.mul(speck, (0.108 if actor.seed % 2 else 0.144)))
    if male:
        c = g.dye(c, (0.34, 0.39, 0.42), g.mul(beard, g.mul(0.395, g.range(micro, 0.54, 0.655))))
    rough = g.range(coarse, 0.174, 0.791, 0.36, 0.536)
    g.set(
        Base_Color=g.cavity(c),
        Specular_IOR_Level=0.295,
        Roughness=rough,
        Subsurface_Weight=0.201 if male else 0.23,
        Subsurface_Scale=0.00175,
    )
    g.bump(micro, 0.24 if male else 0.175, 0.00012)
    g.layout()


def eye(o, actor, adapt=True):
    name = o["part"]
    c = coords(o)
    ctr = (c.min(0) + c.max(0)) * 0.5
    s = 1 if ctr[0] > 0 else -1
    lift = 0.59 if actor.male else (4.4 if actor.code == "F01" else 2.46)
    T = rot(actor.gaze[0] * -1 + lift, 0, actor.gaze[1] - s * 0.85)
    q = xform(c - ctr, T.inverted())
    if actor.male:
        q[:, 0] -= s * 0.00132
    elif actor.code != "F01":
        q[:, 0] -= s * 0.00052
    att(o, "iris", q)
    if adapt:
        setcoords(o, uvwarp(c, actor, name))
    # A transparent outer shell. The inner layer receives the catchlight.
    if "Cornea" in name:
        g = Graph(o.active_material)
        g.set(Base_Color=(0.08, 0.06, 0.05), Roughness=0.063, Alpha=0.081, Specular_IOR_Level=0.64)
        return
    m = basic(actor.code + " · 虹膜", (0.12, 0.035, 0.012), 0.22)
    o.data.materials[0] = m
    g = Graph(m)
    t = g.attr("iris")
    x, y, z = g.xyz(t)
    u = g.mul(
        1 / ((0.00592 if actor.male else 0.00604) + 0.00011 * cos(actor.seed)),
        g.math("SQRT", g.add(g.mul(x, x), g.mul(z, z))),
    )
    # A narrow dark limbus, then the striated iris and the pupil.
    iris = g.ramp(
        u,
        [
            (0.28, (0.0015, 0.00075, 0.0005)),
            (0.39, (0.004, 0.002, 0.001)),
            (0.411, (0.073, 0.034, 0.011)),
            (0.613, (0.104, 0.047, 0.018)),
            (0.81, (0.061, 0.028, 0.011)),
            (1, (0.011, 0.005, 0.0035)),
        ],
    )
    vec = g.inputs(g.n("CombineXYZ"), x, z, 0)
    v = g.vec("NORMALIZE", vec)
    n = g.noise(g.vec("ADD", v, g.vec("MULTIPLY", t, (14.0, 14.0, 14.0))), 38, 3.5)
    iris = g.dye(iris, g.range(n, 0.2, 0.8, 0.12, 1.34))
    iris = g.dye(iris, (0.41 + 0.094 * cos(actor.seed), 0.42, 0.53))
    sclera = g.mix(g.range(u, 1.55, 2.52), (0.417, 0.388, 0.33), (0.393, 0.238, 0.162))
    sclera = g.dye(sclera, g.range(g.noise(t, 934, 3), 0.2, 0.82, 0.81, 1.12))
    # Natural occlusion from the upper lid and a warm tear corner.
    if actor.male:
        sclera = g.dye(sclera, (0.838, 0.82, 0.79))
        iris = g.dye(iris, (1.19, 1.109, 1.06))
    near = g.range(g.mul(x, -s), 0.006, 0.013)
    sclera = g.dye(sclera, (1.07, 0.582, 0.508), near)
    c = g.mix(g.range(u, 0.947, 1.061), iris, sclera)
    occl = g.range(z, -0.0017, 0.006)
    c = g.dye(c, (0.477, 0.426, 0.363), g.mul(0.82, occl))
    g.set(
        Base_Color=g.cavity(c, 0.008, 0.615),
        Specular_IOR_Level=0.393 if actor.male else 0.411,
        Roughness=0.172 if actor.male else 0.189,
        Subsurface_Weight=0.075,
        Subsurface_Scale=0.0008,
        Coat_Weight=0.144,
        Coat_Roughness=0.126,
    )
    g.layout()


def import_head(role, coll):
    b2 = role.style in ["bob", "page", "natural"]
    with bpy.data.libraries.load(str(D / "face.blend"), link=False) as (a, b):
        b.objects = [
            n
            for n in a.objects
            if n.startswith("Seed.Std_")
            or role.code == "F05"
            and "Seed.Hair_Transparency" in n
            or b2
            and (role.style == "bob" or not ("Wisps" in n or "Seed.Hair_Transparency" in n))
        ]
    group = {}
    for o in b.objects:
        coll.objects.link(o)
        k = o["part"]
        o.name = role.code + " · " + k
        if o.type == "MESH":
            for mat in o.data.materials:
                if mat:
                    mat.name = role.code + " · " + mat.name
        if k == "Std_Skin_Head":
            expression(o, role, "face")
            su = o.modifiers.new("皮肤细分", "SUBSURF")
            su.levels = 1
            su.render_levels = 2
            skin(o, role)
        elif k == "Std_Eyelash":
            expression(o, role, "lash")
            if role.code != "F01":
                g = Graph(o.active_material)
                g.set(Alpha=g.mul(g.inp("Alpha"), 0.84))
        elif k.startswith(("Std_Eye_", "Std_Cornea")):
            eye(o, role)
        else:
            setcoords(o, uvwarp(coords(o), role, k))
        if role.code == "F05" and k == "Hair_Transparency":
            g = Graph(o.active_material)
            g.set(Base_Color=g.dye(g.inp(), (0.39, 0.46, 0.506)))
        group[k] = o
    return group
