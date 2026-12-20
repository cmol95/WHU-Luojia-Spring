"""Fit clothing, props, a joined neck and a moving head to one existing performance."""

from seam import *
from roles import *
import male, actors, grooms, kit, mats


def spec_for(c):
    m = actors.member
    Q = lambda i, **kw: replace(m(i), fingers=True, glasses=False, **kw)
    return {
        "F01": Q(0, name="汀", stature=1.674, jacket="f4e3c8", pack="517174"),
        "F02": Q(10, name="雨", jacket="99baba"),
        "F03": Q(2, jacket="dcb87e", pack="445151", name="寻桌"),
        "F04": Q(0, pack="", name="歇一会儿", jacket="576c73"),
        "F05": Q(
            12,
            name="楠",
            haircut="ponytail01",
            tint="1c1412",
            pack="585342",
            jacket="aac3c1",
            style=0.94,
        ),
        "F06": Q(0),
        "F07": Q(2, pack="", clubshirt=True),
        "M01": Q(1),
        "M02": Q(
            1, name="斌", stature=1.854, jacket="142538", style=0.92, pack="2a2924", haircut="short04"
        ),
        "M03": Q(11),
        "M04": Q(4),
        "M05": Q(
            3,
            name="江帆",
            jacket="29697c",
            bottom="292c40",
            uniform="male_casualsuit02",
            shoe="shoes06",
            style=1.0,
            sports=3,
            pack="",
            width=1.039,
        ),
    }[c]


def drop_old(a):
    for o in list(a.children):
        nm = o.name.split(" / ")[-1].split(".")[0]
        if nm.startswith(
            (
                "high-poly",
                "low-poly",
                "eyebrow",
                "eyelash",
                "teeth",
                "braid",
                "pony",
                "short",
                "bob",
                "long",
            )
        ) or o.name.startswith(
            ("鬓角", "眼镜", "晨光 / 碎发", "发丝 /", "逆光 / 收拢发丝", "逆光 / 耳际和后颈的碎发")
        ):
            bpy.data.objects.remove(o, do_unlink=True)


def gravity(o, a, extra, role, start, end):
    from mathutils import Quaternion as Q

    # Anchor the origin at the elastic. Damp the tilt of the hair relative to world gravity.
    xyz = coords(o)
    n = o["strand_count"]
    pivot = V(xyz.reshape(n, -1, 3)[:, 0, :].mean(0))
    setcoords(o, xyz - np.array(pivot))
    base = extra @ M.Translation(pivot)
    o.rotation_mode = "QUATERNION"
    s = scene()
    f0 = s.frame_current
    ts = list(range(start, end + 1, 4))
    if ts[-1] != end:
        ts.append(end)
    prev = None
    state = None
    zero = Q((1.0, 0.0, 0.0, 0.0))
    for f in ts:
        s.frame_set(f)
        orient = (H(a) @ extra).to_quaternion()
        up = orient.inverted() @ V((0, 0, 1))
        q = V((0, 0, 1)).rotation_difference(up)
        q = zero.slerp(q, min(0.8, 0.519 / max(0.0001, q.angle)))
        if state is not None:
            q = state.slerp(q, 0.52)
        state = q.copy()
        # Small residual swing; the bulk of the movement is driven by the recorded head motion.
        sway = rot(
            1.44 * sin((f + role.seed) * 0.241),
            1.76 * sin((f + role.seed) * 0.187),
            0.38 * sin(0.15 * f),
        )
        if role.style == "tail":
            sway = rot(5.36, 0, 0) @ sway
        bind(o, a, base @ q.to_matrix().to_4x4() @ sway)
        if prev is not None:
            o.rotation_quaternion.make_compatible(prev)
        o.keyframe_insert("rotation_quaternion", frame=f)
        prev = o.rotation_quaternion.copy()
    s.frame_set(f0)


def apply(a, role, coll, offset=None, studio=False):
    s = scene()
    view()
    if studio:
        role = replace(role, shot=0)
    spec = spec_for(role.code)
    c = role.code
    if not studio and a.name.startswith("磊 · 1 / ") and c == "M02":
        # Retain the seated extra's existing garment cut, shoe topology and measurements.
        original = actors.member("磊")
        spec = replace(spec, stature=original.stature, shoe=original.shoe, bias=original.bias)
    if not studio and role.shot == 12 and c == "F05":
        import grips

        grips.handset(a)
    if not studio and role.shot == 25 and c in ("M02", "M03", "M04"):
        import grips

        grips.table(a, c)
    drop_old(a)
    skin = getof(a, ["male", "female"])
    import wardrobe

    shirt = getof(a, [spec.uniform])
    wardrobe.tailor(shirt, role, spec)
    import jersey

    jersey.contour(a, shirt, role)
    import saddle

    saddle.fit(a, shirt, role)
    saddle.handle(a, spec, role, coll)
    unique(skin)
    wardrobe.extend_cuffs(skin, a)
    import styling, timepiece

    timepiece.fit(a, skin, role, coll)
    styling.shoes(a, spec, role)
    if spec.uniform == "male_casualsuit01" or c == "M05":
        wardrobe.cuffs(a, role, spec, coll)
    if spec.uniform in ["male_casualsuit01", "male_casualsuit05"]:
        wardrobe.undershirt(a, role, spec, coll)
    extra = offset or M.Identity(4)
    group = male.head_male(role, coll, "mh") if role.male else import_head(role, coll)
    grooms.comb(group, role, coll)
    if role.glasses:
        import glasses

        glasses.fit(group, role, coll)
    for k, obj in group.items():
        if k == "Std_Skin_Head":
            continue
        bind(obj, a, extra)
        if k == "马尾":
            gravity(obj, a, extra, role, s.frame_start, s.frame_end)
        if obj.type == "MESH" and obj.data.shape_keys:
            attach_keys(obj, s.frame_start, s.frame_end, role)
        obj["p2_role"] = c
    if not studio:
        import performance

        performance.petal(a, role, extra, group)
    skin = join_head(a, group["Std_Skin_Head"], skin, role, extra)
    if skin.data.shape_keys:
        attach_keys(skin, s.frame_start, s.frame_end, role)
    a["p2_role"] = c
    a["p2_fitting"] = "人物 · " + role.title
    s.frame_set(s.frame_current)
    view()
    log(
        "fit",
        c,
        a.name,
        len(skin.data.vertices),
        [k.name for k in skin.data.shape_keys.key_blocks] if skin.data.shape_keys else [],
    )
    return skin
