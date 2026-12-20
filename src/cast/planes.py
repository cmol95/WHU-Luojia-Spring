"""Additional contour controls in millimetres tied to each neutral head.
All controls are continuous around eye rims, lips, teeth and ears."""

from shading import *


def face(x, y, z, role):
    u = np.abs(x)
    sg = np.tanh(x / 7.1)
    front = smooth((-y + 6) / 53)
    chin = bell((z + 66) / 20) * bell(u / 32) * front
    ramus = smooth((u - 15) / 36) * bell((z + 39) / 25) * smooth((33 - y) / 45)
    brow = bell((u - 29) / 23) * bell((z - 53) / 10) * front
    cheek = bell((u - 41) / 22) * bell((z - 2) / 27) * front
    pad = bell((u - 40) / 24) * bell((z + 20) / 25) * front
    eye = bell((u - 31) / 18) * bell((z - 37) / 14) * front
    tear = bell((u - 26) / 18) * bell((z - 30 - (u - 30) * 0.1) / 3.3) * front
    root = bell(u / 12) * bell((z - 16) / 27) * front
    nares = bell((u - 12) / 8) * bell((z + 6) / 12) * front
    tip = bell(u / 13) * bell(z / 13.3) * front
    wing = bell((u - 17 + 0.27 * (z + 6)) / 3.8) * bell((z + 6) / 9) * front
    nose2 = bell((u - 7) / 4) * bell((z + 10) / 3.4) * front
    corner = bell((u - 19.7) / 9.8) * bell((z + 42) / 13) * front
    mouth = bell((z + 41) / 15) * bell(u / 26) * front
    # wide lower jaw, chin projection, chin height, cheek fullness, eye opening,
    # canthus, brow, radix, nostril width, tip, lip separation, lip corner, commissure width.
    jaw, profile, cj, buccal, opening, canthus, ridge, bridge, basal, dist, gap, sm, w = {
        "M01": (-1.5, 2.8, 1.8, -0.84, -0.041, 0.29, 0.45, -0.9, 1.23, -1.78, 0.48, 0.32, 2.56),
        "M02": (0.4, 1.3, 0.61, 1.35, -0.092, 0.97, 1.4, -1.0, -1.7, -2.3, 0.43, 1.67, 0.16),
        "M03": (-1.42, 1.5, 2.37, -1.24, -0.017, 0.31, 0.38, 1.57, 1.69, 1.48, 0.54, 0.82, 3.12),
        "M04": (0.54, 0.61, 1.44, 0.93, -0.013, -0.37, 0.47, 0.12, -1.36, 1.99, 0.49, 2.062, 2.4),
        "M05": (0.21, 3.48, 1.62, -1.85, -0.086, -0.68, 2.11, 0.64, -0.17, -1.21, 0.23, -1.01, 1.38),
    }[role.code]
    # Chin and masseter. An indent at the corners of the mouth rolls into the cheek.
    dx = sg * (jaw * ramus + 0.57 * buccal * pad + w * corner + 0.674 * cheek)
    dz = -cj * chin + sm * corner * (0.88 - 0.22 * sg) + 0.32 * pad
    dy = -profile * chin - buccal * pad + 0.93 * pad - 0.88 * cheek
    dy += 1.11 * bell((z + 53) / 6) * bell(u / 18) * front + 0.322 * sg * chin
    dy -= 1.01 * bell((u - 26) / 12) * bell((z + 48) / 12) * front
    dy += 0.44 * corner + 0.62 * bell((u - 26 + 0.26 * (z + 42)) / 4.8) * bell((z + 30) / 19) * front
    # Bridge, tip, ala and the transition along the nostril.
    dx += sg * (basal * nares + 0.49 * tip)
    dy += -bridge * root - dist * tip - 0.57 * nares + 0.52 * wing + 0.63 * nose2
    dz -= 0.98 * nares + 0.85 * tip - 0.67 * nose2
    # Shape a softly closed, lightly asymmetric vermilion.
    center = z + 42.49 - 0.04 * bell((u - 5) / 5) - 0.03 * u
    upper = bell((center - 6.6) / 5.4) * bell(u / 20) * front
    lower = bell((center + 6.7) / 5.5) * bell(u / 16) * front
    phil = bell((z + 25) / 7.72) * front
    dy += 1.69 * upper - 1.71 * lower - 0.38 * mouth
    dy += 1.06 * phil * bell(u / 3.1) - 0.77 * phil * bell((u - 4.15) / 3.6)
    dz += 0.807 * bell((u - 4.3) / 4) * upper - 0.58 * bell(u / 3.76) * upper
    dz -= gap * np.tanh(center / 0.95) * bell(center / 6) * bell(u / 21) * front
    dz += (
        front
        * bell(center / 10)
        * (0.63 * bell((u - 6) / 5.15) - 0.38 * bell(u / 4.17) - 0.35 * bell((u - 13.5) / 4.8))
    )
    dz -= 0.418 * corner * bell(center / 4)
    # Wider lower third and a quiet hollow beneath the lower lip.
    dy += 0.71 * upper - 0.88 * lower + 1.39 * bell((z + 58) / 6) * bell(u / 17) * front
    dy -= 0.97 * chin + 0.77 * corner + 0.87 * bell((u - 41) / 19) * bell((z + 13) / 19) * front
    dx += sg * (0.853 * ramus + 0.76 * mouth + 0.76 * chin)
    dz += 0.507 * sg * mouth
    dy += 0.46 * mouth * bell(u / 3.98)
    # Gentle arch at the centre of the lower lid, arc sloping towards both canthi.
    dz += eye * (canthus * (u - 30) / 13.1 + opening * (z - 37))
    dz -= 0.312 * tear
    dy -= ridge * brow + 0.43 * tear
    dy += (
        0.53 * eye + 0.61 * bell((u - 26.4) / 13) * bell((z - 23.4 - (u - 24) * 0.194) / 3.91) * front
    )
    smilelift = max(0, sm - 0.2)
    dz += 0.335 * smilelift * cheek + 0.134 * smilelift * eye
    dy -= 0.37 * smilelift * cheek
    return dx, dy, dz


def scalp(p):
    from grooms import line

    x, y, z = p.T
    theta = np.arctan2(x, 0.001 - y)
    elev = np.arctan2(np.sqrt(x * x + (y - 0.001) ** 2), z - 0.048)
    return smooth((line(theta) - elev - 0.097) / 0.172) * smooth((z + 0.04) / 0.03)


def pigment(g, actor, c, body, p):
    x, y, z = (p * 1000).T
    u = np.abs(x)
    ft = smooth((-y - 31) / 37)
    lip = bell((z + 33.7) / 7.2) * bell(u / 22) * ft
    socket = bell((u - 28) / 16) * bell((z - 33.4 - 0.134 * (u - 24)) / 6.2) * ft
    neck = bell((z + 59) / 27) * smooth((-y - 12) / 51) * (1.0 - lip)
    att(body, "发根与眼下", np.stack([scalp(p), socket, neck], 1))
    base, trough, jaw = g.xyz(g.attr("发根与眼下"))
    t = g.attr()
    # A soft root tint is confined to the inside of the hairline.
    mottle = g.noise(t, 173, 4, 0.59)
    if actor.code in ["M01", "M02"]:
        c = g.dye(c, (0.029, 0.025, 0.027), g.mul(base, 0.987))
    else:
        c = g.dye(c, (0.08, 0.073, 0.078), g.mul(base, 0.73))
    c = g.dye(c, (0.82, 0.721, 0.687), g.mul(trough, 0.287))
    c = g.dye(
        c, (0.72, 0.775, 0.83), g.mul(jaw, 0.357 if actor.code in ["M01", "M02", "M05"] else 0.14)
    )
    c = g.dye(c, g.range(mottle, 0.13, 0.74, 0.83, 1.053), 0.51)
    return c
