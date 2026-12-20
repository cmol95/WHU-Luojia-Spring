"""Conform the shoulder arch in bag-local space, bending the pad across its width.
Corrective keys are relative to the original displacement keys, not the chest bone.
"""

from common import *
from sculpt import smooth
from mathutils.bvhtree import BVHTree
from seam import unique


def plan(s, inc):
    a = s.frame_start
    b = s.frame_end
    # 61..72 is the editorial break between two separate studio takes.
    take = s.name.endswith("定妆") and b == 120
    frames = set(range(a, b + 1, inc)) | {a, b, s.frame_current}
    if take:
        frames |= {13, 60, 73}
    return sorted(frames)


def setup(bag):
    result = []
    p = coords(bag)
    for off, n in bag.data["strap_grid"]:
        web = p[off : off + n * 10].reshape(n, 10, 3)
        mid = web.mean(axis=1)
        idx = np.flatnonzero((mid[:, 2] > 0.281) & (mid[:, 1] < 0.129) & (mid[:, 1] > -0.205))
        if len(idx) < 10:
            return []
        # A smooth transition on the collarbone. Leave the buckle and grip fixed.
        u = mid[idx]
        mask = smooth((u[:, 2] - 0.293) / 0.084) * smooth((0.11 - u[:, 1]) / 0.066)
        if n > 33:
            mask *= smooth((idx[-1] - idx) / 5.5)
        idxs = np.concatenate(
            [off + 10 * idx[:, None] + np.arange(10), off + 10 * n + 5 * idx[:, None] + np.arange(5)],
            1,
        )
        result.append((idxs, mask))
    return result


def drape(sh, bk, settings, faces):
    vertices = xform(coords(sh), bk.matrix_world.inverted() @ sh.matrix_world)
    sf = BVHTree.FromPolygons(vertices.tolist(), faces)
    v = coords(bk)
    result = []
    for idxs, mask in settings:
        pts = v[idxs]
        mid = pts[:, :10].mean(1)
        h = np.zeros((len(pts), 3))
        weight = np.zeros_like(h)
        origin = np.array([0, -0.047, 0.247])
        rays = mid - origin
        rays[:, 0] = 0
        rays /= np.maximum(0.004, np.linalg.norm(rays, axis=1, keepdims=True))
        for j, (pt, axis) in enumerate(zip(mid, rays)):
            if not mask[j]:
                continue
            for k, x in enumerate((-0.018, 0, 0.018)):
                a = pt + 0.118 * axis
                a[0] += x
                hit = sf.ray_cast(a, -axis, 0.187)[0]
                if hit is None:
                    continue
                approx = (np.asarray(hit) - pt) @ axis + 0.00956
                if approx < -0.047 or approx > 0.037:
                    continue
                h[j, k] = approx
                weight[j, k] = 1.0
        # Smooth out isolated lapel, collar and armpit hits.
        for k in range(3):
            j = weight[:, k] > 0.1
            if j.any():
                h[:, k] = np.interp(np.arange(len(h)), np.flatnonzero(j), h[j, k])
        for i in range(5):
            p = np.pad(h, ((1, 1), (0, 0)), mode="edge")
            h = h * 0.568 + (p[2:] + p[:-2]) * 0.216
        # Rotate the pad across its width but avoid folding it around a lapel.
        slope = np.clip((h[:, 2] - h[:, 0]) / 0.036, -0.426, 0.426)
        need = h - slope[:, None] * np.array([-0.018, 0, 0.018])
        center = np.clip(0.21 * need.mean(1) + 0.79 * need.max(1), -0.024, 0.021)
        offset = pts[:, :, 0] - mid[:, None, 0]
        delta = (center[:, None] + offset * slope[:, None]) * mask[:, None]
        # Length and hardware anchoring are inherited from the existing rucksack mesh.
        result.append((delta[:, :, None] * rays[:, None, :]).reshape(-1, 3))
    return np.vstack(result)


def fit(a, shirt, role, force=False):
    if role.code not in ["M01", "M02"] and not force:
        return
    bag = next(
        (x for x in a.children if x.name.startswith("双肩包") and x.data.get("strap_grid")), None
    )
    if bag is None:
        return
    s = scene()
    frame = s.frame_current
    unique(bag)
    settings = setup(bag)
    if not settings:
        return
    ids = np.concatenate([x[0].ravel() for x in settings])
    times = plan(s, 4 if s.frame_end < 156 else 6)
    poses = []
    faces = None
    for f in times:
        s.frame_set(f)
        view()
        dg = bpy.context.evaluated_depsgraph_get()
        sh = shirt.evaluated_get(dg)
        bk = bag.evaluated_get(dg)
        if faces is None:
            faces = [p.vertices[:] for p in sh.data.polygons]
        poses.append(drape(sh, bk, settings, faces).ravel())
    poses = np.asarray(poses)
    # Use a few orthogonal offsets to follow each shoulder without changing rig or camera.
    Vv, Q = np.linalg.eigh(poses @ poses.T)
    if not bag.data.shape_keys:
        bag.shape_key_add(name="基础形状", from_mix=False)
    base = coords(bag)
    rest = poses.copy()
    num = 0
    for j in range(1, min(len(times), 12) + 1):
        if Vv[-j] < 1.0e-9:
            break
        q = Q[:, -j]
        amp = max(abs(q))
        shape = (q @ poses) * amp
        p = base.copy()
        p[ids] += shape.reshape(-1, 3)
        key = motion(bag, ("肩峰弧度 %02d" % j, p))
        key.slider_min = -1
        key.slider_max = 1.0
        for f, weight in zip(times, q / amp):
            key.value = float(weight)
            key.keyframe_insert("value", frame=f)
        rest -= np.outer(q / amp, shape)
        num += 1
        if np.max(abs(rest)) < 0.00046:
            break
    if bag.data.shape_keys.animation_data:
        for layer in bag.data.shape_keys.animation_data.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for curve in cb.fcurves:
                        if "肩峰弧度" in curve.data_path:
                            for k in curve.keyframe_points:
                                k.interpolation = "LINEAR"
    s.frame_set(frame)
    view()
    bag["arch_fit_samples"] = len(times)
    bag["arch_fit_channels"] = num
    log("arch added", role.code, len(times), num, "residual", np.round(np.max(abs(rest)) * 1000, 3))


def handle(a, spec, role, coll):
    """A continuous, stitched sleeve follows the original faceted handle."""
    if role.code not in ["M01", "M02"]:
        return
    import kit
    from geo import Mesh, curve

    bag = next(
        (x for x in a.children if x.name.startswith("双肩包") and x.data.get("strap_grid")), None
    )
    if not bag:
        return
    pts = curve(
        [
            (-0.052, 0.117, 0.334),
            (-0.045, 0.116, 0.39),
            (-0.004, 0.126, 0.409),
            (0.044, 0.123, 0.385),
            (0.054, 0.12, 0.33),
        ],
        21,
    )
    if spec.haircut == "ponytail01":
        pts = curve(
            [
                (-0.052, 0.164, 0.333),
                (-0.045, 0.165, 0.353),
                (-0.003, 0.167, 0.365),
                (0.046, 0.163, 0.352),
                (0.052, 0.16, 0.33),
            ],
            21,
        )
    g = Mesh()
    m = kit.textile(spec.pack)
    cord = basic(role.code + " · 明线", "ab9a76" if role.code == "M02" else "aab6a7", 0.63)
    hem = basic(role.code + " · 提手滚边", "423934" if role.code == "M02" else "4c625e", 0.77)
    z = V((0, 1, 0))
    path = []
    rims = [[], []]
    seams = [[], []]

    def power(t):
        return math.copysign(abs(t) ** 0.46, t)

    for i, p in enumerate(pts):
        d = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        u = z.cross(d).normalized()
        v = d.cross(u).normalized()
        w = 0.0108 + 0.0008 * cos(1.96 * pi * i / len(pts))
        path.append(
            [
                p + u * w * power(cos(t)) + v * 0.0093 * power(sin(t))
                for t in np.linspace(0, 2 * pi, 24, endpoint=False)
            ]
        )
        for j, sg in enumerate((-1, 1)):
            rims[j].append(p + u * sg * w * 0.897 + v * 0.0073)
            seams[j].append(p + u * sg * w * 0.676 + v * 0.00895)
    g.grid(m, path, True, True, caps=True)
    for j, row in enumerate(rims):
        g.tube(hem, row, 0.000986, 7)
        line = seams[j]
        for i in range(0, len(line) - 1, 2):
            g.tube(cord, [line[i], line[i].lerp(line[i + 1], 0.874)], 0.000298, 5)
    label = role.code + " · 织带提手"
    ob = bpy.data.objects.new(label, g.mesh(label))
    coll.objects.link(ob)
    ob.parent = bag
    ob.matrix_parent_inverse = M.Identity(4)
    ob.matrix_basis = M.Identity(4)
    ob["p2_role"] = role.code
    ob["part"] = "loop"
