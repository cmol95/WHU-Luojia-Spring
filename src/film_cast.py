"""Shot number -> reference frame, costume/rig assignment, Cycles samples, adaptive threshold."""

# Item = actor_ID:rig, optional @duplicate. A tilde preserves a character's existing outfit and accessories.
# Asterisks are never expanded. All assigned rigs are checked for an exact match in the source shot.
# S15 is the same two fittings as the approved umbrella close-up. The same M03 also appears at lunch.
HERO = {
    15: (25, "F01:汀 M03:竹", 80, 0.017),
    23: (9, "F08:雨 ~M03:晨 ~F05:文", 72, 0.018),
    45: (24, "F04:歇一会儿", 88, 0.016),
    42: (28, "F10:晴 F07:舒 M07:江帆", 72, 0.018),
    13: (30, "F04:雨 F06:晴 M01:林", 76, 0.018),
    12: (18, "F09:楠 M01:林 F06:晴@1 ~F03:佳 ~F07:文 M04:河 ~M03:凌 ~M02:枫@1", 66, 0.021),
    4: (71, "M08:竹 M04:河 ~F08:乔", 78, 0.020),
    18: (90, "F06:晴 M01:林 ~M02:斌 ~M02:斌@1 ~M03:晨 ~F02:露", 64, 0.021),
    25: (
        27,
        "F03:寻桌 M01:林@1 M04:河·1·桌边 M02:磊·1 M03:竹·2 ~F05:北·1 ~F02:乔·2·桌边 ~F06:晴·1 ~M05:晨·2",
        68,
        0.020,
    ),
    52: (1, "F06:晴@1 M01:林@1 F07:舒@1", 76, 0.020),
}
LINKED = {
    9: (43, "M06:松 F06:晴 F02:露 ~F08:乔 M04:河 ~M03:晨 ~M02:磊", 64, 0.021),
    7: (38, "M06:松 F06:晴 M04:河 F07:舒 M08:竹", 64, 0.022),
    27: (46, "M06:松 F02:露 ~F05:北 M04:河", 62, 0.023),
    10: (30, "M06:松", 66, 0.020),
    43: (66, "F06:晴@1 M01:林@1 F07:舒@1", 76, 0.020),
    44: (33, "F06:晴 M01:林 F07:舒", 72, 0.019),
    47: (12, "F06:晴 M01:林", 60, 0.022),
    51: (27, "F06:晴 M01:林", 60, 0.022),
    39: (20, "M07:江帆", 60, 0.021),
    41: (28, "F07:舒", 62, 0.021),
    5: (49, "F06:晴 ~M03:晨 F07:舒 M01:林 F02:露 ~F08:乔", 64, 0.021),
    35: (37, "~F05:溪", 62, 0.022),
    20: (44, "F07:舒 ~M06:枫", 62, 0.022),
    31: (27, "~F05:辛 ~M03:晨 F06:晴 F07:舒 M04:河", 62, 0.022),
    32: (47, "F07:舒 M04:河 ~M05:清 F08:露", 62, 0.022),
    37: (42, "~F05:文 F06:晴 F07:舒 ~M03:晨 M04:河", 62, 0.022),
    48: (23, "~F08:乔 M04:河", 64, 0.022),
    49: (18, "~F05:北 ~M03:晨 ~M04:凌", 64, 0.022),
    50: (27, "~F09:佳", 68, 0.022),
}
ALL = {**HERO, **LINKED}


def read_who(item):
    bare = item.startswith("~")
    code, ref = item.lstrip("~").split(":", 1)
    name, dup, idx = ref.partition("@")
    return code, name.replace("·", " · ") + " / 表演" + ("." + idx.zfill(3) if dup else ""), bare


def unpack(n):
    fr, raw, quality, threshold = ALL[n]
    return fr, [read_who(q) for q in raw.split()], quality, threshold
