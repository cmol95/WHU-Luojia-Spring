"""Analytical in-memory bicycle pose correction in the moving handlebar basis."""

from common import *
from mathutils import Quaternion


def solve(actor, pb, side, reach=None):
    ob = actor.parent
    # All capture bones in this rig are independent, in armature space.
    sign = 1 if side == ".L" else -1
    T = actor.matrix_local.inverted()
    A = T.to_3x3() @ V((sign, 0.349, 0.003)).normalized()
    B = T.to_3x3() @ V((sign * 0.349, -1, 0)).normalized()
    C = (-sign * A.cross(B)).normalized()

    def unit(v):
        return (A * v[0] + B * v[1] + C * v[2]).normalized()

    def name(m):
        return m + side

    h = pb[name("palm")]
    P = h.head.copy()
    rotate = Quaternion(B.cross(C).normalized(), 0.089)
    result = {}

    def hinge(bone, q, origin):
        assert not bone.parent
        mx = q.to_matrix().to_4x4() @ bone.matrix.copy()
        mx.translation = origin
        result[bone.name] = mx

    for part in ("palm", "digits", "thumb"):
        k = pb[name(part)]
        hinge(k, rotate, P + rotate @ (k.head - P))
    # Each unit vector is along the grip, towards the road, then vertically up.
    for digit, phalanxes in {
        1: [(-24, 6.6, -22), (-9, 24, -31), (3, 15, -20)],
        2: [(-2, 28, -13), (2, 1, -25), (0, -10, -19)],
        3: [(-5, 25.74, -28), (3, -10.2, -28), (2, -20, -11.9)],
        4: [(-4, 21, -26), (3, -6, -26), (1, -15, -12)],
        5: [(-3, 19, -14), (2, -1, -17), (1, -4.38, -15)],
    }.items():
        head = pb[name(f"finger{digit}-1")].head.copy()
        q = P + rotate @ (head - P)
        for j, vec in enumerate(phalanxes, 1):
            k = pb[name(f"finger{digit}-{j}")]
            old = k.tail - k.head
            target = unit(vec)
            # Retain the original thumb action, keyed to the bell.
            if digit == 1 and reach:
                target = unit(reach[j - 1])
            elif digit == 1 and j == 2:
                home = T.to_3x3() @ V((0.078, -0.257, -0.857)).normalized()
                angle = home.angle(old)
                if angle > 0.001:
                    target = Quaternion(C.cross(A), min(0.126, 1.08 * angle)) @ target
            tilt = old.rotation_difference(target)
            hinge(k, tilt, q)
            q += tilt @ old
    return result


# The two nearby bell strikes in the existing mix are at 29.331 and 94.564 seconds.
BELL = {9: 21, 27: 27}


def thumb_motion(n, f):
    if n not in BELL:
        return None, 0.0
    dt = f - BELL[n]
    t = max(0.0, min(1.0, 1.0 + dt / 9.0 if dt <= 0.0 else 1.0 - dt / 11.0))
    t = 0.9 * t * t * (3.0 - 2.0 * t)
    loose = [(-24, 6.6, -22), (-9, 24, -31), (3, 15, -20)]
    press = [(-26, -16, 10), (-31, 16, -21), (1, 20, -12)]
    poses = [[x + (y - x) * t for x, y in zip(a, b)] for a, b in zip(loose, press)]
    return poses, max(0.0, min(1.0, (t - 0.68) / 0.22))


def actuator(root, n):
    bicycle = next(o for o in root.children if o.name.startswith("车架"))
    assert bicycle.data.shape_keys is None
    bicycle.data = bicycle.data.copy()
    pts = coords(bicycle)
    pivot = np.array([-0.161, -0.58, 1.026])
    p = pivot + np.array([-0.034, 0.046, 0.006])
    ux = (p - pivot) / np.linalg.norm(p - pivot)
    turn = np.array(M.Rotation(-0.56, 3, "Z"))
    lever = (pts - p) @ turn
    blocks = np.max(np.abs(np.abs(lever) - [0.007, 0.0135, 0.008]), axis=1) < 0.00001
    tip = (np.abs((pts - p) @ ux) < 0.00001) & (
        np.abs(np.linalg.norm(pts - p, axis=1) - 0.0034) < 0.00001
    )
    assert blocks.sum() == 8 and tip.sum() == 8, (n, blocks.sum(), tip.sum())
    bicycle.shape_key_add(name="Basis", from_mix=False)
    bell = bicycle.shape_key_add(name="车铃 / 拇指压下", from_mix=False)
    subset = np.nonzero(blocks | tip)[0]
    rotation = np.array(M.Rotation(0.042, 3, "Z"))
    for i in subset:
        bell.data[i].co = V(pivot + rotation @ (pts[i] - pivot))
    for f in range(BELL[n] - 7, BELL[n] + 9):
        bell.value = thumb_motion(n, f)[1]
        bell.keyframe_insert("value", frame=f, group="铃声")
    log("LEVER", n, "at", BELL[n], len(subset))


def fit(actor, skin=None, kind="hold"):
    s = scene()
    f0 = s.frame_current
    n = int(Path(bpy.data.filepath).stem.split(".")[0][1:])
    if n in BELL:
        actuator(actor.parent, n)
    keys = actor.pose.bones
    frames = [f0] if kind == "one" else range(s.frame_start - 1, s.frame_end + 2)
    save = []
    for f in frames:
        s.frame_set(f)
        view()
        press, amount = thumb_motion(n, f)
        save.append((f, {**solve(actor, keys, ".L"), **solve(actor, keys, ".R", press)}))
    prev = {}
    for f, poses in save:
        for key, mat in poses.items():
            k = keys[key]
            x = k.bone.matrix_local.inverted() @ mat
            assert k.rotation_mode == "QUATERNION"
            q = x.to_quaternion()
            if key in prev:
                q.make_compatible(prev[key])
            prev[key] = q.copy()
            k.location = x.translation
            k.rotation_quaternion = q
            for path in ("location", "rotation_quaternion"):
                k.keyframe_insert(path, frame=f, group=key)
    s.frame_set(f0)
    view()
    log("GRIP", len(frames), actor.name)
