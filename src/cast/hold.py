from common import *
import actors


def shoulder(player, role):
    rolecode = role.code
    spec = player.spec
    man = rolecode == "M01"
    scale = spec.stature / 1.73

    def at(f, t, h, pose):
        s = ".R"
        chest, q = pose["chest"]

        def v(*p):
            return V(p)

        def j(n):
            return player.rest[n + s][0]

        def bone(n, point, Q):
            pose[n + s] = point.copy(), Q.copy()

        # Palm lies across the strap. Its base is below the high buckle on the webbing.
        # Position comes from the same animated chest as the backpack.
        delta = 0.0037 * sin(f * 0.167 + role.seed) + 0.0018 * cos(f * 0.086)
        thick = -0.22 if man else -0.20
        wrist = chest + q @ (
            v(0, 0.009 if man else -0.005, 0)
            + v(-0.214 if man else -0.203, thick, 0.185 + delta) * scale
        )
        sho = pose["arm.R"][0]
        A, B, C = j("arm"), j("fore"), j("palm")
        elbow, wrist = actors.ik(A, B, C, sho, wrist, q @ v(-0.85, 0.129, -0.595))
        for name, start, end, u, v0 in [("arm", sho, elbow, A, B), ("fore", elbow, wrist, B, C)]:
            old = pose[name + s][1]
            u0 = old @ (v0 - u)
            r = u0.rotation_difference(end - start)
            bone(name, start, r @ old)
        bias = 0.016 * sin(f * 0.108 + role.seed)
        axis = q @ v(0.772, -0.177, 0.608 + bias).normalized()
        thumb = q @ v(-0.614, 0.047, 0.772 + bias).normalized()
        base = actors.align(j("finger3-1") - C, axis, j("finger2-1") - j("finger5-1"), thumb)
        bone("palm", wrist, base)
        for name in ("digits", "thumb"):
            bone(name, wrist + base @ (j(name) - C), base)
        dirs = {1: [(-0.071, 0.012, 0.937), (0.328, 0.315, 0.881), (0.844, 0.666, 0.111)]}
        for i in range(2, 6):
            a = 0.299 - 0.015 * (i - 2)
            f = 0.145 if i in (2, 5) else 0.0
            dirs[i] = [
                (0.852, 0.115 + f * 0.29, a),
                (0.402 + f, 0.543, a * 0.216),
                (-0.254 + f, 0.659, -0.159),
            ]
        for i in range(1, 6):
            origin = wrist + base @ (j(f"finger{i}-1") - C)
            for k, vec in enumerate(dirs[i], 1):
                name = f"finger{i}-{k}"
                rest = player.rest[name + s][1] - j(name)
                dest = q @ V(vec).normalized()
                ori = (base @ rest).rotation_difference(dest) @ base
                bone(name, origin, ori)
                origin = origin + ori @ rest

    return at
