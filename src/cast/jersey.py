"""Knitted edging, wrinkles near the main seams and landing room for the shoulder pads."""

from shading import *


def rim(o, frac):
    # Write metric distances to the four cut edges. Close seams meet across a bias-cut neck.
    p = coords(o)
    cnt = {}
    for face in o.data.polygons:
        for a, b in face.edge_keys:
            cnt[(a, b)] = cnt.get((a, b), 0) + 1
    cut = {i for e, n in cnt.items() if n == 1 for i in e if frac[i] > 0.65}
    q = p[list(cut)]
    assert len(q) >= 55
    # Use nearest point on *segments*, not distance to a set of boundary vertices.
    norm = np.full(len(p), 0.22)
    for (k, m), number in cnt.items():
        if k not in cut or m not in cut or number != 1:
            continue
        d = p[m] - p[k]
        r = p - p[k]
        w = (r @ d / max(1e-12, d @ d)).clip(0, 1)
        norm = np.minimum(norm, np.linalg.norm(r - w[:, None] * d, axis=1))
    norm[frac < 0.5] = 0.2
    z = p[:, 2]
    collar = (z > z.max() - 0.139).astype(float)
    ss = smooth((abs(p[:, 0]) - 0.15) / 0.025) * smooth((z - 0.92) / 0.11)
    att(o, "车缝距离", np.stack([norm, collar, ss], 1))
    att(o, "面料坐标", p)


def knit(o, role, g, frac, col):
    rim(o, frac)
    t = g.attr("面料坐标")
    x, y, z = g.xyz(t)
    dist, neck, sleeve = g.xyz(g.attr("车缝距离"))

    def sin(a, b):
        return g.math("SINE", g.mul(a, b))

    def line(x, d, w, a=0.00043):
        return g.mul(g.range(x, d - a, d), g.range(x, d + w + a, d + w))

    def add(*vs):
        a = vs[0]
        for b in vs[1:]:
            a = g.add(a, b)
        return a

    def seam(p, w):
        return line(p, w, 0.0006, 0.00058)

    def S(x, a, b):
        return g.range(x, a, b)

    tab = g.range(dist, 0.0156, 0.0144)
    neckband = g.mul(neck, tab)
    # Knit rib direction follows the front and sides of the neckline.
    phi = g.math("ARCTAN2", x, g.add(y, 0.026))
    ridges = sin(phi, 167.0)
    welt = g.mul(neckband, ridges)
    sewing = add(seam(dist, 0.011), seam(dist, 0.0141))
    shadow = line(dist, 0.0151, 0.0009, 0.0021)
    threads = g.range(sin(g.add(x, g.mul(y, 0.87)), 1490), -0.35, -0.25)
    # The same procedural edge follows the surface through the bone and shape-key animation.
    col = g.dye(col, (0.58, 0.61, 0.59), g.mul(neckband, 0.69))
    col = g.dye(col, (0.44, 0.41, 0.41), g.mul(shadow, 0.45))
    col = g.dye(col, (0.501, 0.47, 0.435), g.mul(g.mul(sewing, threads), 0.665))
    col = g.dye(
        col,
        g.range(g.noise(t, 475, 2, 0.6), 0.21, 0.757, 0.817, 1.15),
        g.range(dist, 0.08, 0.016, 0.42, 1.0),
    )
    micro = add(g.mul(sewing, 0.208), g.mul(shadow, -0.32), g.mul(tab, 0.66), g.mul(welt, 0.093))
    g.bump(micro, 0.74, 0.00162)
    # Faint irregular drapes from the armpit to the ribs. Noise lives in rest coordinates.
    u = g.math("ABSOLUTE", x)
    ua = g.range(u, 0.051, 0.153)
    mask = g.mul(g.range(dist, 0.01, 0.068), g.mul(g.range(z, 1.0, 1.139), g.range(z, 1.38, 1.269)))
    warp = g.noise(t, 12.15, 3, 0.541)
    folds = sin(add(g.mul(warp, 0.031), z, g.mul(u, 0.409), g.mul(y, 0.157), g.mul(x, 0.194)), 145)
    hl = g.mul(mask, g.mul(g.add(0.14, g.mul(ua, 0.59)), folds))
    g.bump(hl, 0.487, 0.00083)
    col = g.dye(col, g.range(hl, -1.0, 1.0, 0.786, 1.084))
    return col


def conform(p):
    x, y, z = p.T
    u = abs(x)
    visible = smooth((-y - 0.064) / 0.047)
    fall = smooth((0.148 - u) / 0.029)
    d = np.zeros_like(p)
    center = np.where(x < 0.0, 0.2055, 0.211)
    bias = np.where(x < 0.0, 0.0091, 0.00634)
    d[:, 1] -= (
        visible
        * fall
        * (
            bias * bell((z - center) / 0.021)
            + 0.0034 * bell((z - 0.292) / 0.026)
            + 0.00153 * bell((z - 0.215) / 0.067)
            + 0.00384 * bell((z - 0.181) / 0.021)
        )
    )
    return d


def shift(bag, d):
    setcoords(bag, coords(bag) + d)
    if bag.data.shape_keys:
        for key in bag.data.shape_keys.key_blocks:
            q = np.empty_like(d)
            key.data.foreach_get("co", q.ravel())
            key.data.foreach_set("co", np.ascontiguousarray(q + d, dtype="f").ravel())


def contour(a, shirt, role):
    """Fit the padded webbing in bag local space. Preserve buckle and bar-tack alignment."""
    from seam import unique

    bag = next((k for k in a.children if k.name.startswith("双肩包")), None)
    if bag is None or role.code != "F03":
        return
    unique(bag)
    p = coords(bag)
    x, y, z = p.T
    u = abs(x)
    front = smooth((-y - 0.082) / 0.065) * smooth((z - 0.086) / 0.048) * smooth((0.382 - z) / 0.086)
    d = np.zeros_like(p)
    # Gaps measured in bag space. The inside edge needs a little more give than the outside.
    relief = np.interp(
        z,
        [0.097, 0.134, 0.163, 0.18, 0.199, 0.22, 0.241, 0.265, 0.286, 0.311, 0.36],
        [0, 6.5, 9.3, 13.5, 16.5, 15.2, 12.5, 8.5, 6.5, 3, 0],
    )
    d[:, 1] -= front * relief * 0.001 * (1 + 0.257 * np.clip((0.123 - u) / 0.032, -1, 1))
    # A consistent excursion is inherited by all sculpted shoulder keys.
    d += conform(p + d)
    shift(bag, d)
    bag["webbing_adjustment_mm"] = float(-1000 * d[:, 1].min())
    log("shoulder webbing allowance", role.code, bag["webbing_adjustment_mm"])
