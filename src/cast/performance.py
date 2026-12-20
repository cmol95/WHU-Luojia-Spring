"""Local shot-specific adjustments. Operate only on an in-memory copy."""

from common import *
from sculpt import smooth
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree


def sideline(a, code):
    # Independent world-space motion bones in the original capture rig.
    # Transform every finger joint and its basis together around the wrist.
    s = scene()
    f0 = s.frame_current
    b = a.pose.bones
    keys = [
        x
        for x in b
        if x.name.endswith(".R") and x.name.startswith(("palm", "digits", "thumb", "finger"))
    ]
    if any(x.parent for x in keys):
        raise RuntimeError("Expected flat local capture rig")
    save = []
    zero = Quaternion()
    extrema = []
    for f in range(s.frame_start, s.frame_end + 1):
        s.frame_set(f)
        view()
        p = b["palm.R"].head.copy()
        ext = (p - b["fore.R"].head).normalized()
        mid = (b["finger3-1.R"].head - p).normalized()
        side = (b["finger2-1.R"].head - b["finger5-1.R"].head).normalized()
        angle = ext.angle(mid)
        axis = mid.rotation_difference(ext)
        reach = math.exp(-(((f - 15.0) / 5.3) ** 2))
        cupped = float(smooth((f - 17) / 8)) * float(smooth((51 - f) / 9))
        lim = r(21.3 + 12.2 * cupped - 6.85 * reach) if code == "F06" else r(33.5)
        correction = zero.slerp(axis, max(0.0, 1.0 - lim / max(0.0001, angle)))
        C = M.Translation(p) @ correction.to_matrix().to_4x4() @ M.Translation(-p)
        extrema.append(math.degrees(ext.angle(correction @ mid)))
        mats = {k.name: k.matrix.copy() for k in keys}
        if code == "F07":
            # A looser, less splayed little finger. Preserve the base of each knuckle.
            strength = float(smooth((f - 8) / 10)) * float(smooth((61 - f) / 12))
            for j in (1, 2, 4, 5):
                knuckle = b[f"finger{j}-1.R"].head.copy()
                direction = (b[f"finger{j}-1.R"].tail - knuckle).normalized()
                mix = {1: 0.142, 2: 0.205, 4: 0.191, 5: 0.237}[j] * strength
                bend = zero.slerp(direction.rotation_difference(mid), mix)
                curl = Quaternion(side, r((0 if j < 4 else 3.92 * (j - 3)) * strength))
                m = (
                    M.Translation(knuckle)
                    @ (bend @ curl).to_matrix().to_4x4()
                    @ M.Translation(-knuckle)
                )
                for i in range(1, 4):
                    k = f"finger{j}-{i}.R"
                    mats[k] = m @ mats[k]
        save.append((f, [(k, C @ mats[k.name]) for k in keys]))
    prev = {}
    for f, values in save:
        for bone, mat in values:
            pose = bone.bone.matrix_local.inverted() @ mat
            bone.location = pose.translation
            q = pose.to_quaternion()
            if bone.name in prev:
                q.make_compatible(prev[bone.name])
            prev[bone.name] = q.copy()
            bone.rotation_quaternion = q
            for path in ("location", "rotation_quaternion"):
                bone.keyframe_insert(path, frame=f, group=bone.name)
    s.frame_set(f0)
    view()
    log("palm corrected", code, round(max(extrema), 2))


def petal(a, role, extra, group):
    s = scene()
    f0 = s.frame_current
    floret = next(
        (o for o in a.children if o.name.startswith(("一瓣落在头发上", "花瓣 / 在发结间"))), None
    )
    if not floret:
        return
    if "发髻" in group:
        # Find the outer top of the knot, where the petal catches.
        pts = coords(group["发髻"])
        n = V((0.46, 0.342, 0.852)).normalized()
        centre = V(pts.mean(0))
        score = (pts - np.array(centre)) @ n
        idx = np.argmax(score)
        pos = V(np.median(pts[score > score[idx] - 0.00197], 0)) + 0.00117 * n
        floret.animation_data_clear()
        R = V((0, 1, 0)).rotation_difference(n).to_matrix().to_4x4()
        bind(floret, a, extra @ M.Translation(pos) @ R)
        log("retained flower", floret.name, tuple(pos))
    elif "Hair_MAT_Transparency" in group:
        cap = group["Hair_MAT_Transparency"]
        bvh = BVHTree.FromPolygons(coords(cap).tolist(), [p.vertices[:] for p in cap.data.polygons])
        hit, n, j, dist = bvh.ray_cast((-0.042, -0.021, 0.226), (0, 0, -1))
        if hit is None:
            raise ValueError("Unable to find the bob")
        if n.z < 0:
            n = -n
        point = extra @ (hit + n * 0.00161)
        s.frame_set(32)
        view()
        T = H(a).inverted() @ floret.matrix_world
        delta = point - T.translation
        orient = extra.to_3x3() @ n
        rotate = V((0, 0, 1)).rotation_difference(orient)
        out = []
        for f in range(s.frame_start, s.frame_end + 1):
            s.frame_set(f)
            view()
            head = a.matrix_world.inverted() @ H(a)
            shift = delta * float(smooth((f - 12.0) / 18.0))
            out.append((f, floret.location.copy() + head.to_3x3() @ shift))
        for f, loc in out:
            floret.location = loc
            floret.keyframe_insert("location", frame=f)
        log("retained flower", floret.name, tuple(delta))
    s.frame_set(f0)
    view()
