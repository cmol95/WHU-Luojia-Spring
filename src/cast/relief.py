"""Transfer only surface pigmentation, variation in roughness and a relief map. The source geometry is never linked into the character."""

from shading import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from functools import lru_cache


@lru_cache(maxsize=1)
def scan():
    f = np.load(D / "surface.npz")
    pts = f["v"] * 42
    tri = f["tri"]
    tree = BVHTree.FromPolygons(pts.tolist(), tri.tolist(), all_triangles=True)
    return tree, pts, tri, f["tex"]


def mapping(o, p, male):
    tree, pts, tri, tex = scan()
    x, y, z = (p * 1000).T
    u = np.abs(x)
    mid = np.interp(
        z, [-120, -54, -28, -3, 35, 84, 160], [-3.3, -3.4, -3.63, -4.86, -4.22, -4.12, -3.0]
    )
    scale = np.interp(z, [-100, -60, -30, 6, 37, 80], [0.8, 0.838, 0.856, 0.896, 0.903, 0.902])
    nas = bell((z + 3) / 11) * bell(u / 23)
    edge = bell((z + 31) / 13) * bell(u / 32)
    sx = mid + x * (scale - 0.1 * edge - 0.027 * nas)
    zmark = (
        [-133, -71, -57, -34.4, -10.0, -2.0, 35.5, 53, 108, 156]
        if male
        else [-125, -62, -51, -27.45, -9.0, 0, 35.0, 53, 108, 156]
    )
    sz = np.interp(z, zmark, [-80, -16, -6, 18.69, 39.55, 45.4, 69.45, 84.9, 138.0, 180.0])
    sz -= 1.82 * edge * bell((u - 24) / 12)
    uv = np.zeros_like(p)
    for i, (xx, zz) in enumerate(zip(sx, sz)):
        hit, _, j, d = tree.ray_cast((float(xx), -190, float(zz)), (0, 1, 0))
        if hit is None:
            continue
        vv = pts[tri[j]]
        tt = tex[j]
        q = barycentric_transform(hit, *[V(t) for t in vv], *[V((t[0], t[1], 0)) for t in tt])
        uv[i] = q
    att(o, "肤理投影", uv)
    border = (
        smooth((-y - 22) / 35)
        * smooth((z + 74) / 22)
        * smooth((123 - z) / 42)
        * smooth((67 - u) / 13)
        * (uv[:, 0] > 0)
    )
    socket = bell((u - 32) / 17) * bell((z - 36) / 9)
    brow = smooth((z - 40) / 4) * smooth((65 - z) / 9) * smooth((u - 5) / 10) * smooth((61 - u) / 13)
    lips = bell((z + 33) / 11) * bell(u / 29)
    lips_nr = smooth((u - 6) / 14) * bell((z + 35) / 7)
    shade = border * (1 - 0.93 * brow) * (1 - 0.965 * socket) * (1 - 0.69 * lips_nr)
    beard = border * (1 - smooth((z + 59) / 48)) * (1 - lips)
    att(o, "细节权重", np.stack([shade, border, beard], 1))


def relief(o, g, actor, c, rough):
    import male

    p = coords(o)
    mapping(o, p, actor.male)
    point = g.attr("肤理投影")
    shade, border, beard = g.xyz(g.attr("细节权重"))

    def tex(n, lin=False):
        val = male.pic(g, D / "skin" / (n + ".jpg"), lin)
        g.put(val.node.inputs["Vector"], point)
        return val

    albedo = tex("Map-COL")
    spec = tex("Map-SPEC", True)
    micro = tex("Infinite-Level_02_Disp_NoSmoothUV-4096", True)
    mask = g.mul(border, 0.81 if actor.male else 0.29)
    if actor.male:
        print("Fine relief", actor.code, flush=True)
        color = g.dye(albedo, tuple(x * y for x, y in zip(actor.skin, (0.945, 0.852, 0.741))))
        f = g.mul(shade, 0.514)
        c = g.mix(f, c, color)
        c = g.dye(c, (0.85, 0.88, 0.94), g.mul(beard, 0.54))
    else:
        g1 = g.inputs(g.n("RGBToBW"), albedo)
        c = g.dye(c, g.range(g1, 0.11, 0.64, 0.68, 1.14), g.mul(shade, 0.167))
    rough = g.mix(mask, rough, g.range(spec, 0.068, 0.52, 0.568, 0.388))
    g.bump(micro, 0.29 if actor.male else 0.156, 0.000684)
    # Mask relief before feeding the normal, to keep projection seams off the sides.
    b = g.bs.inputs["Normal"].links[0].from_node
    g.put(b.inputs["Strength"], g.mul(border, 0.437 if actor.male else 0.152))
    return c, rough
