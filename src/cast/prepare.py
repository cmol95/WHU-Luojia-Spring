"""Blender 5.2 entry. Replace the character meshes on an existing action or open a fitted copy."""

from pathlib import Path
import json
import os
import sys
import shutil
import uuid
import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "src")]
import film_cast
from film_stage import fit_shot


def validate(s, n):
    if s.get("cast_shot") != n or s.get("cast_edition") != "sources-v2":
        raise RuntimeError(f"S{n:02d} 不是人物版的镜头副本")
    f, people, _, _ = film_cast.unpack(n)
    if s.get("cast_slots") != len(people):
        raise RuntimeError("出镜表发生了变化，请从基础场景重新装配")
    for uid, rig, keep in people:
        arm = s.objects.get(rig)
        if arm is None or arm.get("performer") != uid or arm.type != "ARMATURE":
            raise RuntimeError(f"请检查动作位 {rig} 和人物 {uid}")
    if s.render.fps != 24 or not s.camera:
        raise RuntimeError("请检查帧率和相机")
    print(f"S{n:02d} · 人物 {len(set(x[0] for x in people))} 位 · 动作位 {len(people)} 个", flush=True)


def save_fitted(s, n, audit, replace):
    dest = ROOT / "shots" / f"S{n:02d}.cast.blend"
    if dest.is_symlink() or dest.parent.resolve() != ROOT / "shots":
        raise ValueError("人物场景请使用普通目录")
    if dest.exists() and not replace:
        raise FileExistsError(f"{dest.name} 已存在。请先另存修改，如需重做请加 --replace")
    note = bpy.data.texts.new("人物 · 来源与修改.txt")
    note.write((ROOT / "docs/人物署名.txt").read_text("utf8"))
    cast = bpy.data.texts.new("人物 · 这个镜头.json")
    cast.write(json.dumps(audit, ensure_ascii=False, indent=2))
    for img in bpy.data.images:
        if img.library or not img.filepath or img.source not in {"FILE", "SEQUENCE"}:
            continue
        if img.packed_file:
            # Keep packed assets local to this shot, even when moved to another workstation.
            if img.name.startswith("WHU-1893"):
                raise ValueError("请使用公开版的校徽安装位")
            img.filepath_raw = "//packed/" + Path(img.filepath).name
            for p in img.packed_files:
                p.filepath = img.filepath
        else:
            file = Path(bpy.path.abspath(img.filepath)).resolve()
            if not file.is_relative_to(ROOT) or not file.is_file():
                raise FileNotFoundError(file)
            img.filepath_raw = bpy.path.relpath(str(file), start=str(dest.parent))
    s.render.filepath = f"//../build/blender/S{n:02d}.cast/"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    temp = dest.with_name(f".{dest.stem}-{uuid.uuid4().hex}.blend")
    try:
        result = bpy.ops.wm.save_as_mainfile(
            filepath=str(temp), compress=True, relative_remap=False, copy=True
        )
        if "FINISHED" not in result or not temp.is_file():
            raise IOError(dest)
        if replace:
            os.replace(temp, dest)
        else:
            try:
                os.link(temp, dest)
            except FileExistsError:
                raise
            except OSError:
                # Some external disks do not support hard links. Never overwrite an edit.
                with temp.open("rb") as source, dest.open("xb") as output:
                    shutil.copyfileobj(source, output, length=2 << 20)
    finally:
        temp.unlink(missing_ok=True)
    print("人物场景", dest, flush=True)


def main(options):
    sid, mode, *args = options
    n = int(sid[1:])
    if sid != f"S{n:02d}" or n not in film_cast.ALL:
        raise ValueError(sid)
    name = Path(bpy.data.filepath).name
    s = bpy.context.scene
    if mode in ("prepared", "verify"):
        if name != sid + ".cast.blend":
            raise ValueError(name)
        validate(s, n)
        if mode == "verify":
            missing = [
                p
                for p in bpy.utils.blend_paths(absolute=True, packed=False)
                if p and not Path(p).is_file()
            ]
            if missing:
                raise FileNotFoundError(missing[:5])
            return
    else:
        if name not in {sid + ".blend", sid + ".rebuilt.blend"} or mode not in ("save", "render"):
            raise ValueError(name)
        s, audit = fit_shot(n)
        validate(s, n)
        if mode == "save":
            save_fitted(s, n, audit, "--replace" in args)
            return
    import render

    render.run(args)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :])
