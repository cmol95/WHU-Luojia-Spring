"""Apply one of the six secondary looks inside this single-shot process."""

import common
from casting3 import *


def setup(alt):
    c = template(alt)
    role = candidate(alt)
    ROLES[c] = role
    import assemble, extras_hair, nuance, wardrobe
    import bpy
    import saddle, glasses

    fit = glasses.fit
    glasses.fit = lambda group, r, coll: fit(group, r, coll, alt if r.code == c else "")
    original_handle = saddle.handle
    original_saddle = saddle.fit

    def handle(a, spec, r, coll):
        if r.code == c and alt in ("M08", "F09", "F10"):
            return original_handle(a, spec, replace(r, code="M01"), coll)
        return original_handle(a, spec, r, coll)

    def drape(a, o, r, force=False):
        return original_saddle(a, o, r, force or (r.code == c and alt == "M08"))

    saddle.handle = handle
    saddle.fit = drape
    orig = assemble.spec_for
    dress, bag = DYES[alt]

    def spec(code):
        value = orig(code)
        if code == c:
            return replace(value, jacket=dress, pack=bag)
        return value

    assemble.spec_for = spec
    old = assemble.grooms.comb

    def hair(group, r, coll):
        if r.code == c:
            extras_hair.trim(old, alt, group, r, coll)
            import extras_kit

            extras_kit.head(alt, group, r, coll)
        else:
            old(group, r, coll)

    assemble.grooms.comb = hair
    # The actor is loaded on an isolated call, except on paired campus frames.
    binder = assemble.join_head

    def blend_skin(a, head, skin, r, offset):
        ob = binder(a, head, skin, r, offset)
        if r.code == c:
            import extras_kit

            extras_kit.continuity(ob, a, r, alt)
            if r.shot and bag:
                basepack = orig(c).pack
                for bk in [o for o in a.children if o.name.startswith("双肩包")]:
                    for slot in bk.material_slots:
                        if slot.material and slot.material.name.startswith("帆布 · " + basepack):
                            slot.link = "OBJECT"
                            slot.material = assemble.kit.textile(bag)
            for piece in a.children:
                if piece.get("part") == "undershirt" and alt in ("F10", "M06", "M08"):
                    g = assemble.Graph(piece.active_material)
                    g.set(
                        Base_Color=common.srgb(
                            {"F10": "638687", "M06": "a59177", "M08": "dfdcd1"}[alt]
                        )
                    )
        return ob

    assemble.join_head = blend_skin
    old_tailor = wardrobe.tailor

    def cloth(o, r, m):
        old_tailor(o, r, m)
        if r.code == c:
            import extras_kit

            extras_kit.cloth(alt, o, r, m)

    wardrobe.tailor = cloth
    nuance.apply_rules("4", selected=c)
    return role
