"""Per-finger nail beds mapped onto the existing MakeHuman hand topology.
The original nail geometry, armature weights and two levels of subdivision are retained.
No separate rigid plates are attached to the hands.
"""

from shading import *
from mathutils import Quaternion


def nail_frame(o, a, role):
    p = coords(o)
    uv = np.zeros((len(p), 2))
    for l in o.data.loops:
        uv[l.vertex_index] = o.data.uv_layers.active.data[l.index].uv
    loc = np.full((len(p), 3), [0.0, 0.0, -15.0])
    nails = [
        (0.58760, 0.05699, 0.53681, 0.05748),
        (0.62359, 0.01695, 0.50082, 0.01744),
        (0.67993, 0.01337, 0.4454, 0.01559),
        (0.71139, 0.04482, 0.41302, 0.04530),
        (0.71639, 0.08155, 0.40802, 0.08203),
    ]
    count = 0
    for where, side in enumerate((".L", ".R")):
        for j, v in enumerate(nails):
            bone = a.data.bones.get(f"finger{j + 1}-3" + side)
            if not bone:
                continue
            diff = np.linalg.norm(uv - np.array(v[where * 2 : where * 2 + 2]), axis=1)
            i = int(diff.argmin())
            if diff[i] > 0.00019:
                continue
            n = o.data.vertices[i].normal.copy().normalized()
            if n.length < 0.8:
                continue
            d = (bone.tail_local - bone.head_local).normalized()
            x = n.cross(d).normalized()
            e = x.cross(n)
            w = [5.29, 4.22, 4.34, 4.08, 3.56][j]
            h = [6.66, 5.4, 5.73, 5.44, 4.41][j]
            unit = 0.001 * float(
                np.clip(bone.length / (0.0275 if j == 0 else 0.0186 if j == 4 else 0.0258), 0.88, 1.19)
            )
            to_end = (bone.tail_local - V(p[i])).dot(e)
            base = V(p[i]) + e * (to_end - unit * (h + 0.69))
            rel = (p - np.asarray(base)) / unit
            zz = rel @ np.asarray(e)
            xx = rel @ np.asarray(x)
            yy = rel @ np.asarray(n)
            mask = (np.abs(xx) < w + 5.0) & (np.abs(zz) < h + 6.0) & (yy > -7.0) & (yy < 2.8)
            loc[mask] = np.stack((xx[mask] / w, zz[mask] / h, yy[mask]), -1)
            count += 1
    att(o, "甲床", loc)
    o["p2_nails"] = count
    return count


def finish(o, a, role, g, c):
    n = nail_frame(o, a, role)
    if not n:
        return c, 0.472
    u, v, h = g.xyz(g.attr("甲床"))

    def pow2(x):
        return g.mul(x, x)

    side = g.math("ABSOLUTE", u)
    cu = g.mul(u, g.range(v, -1.1, 0.7, 1.12, 0.968))
    edge = g.add(pow2(pow2(cu)), pow2(pow2(v)))
    valid = g.range(h, -2.92, -1.65)
    field = g.mul(g.range(edge, 1.058, 0.692), valid)
    boundary = g.mul(g.mul(g.range(edge, 0.794, 1.08), g.range(edge, 1.61, 1.05)), valid)
    white = g.range(g.add(v, g.mul(0.194, pow2(side))), 0.761, 0.849)
    moon = g.range(g.add(v, g.mul(-0.71, pow2(side))), -0.34, -0.69)
    root = g.mul(moon, g.range(side, 0.94, 0.463))
    plate = g.dye(c, (1.08, 0.82, 0.839))
    plate = g.mix(0.24, plate, tuple((np.asarray(role.skin) * [0.698, 0.353, 0.292]).tolist()))
    plate = g.mix(g.mul(root, 0.237), plate, (0.81, 0.654, 0.597))
    plate = g.mix(g.mul(white, 0.709), plate, (0.864, 0.715, 0.589))
    c = g.dye(c, (0.751, 0.529, 0.426), g.mul(0.467, boundary))
    c = g.mix(field, c, plate)
    g.bump(field, 0.34, 0.000119)
    return c, g.mix(field, 0.488, 0.302)
