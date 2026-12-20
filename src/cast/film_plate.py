"""The S13 sequence and the S45 print use the same image on frame 42."""

from common import *
import json, hashlib

P = D / "screen"
W, HGT = 1104, 690
files = [P / f"s{f:04}.png" for f in range(1, 61)]


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def report(n):
    info = json.loads((ROOT / "recipes/upgrade.json").read_text("utf8"))["files"]
    check = files if n == 13 else [files[41]]
    for item in check:
        expected = info[item.relative_to(ROOT).as_posix()]["sha256"]
        if sha(item) != expected:
            raise ValueError("手机底片校验失败 " + item.name)
    return info[files[41].relative_to(ROOT).as_posix()]["sha256"]


def load_in(s, n):
    assert n in (13, 45)
    result = report(n)
    start = "手机取景" if n == 13 else "早晨的取景框"
    mat = next(m for m in bpy.data.materials if m.name.startswith(start))
    node = next(
        k
        for k in mat.node_tree.nodes
        if k.type == "TEX_IMAGE" and k.image and "live06" in k.image.filepath
    )
    p = files[(0 if n == 13 else 41)]
    original = node.image
    img = bpy.data.images.load(str(p), check_existing=False)
    img.colorspace_settings.name = original.colorspace_settings.name
    # Changing source to a sequence releases the single-frame cache until the next scene evaluation.
    assert tuple(img.size) == (W, HGT) and int(img.depth) >= 48, (img.name, img.size[:], img.depth)
    img.source = "SEQUENCE" if n == 13 else "FILE"
    node.image = img
    if n == 13:
        node.image_user.frame_duration = 60
        node.image_user.frame_start = 1
        node.image_user.frame_offset = 0
        node.image_user.use_auto_refresh = True
        node.image_user.use_cyclic = False
    assert bpy.path.abspath(img.filepath) == str(p)
    if n == 13:
        for frame in range(1, 61):
            s.frame_set(frame)
            view()
            node_eval = mat.evaluated_get(bpy.context.evaluated_depsgraph_get()).node_tree.nodes[
                node.name
            ]
            actual = Path(img.filepath_from_user(image_user=node_eval.image_user))
            assert node_eval.image_user.frame_current == frame and actual.samefile(files[frame - 1]), (
                frame,
                node_eval.image_user.frame_current,
                actual,
            )
            if frame in (1, 30, 42, 60):
                log("CHECK SCREEN", frame, str(actual))
        s.frame_set(30)
    s.frame_set(s.frame_current)
    view()
    log("NEW NEGATIVE", n, p.name, img.source, result)
    return "camera-04-" + result[:12]
