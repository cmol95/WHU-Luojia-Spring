"""Contact poses for the three dining students and one phone. Review copies only."""

from common import *
from mathutils import Quaternion


def palm(b, side="R"):
    k = "." + side
    origin = b["finger3-1" + k].head
    forward = (origin - b["palm" + k].head).normalized()
    span = b["finger2-1" + k].head - b["finger5-1" + k].head
    span = (span - forward * span.dot(forward)).normalized()
    return M([forward, span, forward.cross(span)]).to_4x4() @ M.Translation(-origin)


def ortho(d, n):
    d = d.normalized()
    n = (n - d * n.dot(d)).normalized()
    return M([n, d.cross(n), d]).transposed().to_4x4()


def save(s, a, frames, prop=None):
    prev = {}
    b = a.pose.bones
    for f, items in frames:
        for k, mat in items.items():
            if k == "prop":
                ob = prop
            else:
                ob = b[k]
                mat = ob.bone.matrix_local.inverted() @ mat
            ob.location = mat.translation
            assert ob.rotation_mode == "QUATERNION"
            q = mat.to_quaternion()
            if k in prev:
                q.make_compatible(prev[k])
            ob.rotation_quaternion = q
            prev[k] = q.copy()
            for path in ["location", "rotation_quaternion"]:
                ob.keyframe_insert(path, frame=f, group=ob.name)


def bend_to_pad(b, side, j, points, space, pose):
    # Solve in the local rig. Each fingertip has a designated row on the case.
    p = [space @ (V(t) * 0.001) for t in points]
    pad = p[-1].copy()
    ids = [f"finger{j}-{i}.{side}" for i in range(1, 4)]
    lengths = [b[k].length for k in ids]
    pivot = pose[ids[0]].translation
    p.insert(0, pivot.copy())
    for it in range(14):
        p[-1] = pad.copy()
        for k in [2, 1]:
            p[k] = p[k + 1] + (p[k] - p[k + 1]).normalized() * lengths[k]
        for k in [0, 1, 2]:
            p[k + 1] = p[k] + (p[k + 1] - p[k]).normalized() * lengths[k]
        if (p[3] - pad).length < 0.000016:
            break
    return [space.inverted() @ q * 1000 for q in p[1:]]


def digits(b, side, targets, space, out, matrices=None, ik=False):
    # targets expressed in mm, in feature coordinates. All original phalanx lengths preserved.
    for j, points in targets.items():
        if ik:
            points = bend_to_pad(b, side, j, points, space, matrices)
        for i, target in enumerate(points, 1):
            k = f"finger{j}-{i}.{side}"
            bone = b[k]
            if i == 1:
                start = (matrices[k] if matrices else bone.matrix).translation
            old = (matrices[k] if matrices else bone.matrix).to_3x3()
            delta = (space @ (V(target) * 0.001) - start).normalized()
            q = old.col[1].rotation_difference(delta)
            out[k] = M.Translation(start) @ (q.to_matrix() @ old).to_4x4()
            start = start + delta * bone.length


def place_arm(b, sd, target, out):
    # Solve shoulder to wrist, retaining the elbow pole in the previous animation.
    upper = b["arm." + sd]
    fore = b["fore." + sd]
    base = upper.head.copy()
    offset = target - base
    distance = offset.length
    direction = offset.normalized()
    ra, rb = upper.length, fore.length
    side = fore.head - base
    side = (side - side.dot(direction) * direction).normalized()
    if distance > ra + rb - 1e-5 or distance < abs(ra - rb) + 1e-5:
        distance = min(ra + rb - 1e-5, max(distance, abs(ra - rb) + 1e-5))
        target = base + direction * distance
    z = (ra * ra - rb * rb + distance * distance) / (2 * distance)
    pivot = base + z * direction + math.sqrt(max(0.0, ra * ra - z * z)) * side
    for bone, at, to in [(upper, base, pivot), (fore, pivot, target)]:
        q = (bone.tail - bone.head).rotation_difference(to - at)
        out[bone.name] = M.Translation(at) @ (q.to_matrix() @ bone.matrix.to_3x3()).to_4x4()
    return target


def table(a, code):
    s = scene()
    f0 = s.frame_current
    b = a.pose.bones
    stick = next((q for q in a.children if "手里的竹筷" in q.name), None)
    if not stick:
        return
    assert stick.parent == a and stick.parent_type == "OBJECT"
    saved = []
    slip = []
    ang = []
    sw = []
    for f in range(s.frame_start, s.frame_end + 1):
        s.frame_set(f)
        T = palm(b)
        U = T.inverted()
        wrist = T @ b["palm.R"].head
        scale = -wrist.x / 0.111
        support = M.Translation(V((0.003, 0.013, -0.033)) * scale) @ ortho(
            V((0.659, -0.693, -0.292)), V((0.72, 0.692, -0.045))
        )
        support = support @ M.Translation(
            (
                {"M02": -0.00248, "M03": -0.0014, "M04": -0.0012}[code],
                0.0005,
                {"M02": -0.028, "M03": 0.002, "M04": 0.016}[code],
            )
        )
        hand = wrist
        local_tip = support @ V((0, 0, 0.159))
        old_tip = T @ stick.matrix_basis @ V((0, 0, 0.159))
        aim = (local_tip - hand).rotation_difference(old_tip - hand)
        ang.append(math.degrees(aim.angle))
        tr = M.Translation(hand) @ aim.to_matrix().to_4x4() @ M.Translation(-hand)
        out = {}
        request = U @ (hand + old_tip - tr @ local_tip)
        reached = place_arm(b, "R", request, out)
        place = M.Translation(reached - b["palm.R"].head) @ U @ tr
        out.update({"palm.R": place @ T @ b["palm.R"].matrix, "prop": place @ support})
        slip.append((place @ local_tip - U @ old_tip).length * 1000)
        sw.append(math.degrees((b["fore.R"].tail - b["fore.R"].head).angle(place.to_3x3().col[0])))
        template = {
            1: [(-53, 39, -27), (-21, 36, -44), (5, 16, -41)],
            2: [(24, 31, -16), (34, 23, -37), (16, 8, -49)],
            3: [(35, 1, -10), (44, -2, -37), (23, -4, -57)],
            4: [(25, -23, -11), (29, -24, -36.3), (6, -20, -53.7)],
            5: [(5, -43, -12), (8, -44, -29), (-8, -36, -41)],
        }
        if code == "M02":
            template[2] = [(23, 30, -17), (32, 22, -37), (14, 6, -47)]
        ref = {
            k.name: place @ T @ k.matrix
            for k in b
            if k.name.startswith("finger") and k.name.endswith(".R")
        }
        digits(b, "R", template, place @ M.Scale(scale, 4), out, ref)
        saved.append((f, out))
    save(s, a, saved, stick)
    s.frame_set(f0)
    view()
    log(
        "table",
        code,
        "angle, wrist tilt, tip distance",
        *(np.round(np.percentile(x, [0, 50, 100]), 2).tolist() for x in (ang, sw, slip)),
    )


def handset(a):
    # Phone-local frame. Thumb pads on glass, fingers curl round the case, camera lenses clear.
    s = scene()
    f0 = s.frame_current
    b = a.pose.bones
    prop = next(q for q in a.children if "手机 / 取景框" in q.name)
    saved = []
    tilt = []
    for f in range(s.frame_start, s.frame_end + 1):
        s.frame_set(f)
        out = {}
        H = prop.matrix_basis.copy()
        G = H.inverted()
        for sd in "RL":
            right = sd == "R"
            sign = 1 if right else -1
            k = "palm." + sd
            T = palm(b, sd)
            target = V((-0.088, 0.003, -0.113) if right else (0.092, -0.01, -0.09))
            origin = G @ place_arm(b, sd, H @ target, out)
            F = V((0.28, -0.351, 0.91) if right else (-0.224, -0.146, 0.968)).normalized()
            Q = V((-0.73, 0.617, 0.31) if right else (0.715, 0.688, 0.281))
            Q = (Q - F * Q.dot(F)).normalized()
            R = M([F, Q, F.cross(Q)]).transposed().to_4x4()
            change = H @ M.Translation(origin) @ R @ M.Translation(-(T @ b[k].head)) @ T
            tilt.append(
                math.degrees((b["fore." + sd].tail - b["fore." + sd].head).angle(H.to_3x3() @ F))
            )
            ref = {
                v.name: change @ v.matrix
                for v in b
                if v.name.startswith("finger") and v.name.endswith("." + sd)
            }
            out[k] = change @ b[k].matrix
            bend = sin(f * 0.093)
            template = (
                {
                    1: [
                        (-54, 15, -58),
                        (-29, 24, -39),
                        (-18 + 1.45 * bend, 15.25, -30.8 + 2.25 * bend),
                    ],
                    2: [(-61, -19, 6), (-42, -14.7, 20), (-21, -12.1, 22)],
                    3: [(-49, -34, -3), (-28, -17, 3), (-5, -10, 1)],
                    4: [(-36, -40, -17), (-19, -23, -17), (-1, -7.2, -18)],
                    5: [(-29, -39, -44), (-19, -25, -40), (-11, -8.6, -44)],
                }
                if right
                else {
                    1: [(65, 10, -53), (44, 22, -30), (24, 14.83, -17 + 3.6 * bend)],
                    2: [(64, -18, 17), (47, -15, 31), (24, -12.1, 39)],
                    3: [(47, -32, 20), (29, -22, 22), (4, -8.1, 18)],
                    4: [(46, -36, 1), (25, -21, 3), (6, -8, -1)],
                    5: [(37, -38, -20), (20, -27, -20), (6, -9, -23)],
                }
            )
            digits(b, sd, template, H, out, ref, True)
        saved.append((f, out))
    save(s, a, saved)
    s.frame_set(f0)
    view()
    log("phone", len(saved), "wrist", np.round(np.percentile(tilt, [0, 50, 100]), 1).tolist())
