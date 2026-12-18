"""Blender production entry. Loaded by MCP or in background by a job runner."""
import bpy,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def prepare(args):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    s=bpy.context.scene
    s.name='珞珈 / '+' '.join(args[:2])
    s.render.engine='CYCLES'
    return lambda:run(args)
def run(args):
    import film
    film.main(args)
