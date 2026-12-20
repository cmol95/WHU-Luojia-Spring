from pathlib import Path
import os, sys, math, bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as M, Euler
from math import radians as r, pi, cos, sin, exp

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "assets/cast"


def scene():
    return bpy.context.scene


def view():
    bpy.context.view_layer.update()


def log(*a):
    print("P2", *a, flush=True)


def rot(x=0, y=0, z=0):
    return Euler(tuple(map(r, (x, y, z))), "XYZ").to_matrix().to_4x4()


def coords(o):
    if o.type == "CURVES":
        p = np.zeros((len(o.data.points), 3), "f")
        o.data.attributes["position"].data.foreach_get("vector", p.ravel())
        return p
    p = np.zeros((len(o.data.vertices), 3), "f")
    o.data.vertices.foreach_get("co", p.ravel())
    return p


def setcoords(o, p):
    d = np.ascontiguousarray(p, dtype=np.float32).ravel()
    if o.type == "CURVES":
        o.data.attributes["position"].data.foreach_set("vector", d)
        o.data.update_tag()
    else:
        o.data.vertices.foreach_set("co", d)
        o.data.update()


def xform(p, T):
    a = np.array(T)
    return p @ a[:3, :3].T + a[:3, 3]


def motion(o, a):
    p = o.shape_key_add(name=a[0], from_mix=False)
    p.data.foreach_set("co", np.ascontiguousarray(a[1], dtype="f").ravel())
    return p


def H(a):
    return a.matrix_world @ a.pose.bones["head"].matrix @ rot(-90)


def R(a):
    return a.data.bones["head"].matrix_local @ rot(-90)


def srgb(x):
    if type(x) == str:
        x = tuple(int(x[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(t / 12.92 if t < 0.04045 else ((t + 0.055) / 1.055) ** 2.4 for t in x)


def basic(name, c, rough=0.5, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    if isinstance(c, str):
        c = srgb(c)
    bs.inputs[0].default_value = (*c, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    return m


def bind(o, a, offset=None, bone="head"):
    o.parent = a
    o.parent_type = "BONE"
    o.parent_bone = bone
    o.matrix_parent_inverse = M.Identity(4)
    o.matrix_basis = (
        M.Translation((0, -a.data.bones[bone].length, 0))
        @ rot(-90)
        @ (offset if offset is not None else M.Identity(4))
    )
    o["p2_link"] = bone
    return o
