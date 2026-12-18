"""Direct invocation of the same Blender builder used by the optional MCP session."""
from pathlib import Path
import sys
import os

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import hub

args = sys.argv[sys.argv.index('--')+1:]
os.environ['LJ_GENERATED']='1'
if not args or args[0] not in ('campus_master','build'):
    raise ValueError('请从 film.py rebuild 启动生成器')
bpy.context.scene['production']='又到珞珈春'
dispatch = hub.prepare(args)
dispatch()
