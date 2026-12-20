"""Refit an already opened Sxx scene. One background process per shot."""

from common import *
from dataclasses import replace
from casting3 import CARDS, template
from film_cast import unpack


def prepare(ids):
    import ensemble

    delayed = set()
    for uid in dict.fromkeys(ids):
        if uid not in CARDS:
            continue
        base = template(uid)
        if base in ids:
            # Finish the original character before changing the recipe for its alternate.
            assert max(i for i, v in enumerate(ids) if v == base) < ids.index(uid), (base, uid)
            delayed.add(uid)
        else:
            ensemble.setup(uid)
    return delayed


def in_costume(a, role, coll, extra):
    # Preserve the blocking, cloth mesh, props and logos of a supporting role.
    import assemble as aa

    aa.drop_old(a)
    skin = aa.getof(a, ["male", "female"])
    aa.unique(skin)
    import wardrobe

    wardrobe.extend_cuffs(skin, a)
    group = aa.male.head_male(role, coll, "mh") if role.male else aa.import_head(role, coll)
    aa.grooms.comb(group, role, coll)
    if role.glasses:
        import glasses

        glasses.fit(group, role, coll)
    s = scene()
    for k, obj in group.items():
        if k == "Std_Skin_Head":
            continue
        bind(obj, a, extra)
        if k == "马尾":
            aa.gravity(obj, a, extra, role, s.frame_start, s.frame_end)
        if obj.type == "MESH" and obj.data.shape_keys:
            aa.attach_keys(obj, s.frame_start, s.frame_end, role)
        obj["p2_role"] = role.code
    skin = aa.join_head(a, group["Std_Skin_Head"], skin, role, extra)
    if skin.data.shape_keys:
        aa.attach_keys(skin, s.frame_start, s.frame_end, role)
    a["p2_role"] = role.code
    a["p2_fitting"] = "同学 · " + role.title
    s.frame_set(s.frame_current)
    view()
    return skin


def stabilize(coll):
    # A bevel downstream of a moving skeleton can change its tessellation on subframes.
    # Establish the shell and round edges at bind pose, then skin them as one mesh.
    for o in coll.all_objects:
        if o.get("part") != "undershirt":
            continue
        arm = next((m for m in o.modifiers if m.type == "ARMATURE"), None)
        if arm is not None and len(o.modifiers) > 1:
            o.modifiers.move(list(o.modifiers).index(arm), len(o.modifiers) - 1)


def match_crossing(a, co, s):
    from geo import channel
    from pilot import F0

    later = a.name.endswith(".001")
    assert F0 == 95
    # The crossing uses one performance split over two camera marks. Every new object
    # must inherit the same per-mark visibility, even when linked to the fitting group.
    children = set(a.children) | set(co.all_objects)
    components = [ob for ob in children if ob.type in ("CURVES", "MESH", "CURVE", "SURFACE")]
    for ob in components:
        channel(ob, "hide_render", F0 - 1, later)
        channel(ob, "hide_render", F0, not later)
    origin = s.frame_current
    for k in [1, 50, F0 - 1, F0, F0 + 17, 225, 360]:
        s.frame_set(k)
        view()
        expected = (k < F0) == later
        wrong = [t.name for t in components if t.hide_render != expected]
        assert not wrong, (a.name, k, wrong)
    log("VISIBILITY", a.name, len(components), "from 95" if later else "through 94")
    s.frame_set(origin)
    view()


def stage(n, people, f):
    import glasses

    base_fit = glasses.fit
    ids = [p[0] for p in people]
    slots = prepare(ids)
    import assemble as aa
    from roles import ROLES

    s = scene()
    if s.get("cast_edition"):
        raise ValueError("已经装配人物，请改用基础镜头或选择 --prepared")
    s.frame_set(f)
    view()
    aa.mats.reset()
    aa.actors.fitted.cache_clear()
    audit = []
    for uid, rig, bare in people:
        if uid in slots:
            import ensemble

            ensemble.setup(uid)
            slots.remove(uid)
        c = template(uid) if uid in CARDS else uid
        # Alternate looks may share a donor rig. Dispatch eyeglasses from its original library.
        glasses.fit = lambda group, r, coll, style="": base_fit(
            group, r, coll, uid if uid in CARDS else style
        )
        a = s.objects[rig]
        # Same performance seed on consecutive camera setups.
        assert a.type == "ARMATURE" and not a.get("p2_role") and a.pose.bones.get("head")
        role = replace(ROLES[c], shot=n, frame=f, rig=rig)
        co = bpy.data.collections.new(uid + " " + role.title + " / 人物")
        s.collection.children.link(co)
        if n == 42 and c in ("F06", "F07"):
            from performance import sideline

            sideline(a, c)
        rot0 = (
            rot(6.267, 1.581, -28.815) @ rot(-1, 0, -12)
            if n == 15 and role.code == "F01"
            else M.Identity(4)
        )
        if n == 45 and uid == "F04":
            # Match the shorter cheek to the left knit cuff. Local translation = 8.58 mm down at frame 1.
            rot0 = M.Translation(V((-0.00622, -0.00569, -0.00157))) @ rot0
        skin = (in_costume if bare else aa.apply)(a, role, co, rot0)
        stabilize(co)
        if n == 18 and uid == "M02" and bare:
            match_crossing(a, co, s)
        a["performer"] = uid
        assert skin.get("joined_neck") and skin.data.shape_keys
        data = dict(
            id=uid,
            name=role.title,
            rig=rig,
            outfit="retained" if bare else "fitted",
            fingerBones=sum(1 for bone in a.pose.bones if bone.name.startswith("finger")),
            nails=skin.get("p2_nails", 0),
            faceKeys=[k.name for k in skin.data.shape_keys.key_blocks if k.name != "Basis"],
        )
        audit.append(data)
        log("CAST", data)
    s.frame_set(f)
    view()
    if n == 15:
        s.camera.data.dof.aperture_fstop = 4.8
    return s, audit


def fit_shot(n):
    f, people, q, t = unpack(n)
    s, audit = stage(n, people, f)
    if n in (7, 9, 10, 27):
        from film_grasp import fit

        fit(s.objects[next(r["rig"] for r in audit if r["id"] == "M06")])
    if n in (13, 45):
        from film_plate import load_in

        load_in(s, n)
    if n == 45:
        from film_light import light

        light(s, n, "low")
    if getattr(s, "compositing_node_group", None):
        if not s.render.use_compositing or not s.view_layers[0].use_pass_mist:
            raise ValueError("场景水汽通道不可用")
        from film_haze import connect

        s["cast_mist"] = connect(s, "quiet")
    s.render.engine = "CYCLES"
    s.cycles.samples = q
    s.cycles.adaptive_threshold = t
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.transparent_max_bounces = 32
    s.cycles.max_bounces = 8
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 4
    s.cycles.transmission_bounces = 8
    s.render.use_motion_blur = True
    s.render.use_border = False
    s.render.use_crop_to_border = False
    s.render.film_transparent = False
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "16"
    s.render.resolution_percentage = 100
    s.render.pixel_aspect_x = s.render.pixel_aspect_y = 1
    s["cast_edition"] = "sources-v2"
    s["cast_shot"] = n
    s["cast_slots"] = len(audit)
    s.frame_set(f)
    view()
    return s, audit
