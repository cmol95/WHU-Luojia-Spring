"""Male anatomy on the production MakeHuman topology, with independent facial proportions."""

from shading import *
import proxy, actors


def pic(g, path, linear=False):
    n = g.n("TexImage")
    n.image = bpy.data.images.load(str(path), check_existing=True)
    if linear:
        n.image.colorspace_settings.name = "Non-Color"
    if not n.image.packed_file:
        n.image.pack()
    return n.outputs[0]


def male_material(o, actor, mode):
    n = actor.code
    mat = basic(n + " · 皮肤", (0.68, 0.452, 0.316), 0.46)
    o.data.materials[0] = mat
    g = Graph(mat)
    p = coords(o)
    t = g.attr()
    att(o, "surface", p)
    x, y, z = (p * 1000).T
    u = np.abs(x)
    front = smooth((-y - 9) / 43)
    socket = bell((u - 32) / 20) * bell((z - 36) / 12) * front
    lip = bell((z + 31) / 11) * bell(u / 28) * front
    beard = smooth((-z - 6) / 29) * smooth((66 - u) / 21) * smooth((-y + 13) / 67) * (1 - lip)
    glow = smooth((-y - 30) / 30) * bell((z - 1) / 18) * (bell((u - 42) / 24) + bell(u / 13) * 0.49)
    att(o, "climate", np.stack([beard, glow, socket], 1))
    beard, glow, shadow = g.xyz(g.attr("climate"))
    assert mode == "mh"
    src = ROOT / "assets/figure/system/skins/young_asian_male/young_lightskinned_male_diffuse3.png"
    c = pic(g, src)
    c = g.dye(c, tuple(a * b for a, b in zip(actor.skin, (0.82, 0.784, 0.74))))
    hue = g.n("HueSaturation")
    g.put(hue.inputs["Color"], c)
    hue.inputs["Saturation"].default_value = 0.77
    c = hue.outputs[0]
    warm = np.exp(-(((z + 34) / 7.3) ** 2) - (u / 21) ** 2) * front
    crease = bell((z - 26 - (u - 31) ** 2 * 0.019) / 3.8) * bell((u - 32) / 15) * front
    nose_shadow = bell((z + 14) / 7) * bell(u / 19) * front
    att(o, "vascular", np.stack([warm, crease, nose_shadow], 1))
    mouth, trough, nares = g.xyz(g.attr("vascular"))
    c = g.dye(c, (1.064, 0.811, 0.802), mouth)
    c = g.dye(c, (0.926, 0.854, 0.808), trough)
    c = g.dye(c, (0.994, 0.798, 0.766), nares)
    c = g.dye(c, (0.65, 0.72, 0.754), g.mul(beard, 0.33))
    c = g.dye(c, (0.86, 0.714, 0.656), g.mul(shadow, 0.57))
    mid = g.noise(t, 128, 5, 0.68)
    coarse = g.noise(t, 37, 3, 0.61)
    micro = g.noise(t, 1230, 4, 0.66)
    tone = g.ramp(
        mid, [(0.2, (0.59, 0.412, 0.341)), (0.49, (1, 0.979, 0.964)), (0.8, (1.12, 1.13, 1.08))]
    )
    c = g.dye(c, tone, 0.32)
    c = g.dye(c, (1.11, 0.79, 0.74), g.mul(glow, g.add(0.18, g.mul(coarse, 0.53))))
    c = g.dye(c, (0.39, 0.17, 0.111), g.mul(g.range(g.noise(t, 414, 2, 0.64), 0.64, 0.74), 0.206))
    c = g.dye(c, (0.28, 0.26, 0.25), g.mul(beard, g.mul(0.52, g.range(micro, 0.55, 0.669))))
    from relief import relief

    c, r = relief(o, g, actor, c, g.range(coarse, 0.16, 0.82, 0.348, 0.556))
    # Texture space is attached to the skin. Small colour changes roll with the cheeks and lids.
    aa, bb, cc = g.xyz(t)
    au = g.math("ABSOLUTE", aa)

    def band(x, a, b, margin):
        return g.mul(g.range(x, a - margin, a), g.range(x, b + margin, b))

    def infront(dx):
        return g.mul(dx, g.range(bb, -0.052, -0.077))

    depth = g.add(cc, g.mul(au, -0.107))
    holes = g.mul(band(au, 0.006, 0.011, 0.005), band(depth, -0.01045, -0.00973, 0.00281))
    holes = g.mul(holes, g.range(bb, -0.109, -0.098))
    c = g.dye(c, (0.505, 0.359, 0.32), infront(holes))
    d = g.add(cc, g.mul(au, -0.081))
    ridges = g.mul(band(au, 0.022, 0.042, 0.009), band(d, 0.0397, 0.04, 0.0023))
    inner = g.mul(band(au, 0.017, 0.043, 0.007), band(d, 0.0316, 0.0326, 0.0038))
    c = g.dye(c, (0.815, 0.671, 0.607), infront(ridges))
    c = g.dye(c, (1.004, 0.837, 0.784), infront(inner))
    cleft = g.mul(band(cc, -0.034, -0.031, 0.008), band(au, 0.014, 0.021, 0.006))
    c = g.dye(c, (0.914, 0.808, 0.746), infront(cleft))
    c = g.dye(c, (0.438, 0.347, 0.28), g.mul(g.range(g.noise(t, 217, 3, 0.73), 0.704, 0.759), 0.174))
    c = g.dye(c, g.range(g.noise(t, 321, 4, 0.667), 0.194, 0.77, 0.909, 1.069))
    import planes

    c = planes.pigment(g, actor, c, o, p)
    g.set(
        Base_Color=g.cavity(c, 0.009, 0.538),
        Specular_IOR_Level=0.266,
        Roughness=g.range(r, 0.34, 0.62, 0.383, 0.636),
        Subsurface_Weight=0.157,
        Subsurface_Scale=0.00123,
    )
    g.bump(micro, 0.352, 0.000192)
    g.layout()


def scale_male(v, role):
    w, d, h, jaw, chin, nw, nd, gap, cant, lip, cheek, mouth = role.shape
    x, y, z = (v * 1000).T
    u = np.abs(x)
    sg = np.tanh(x / 13)
    front = smooth((-y + 13) / 61)
    lower = smooth((-z - 5) / 58)
    bone = bell((z + 45) / 36) * smooth((u - 6) / 41) * smooth((78 - u) / 20) * smooth((36 - y) / 48)
    malar = bell((u - 46) / 22) * bell((z - 5) / 22) * front
    cheekpad = bell((u - 41) / 20) * bell((z + 9) / 29) * front
    mouthzone = front * bell((z + 32) / 12) * bell(u / 34)
    nose = bell(u / 16) * bell((z + 2) / 13) * front
    bridge = bell(u / 10) * bell((z - 14) / 28) * front
    eye = front * bell((z - 36) / 23) * bell((u - 31) / 28)
    orbit = front * bell((z - 53) / 13) * bell((u - 31) / 27)
    jawfront = smooth((-y - 9) / 49) * lower
    dx = sg * (
        (jaw - 7.75) * (0.86 * bone + 0.37 * jawfront * bell((u - 23) / 18)) + cheek * 0.64 * cheekpad
    )
    dx += sg * front * gap * bell((z - 32) / 31) * bell((u - 29) / 30)
    dx += sg * (nw - 2.6) * bell((u - 12) / 9) * bell((z + 4) / 12) * front
    dx += (mouth - 1.4) * front * bell((z + 31) / 16) * bell((u - 21) / 16) * sg
    dy = (
        -(nd - 1.15) * (0.9 * nose + 0.61 * bridge)
        - 1.5 * orbit
        - 1.6 * jawfront
        - 1.8 * malar
        + 0.77 * eye
    )
    dy -= cheek * cheekpad + (lip + 0.16) * 4.3 * mouthzone
    dz = -(chin - 9.7) * jawfront - 0.74 * orbit + (lip + 0.18) * mouthzone * (z + 31)
    dz += (
        cant * (u - 27) / 13 * eye + role.smile * 9 * bell((u - 25) / 14) * bell((z + 32) / 16) * front
    )
    phase = (role.seed % 51) / 51 * 2 * pi
    dx += front * (
        0.72 * nose * sin(phase)
        + 0.6 * mouthzone * cos(phase)
        + 0.37 * bell((z + 53) / 22) * cos(phase)
    )
    dz += front * (0.8 * mouthzone + 0.48 * eye) * sg * cos(phase)
    # Shape the vermilion and the labiomental fold. Project the bridge and restore the tear trough.
    upper = smooth((-y - 30) / 32)
    mouthband = bell((z + 38) / 17) * upper * bell(u / 33)
    dx += x * 0.19 * mouthband
    dz += mouthband * (1.15 + 0.043 * (z + 38)) + 0.99 * sg * cos(phase) * mouthzone
    dy += mouthband * (1.24 - 0.28 * bell((z + 36) / 8)) + 1.68 * upper * bell((z + 54) / 6) * bell(
        u / 19
    )
    dy += 1.35 * upper * bell((u - 22 + (0.45 * (z + 20))) / 5) * bell((z + 24) / 19)
    dy -= 1.14 * bridge + 0.79 * orbit + 2.2 * nose + 0.78 * malar
    dx += sg * 0.95 * eye + (u - 32.0) * sg * 0.142 * eye
    dz += (z - 37) * eye * 0.095 + 0.1 * eye
    dy += (
        0.25 * eye
        + 0.43 * upper * bell((z - 27 - (u - 31) * 0.06) / 3.4) * bell((u - 31) / 16)
        - 0.53 * upper * bell((z - 31) / 3.7) * bell((u - 31) / 16)
    )
    dy += 2.9 * bell((u - 46) / 13) * bell((z + 19) / 28) * upper
    dz += chin * 0.42 * jawfront
    # Per-role profile, eye angle, cheek width and facial length.
    s1, s2, s3, s4, s5, s6 = {
        "M01": (1.7, 1.92, 0.45, 0.78, -1.5, 1.6),
        "M02": (-2.4, -3.0, 2.3, -1.42, 2.0, -0.75),
        "M03": (-0.88, 2.44, 0.81, 0.01, -1.45, 1.4),
        "M04": (-1.81, -2.65, 1.51, 0.65, -0.15, -1.0),
        "M05": (2.5, 0.17, -1.7, -1.36, -1.7, 0.44),
    }[role.code]
    dy += s1 * (0.74 * jawfront + orbit * 0.72 - 1.22 * bridge) + s5 * 0.46 * malar
    dz -= s2 * mouthband - 0.71 * s4 * (u - 31) / 15 * eye
    dx += sg * (s3 * cheekpad + 0.74 * s5 * bell((u - 15) / 9) * bell((z + 3) / 14) * front)
    dy += 0.37 * mouthzone + 0.62 * mouthband
    dz += s6 * bell((z + 40) / 22) * bell((u - 24) / 11) * front
    dy += s3 * bell((z + 21) / 12) * bell((u - 47) / 19) * front
    dz += s4 * 0.53 * eye * bell((u - 34) / 15)
    dz -= role.squint * 1.2 * eye * (z - 37) / 6
    # A shallow arch to the lower lid and a crease just above the top lid.
    eyelid_area = bell((u - 30) / 13) * front
    dz -= 0.83 * eyelid_area * bell((z - 33) / 3.65)
    dz += 0.39 * eyelid_area * bell((z - 40) / 4.55)
    dz += 0.364 * eye * (u - 32) / 17.0
    dy += (
        0.78 * bell((z - 43 - 0.094 * (u - 30)) / 1.904) * eyelid_area
        - 0.64 * bell((z - 41) / 2.0) * eyelid_area
    )
    dy -= 0.517 * bell((z - 30) / 3.12) * eyelid_area
    # Restore the round area around the lip corner. Shape the philtrum and alar crease.
    hook = bell((u - 21.5) / 8.4) * bell((z + 33) / 11.6) * front
    bend = {"M01": 0.88, "M02": 2.58, "M03": 1.5, "M04": 1.68, "M05": 1.37}[role.code]
    dz += bend * hook * (1 + 0.31 * sg * sin(phase))
    dz += 0.83 * bell((u - 7) / 4.7) * bell((z + 30) / 7.65) * front
    dy += 0.94 * bell(u / 3.74) * bell((z + 22) / 6.87) * front
    dy -= 0.45 * bell((u - 5.25) / 3.44) * bell((z + 20) / 7.44) * front
    dy += 0.71 * hook + 0.95 * bell((u - 16) / 3.5) * bell((z + 5) / 9.8) * front
    dx -= 0.501 * sg * hook
    dz += 0.565 * bell((u - 8) / 4.69) * bell((z + 8) / 3.33) * front
    import planes

    shape = planes.face(x, y, z, role)
    dx += shape[0]
    dy += shape[1]
    dz += shape[2]
    # Align skull to the production neck. Retain the natural profile around the ear.
    return 0.001 * np.stack(
        [
            x * (w - 0.083) + dx,
            (y - 9.8 - (1 - front) * 4.6 - 21 * smooth((y - 8) / 134)) * (d - 0.049) + dy,
            (z - 37) * (h - 0.105) + 37 + dz,
        ],
        -1,
    )


def male_keys(o, role, v, p, nm):
    if nm == "teeth_base":
        return
    x, y, z = (v * 1000).T
    u = np.abs(x)
    upper = smooth((-y - 35) / 34)
    eyelid = p.copy()
    smile = p.copy()
    brow = p.copy()
    mouth = p.copy()
    # The eyelid margin rolls over the cornea, with a shallow arc on closure.
    if nm == "high-poly":
        eyelid[:, 1] += 0.00365
    else:
        q = (u - 32.8) / 14.3
        dist = z - 37
        amount = smooth((1.274 - np.abs(q)) / 0.479) * smooth((-y - 58) / 9)
        target = -2.54 + q * 0.81 + 1.46 * q * q
        if nm == "male":
            diff = dist - (-0.32 + 1.12 * q)
            amount *= smooth((16.0 - abs(dist)) / 10.0)
            seam = target + 0.128 * diff - 0.667 * np.sign(diff)
            eyelid[:, 2] += 0.001 * amount * (seam - dist)
            eyelid[:, 1] += 0.001 * amount * amount * np.where(diff > 0.0, -0.15, -1.329)
        else:
            eyelid[:, 2] += 0.001 * amount * (target + 0.098 * dist - dist)
            eyelid[:, 1] -= 0.00093 * amount
        lip = bell((u - 20) / 13) * bell((z + 39) / 17) * upper
        sml = bell((u - 42) / 19) * bell((z - 6) / 23) * upper
        smile[:, 2] += 0.00348 * lip + 0.00105 * sml
        smile[:, 1] -= 0.00086 * sml - 0.0017 * lip
        smile[:, 0] += 0.0018 * lip * np.tanh(x / 14)
        brow[:, 2] += 0.00208 * bell((u - 31) / 27) * bell((z - 52) / 11) * upper
        mouth[:, 2] += 0.00142 * bell((z + 46) / 8) * bell(u / 25) * upper
    motion(o, ("Basis", p))
    for lab, x in [("眨眼", eyelid), ("眉梢", brow), ("嘴角", smile), ("唇线", mouth)]:
        k = motion(o, (lab, x))
        k.value = 0
        if lab != "眨眼":
            k.slider_min = -0.52


def head_male(role, coll, mode="mh"):
    male, parts, labels = proxy.prepare(
        "male",
        ["male_casualsuit05"],
        "shoes06",
        "",
        "eyebrow001",
        "eyelashes01",
        1.78,
        (0.11, 0.02, 0.12),
        True,
    )
    v = parts["high-poly"][0]
    c = (v.max(0) + v.min(0)) * 0.5
    center = c - np.array([0, -0.064, 0.037])
    group = {}
    for nm, part in [
        ("male", "Std_Skin_Head"),
        ("eyelashes01", "Std_Eyelash"),
        ("high-poly", "Std_Eye_R"),
        ("high-poly", "Std_Eye_L"),
        ("teeth_base", "Teeth"),
    ]:
        v, fc, u, w = parts[nm]
        v = v - center
        if nm == "male":
            v, fc, u, w = proxy.restrict((v, fc, u, w), (v[:, 2] > -0.14) & (np.abs(v[:, 0]) < 0.119))
        if nm == "high-poly":
            v, fc, u, w = proxy.restrict(
                (v, fc, u, w), v[:, 0] * (1 if part.endswith("_L") else -1) > 0
            )
        p = scale_male(v, role)
        if nm == "eyelashes01":
            mat = actors.human_mat(actors.CAST[1], "eyelashes01", 0).copy()
            g = Graph(mat)
            g.set(Alpha=g.mul(0.47, g.inp("Alpha")))
        else:
            mat = basic("底色", (0.25, 0.181, 0.12) if nm == "teeth_base" else (0.32, 0.2, 0.1))
        me = actors.solid_loops(role.code + nm, p, fc, u, mat)
        ob = bpy.data.objects.new(role.code + " · " + part, me)
        ob["part"] = part
        coll.objects.link(ob)
        group[part] = ob
        su = ob.modifiers.new("轮廓", "SUBSURF")
        su.render_levels = 2
        su.levels = 1
        if nm == "male":
            male_material(ob, role, mode)
        if nm == "high-poly":
            eye(ob, role, adapt=False)
        male_keys(ob, role, v, p, nm)
    return group
