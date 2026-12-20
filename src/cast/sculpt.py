"""Metric facial landmarks and expression transfer. Skin, eyes and accessories use the same warp."""

from common import *
from functools import lru_cache


def sat(x):
    return np.clip(x, 0, 1)


def smooth(x):
    t = sat(x)
    return t * t * (3 - 2 * t)


def bell(x):
    return np.exp(-x * x)


def uvwarp(p, actor, part=""):
    w, d, h, jaw, chin, nw, nd, gap, cant, lip, cheek, mouth = actor.shape
    if actor.code == "F01":
        return p.copy()
    m = float(actor.male)
    q = p * 1000.0
    x, y, z = q.T
    u = np.abs(x)
    sg = np.tanh(x / 13)
    if part.startswith(("Hair", "Wisps")):
        return p * np.array((w, d, h))
    front = smooth((-y + 3) / 54)
    lower = smooth((-z + 8) / 58)
    bone = bell((z + 36) / 38) * smooth((u - 14) / 35) * smooth((68 - u) / 17) * smooth((26 - y) / 43)
    malar = bell((u - 46) / 18) * bell((z - 5) / 21) * front
    cheekpad = bell((u - 41) / 20) * bell((z + 9) / 29) * front
    mouthzone = front * bell((z + 28) / 12) * bell(u / 34)
    nose = bell(u / 15) * bell((z + 2) / 13) * front
    bridge = bell(u / 10) * bell((z - 14) / 28) * front
    eye = front * bell((z - 35) / 23) * bell((u - 32) / 28)
    orbit = front * bell((z - 53) / 13) * bell((u - 31) / 27)
    jawfront = smooth((-y - 23) / 49) * lower
    dx = sg * (
        jaw * (bone * 0.92 + 0.47 * jawfront * bell((u - 23) / 17))
        + cheek * 0.62 * cheekpad
        + 0.33 * m * malar
    )
    dx += sg * front * gap * bell((z - 32) / 31) * bell((u - 29) / 30)
    dx += sg * nw * bell((u - 12) / 9) * bell((z + 4) / 12) * front
    dx += mouth * front * bell((z + 29) / 17) * bell((u - 20) / 16) * sg
    dy = -nd * (0.9 * nose + 0.61 * bridge) - m * (
        2.88 * orbit + 2.8 * jawfront + 1.9 * malar - 1.4 * eye
    )
    dy += m * 0.75 * bell((u - 35) / 17) * bell((z + 28) / 19) * front
    dy -= cheek * cheekpad + lip * 5.8 * mouthzone
    dy += m * (1.25 * mouthzone - 0.89 * bridge)
    dz = -chin * jawfront + 0.85 * m * malar - 0.75 * m * orbit + lip * mouthzone * (z + 28)
    dz += cant * (u - 27) / 13 * eye + 0.75 * nw * nose
    # Submillimetric facial asymmetry, including ala, vermilion and lower cheek.
    phase = (actor.seed % 51) / 51 * 2 * pi
    dx += front * (
        0.72 * nose * sin(phase)
        + 0.6 * mouthzone * cos(phase)
        + 0.37 * bell((z + 53) / 22) * cos(phase)
    )
    dz += front * (0.8 * mouthzone + 0.44 * eye) * sg * cos(phase)
    # Independent planes of the midface, upper eyelid and chin.
    if not actor.male:
        arch, canthus, zyg, mentum, wing, upperlip, forehead, slim = {
            "F02": (-1.6, -0.75, -1.3, 0.45, -1.2, 1.25, -2.2, 1.0),
            "F03": (0.28, 0.6, 1.35, -2.9, 1.4, -0.75, 1.15, -0.75),
            "F04": (0.45, 1.2, -0.54, 2.35, 0.12, 1.68, 1.9, -0.67),
            "F05": (1.3, -0.6, 2.15, -1.65, -0.65, -0.38, -1.11, 1.52),
            "F06": (-0.7, -1.7, -0.59, 1.74, 1.22, 0.94, -2.32, -0.93),
            "F07": (1.4, -0.45, 0.58, 0.0, 0.8, -0.2, -0.6, 0.3),
        }[actor.code]
        dx += sg * (
            zyg * malar
            + wing * bell((u - 14) / 9) * nose
            + mentum * 0.37 * jawfront
            - slim * bell((u - 46) / 15) * bell((z + 19) / 26) * front
        )
        dy += forehead * front * smooth((z - 49) / 50) - 0.64 * arch * orbit + 0.78 * slim * cheekpad
        dy += upperlip * mouthzone * 0.44 - mentum * jawfront * 0.69 + 0.24 * zyg * malar
        dz += orbit * arch + canthus * bell((u - 45) / 10) * eye - mentum * jawfront
        dz += upperlip * mouthzone + 0.39 * zyg * malar
        dz += 0.3 * canthus * sg * bell((u - 41) / 9) * eye
    # Keep the neck on its original centreline to join the costume.
    neck = smooth((z + 119) / 64) * (1 - front) + front
    a = np.stack(
        [x * (1 + (w - 1) * neck) + dx, y * (1 + (d - 1) * neck) + dy, z * (1 + (h - 1) * neck) + dz],
        -1,
    )
    return a * 0.001


@lru_cache(maxsize=1)
def data():
    return dict(np.load(D / "features.npz"))


def face_pose(actor, slug, blink=0.0, smile=0.0, brow=0.0, stretch=0.0):
    d = data()
    p = d[slug + "_base"].copy()
    delta = d[slug + "_delta"]

    def pair(i, v, asym=0.0):
        if v:
            p[:] += v * ((1 + asym) * delta[i] + (1 - asym) * delta[i + 1])

    if actor.code == "F01":
        p[:] = d[slug + "_25"]
        # Match the approved smiling expression, ease off the wide-eye pose on a blink.
        pair(20, -0.07 - 0.518 * blink)
        pair(16, blink)
    else:
        # Slightly different resting aperture and smile for each role.
        m = float(actor.male)
        pair(18, actor.squint + 0.04 * m)
        pair(28, min(0.36, max(0, 0.061 * (-actor.gaze[0] - 2.5))) * (1.0 - blink))
        pair(24, 0.167 * cos(actor.seed) * (0.98 - blink))
        pair(50, 0.28 * sin(actor.seed * 0.521))
        pair(54, 0.15 * cos(actor.seed * 0.978))
        pair(68, 0.061 * sin(actor.seed * 0.775))
        pair(10, 0.175 * sin(actor.seed * 0.32))
        pair(20, (0.197 - 0.245 * m + 0.07 * sin(actor.seed)) * (1 - blink))
        pair(16, blink)
        pair(12, 0.275 * m + max(0, -actor.brow), 0.06)
        pair(8, max(0, actor.brow), 0.045)
        pair(10, 0.16 * max(0, actor.brow) - 0.09 * m, -0.04)
        pair(66, actor.smile * 0.66, 0.08 * sin(actor.seed))
        pair(74, 0.049 * m + 0.063 * actor.smile)
        pair(60, 0.45 * actor.smile)
        pair(48, 0.26 * m)
        pair(44, 0.095 * m)
        pair(76, 0.07 * m)
        pair(38, 0.14 * sin(actor.seed))
    pair(66, 0.34 * smile, 0.07)
    pair(60, 0.19 * smile)
    pair(8, brow * 0.43, 0.03)
    pair(10, 0.13 * brow)
    pair(74, 0.36 * stretch, 0.06)
    return uvwarp(p, actor, "skin")


def expression(o, actor, slug):
    p = face_pose(actor, slug)
    setcoords(o, p)
    motion(o, ("Basis", p))
    controls = [("眨眼", "blink"), ("嘴角", "smile"), ("眉梢", "brow"), ("唇线", "stretch")]
    for lab, key in controls:
        k = motion(o, (lab, face_pose(actor, slug, **{key: 1})))
        k.value = 0
        if key != "blink":
            k.slider_min = -0.58
        if actor.eyes == "sleep" and key == "blink":
            k.value = 1
    return p


def attach_keys(o, start, end, actor):
    if not o.data.shape_keys:
        return
    b = o.data.shape_keys.key_blocks
    if actor.eyes == "sleep":
        b["眨眼"].value = 1.0
        return
    # 24 fps. A four-frame down-up reflex and low-amplitude changes between poses.
    rng = np.random.default_rng(actor.seed)
    is_test = actor.shot == 0
    f = start + int(rng.integers(29 if is_test else 19, 51 if is_test else 61))
    while f < end - 4:
        if is_test or not (actor.shot in [13, 15, 23, 25, 42] and abs(actor.frame - f) < 8):
            for t, v in (
                (-3, 0),
                (-2, 0.18),
                (-1, 0.78),
                (0, 1),
                (1, 0.84),
                (2, 0.42),
                (3, 0.13),
                (5, 0),
            ):
                b["眨眼"].value = v
                b["眨眼"].keyframe_insert("value", frame=f + t)
        if is_test and f <= 60:
            f = 96 + int(rng.integers(0, 17))
        else:
            f += int(rng.integers(64, 133))
    for part, amplitude in [("嘴角", 0.13), ("眉梢", 0.136), ("唇线", 0.07)]:
        for t in list(range(start, end, 19)) + [end]:
            b[part].value = float(rng.uniform(-amplitude * 0.58, amplitude))
            b[part].keyframe_insert("value", frame=t)
