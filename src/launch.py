"""Start a clean, one-command Blender instance via the upstream MCP for Blender server."""
import os,sys,subprocess,socket,asyncio,time,hashlib,json,shutil,tempfile
from pathlib import Path
from importlib.util import find_spec
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'build'/'logs'
LOG.mkdir(exist_ok=True,parents=True)
def blender():
    return os.getenv('BLENDER_EXE') or shutil.which('blender') or 'blender'
async def control(env,code):
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    conf=StdioServerParameters(command=sys.executable,args=['-m','blender_mcp'],env=env)
    with open(LOG/'mcp_server.log','a',encoding='utf8') as log:
        async with stdio_client(conf,errlog=log) as (r,w), ClientSession(r,w) as cli:
            handshake=await cli.initialize()
            response=await cli.call_tool('execute_blender_code',{'code':code})
            out='\n'.join(i.text for i in response.content if hasattr(i,'text'))
            print(handshake.serverInfo.name,handshake.serverInfo.version,out,flush=True)
            if response.isError or 'LUOJIA_READY' not in out:raise RuntimeError(out)
            with (LOG/'mcp.jsonl').open('a',encoding='utf8') as f:
                print(json.dumps(dict(local_time=time.strftime('%Y-%m-%dT%H:%M:%S'),server=handshake.serverInfo.name,version=handshake.serverInfo.version,tool='execute_blender_code',code=code,result=out),ensure_ascii=False),file=f)
def run(args):
    code=('import bpy,hub\n'
        's=bpy.context.scene\n'
        's.unit_settings.system="METRIC"\ns.unit_settings.scale_length=1.0\n'
        's.render.fps=24\ns.render.fps_base=1.0\n'
        's["production"]="又到珞珈春"\n'
        f'bpy.app.driver_namespace["luojia_dispatch"]=hub.prepare({repr(args)})\n'
        'print("LUOJIA_READY",bpy.app.version_string,s.render.fps,s.unit_settings.system)')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=str(sock.getsockname()[1])
    ready=LOG/('local'+port+'.tmp')
    ready.unlink(missing_ok=True)
    addon=Path(find_spec('blender_mcp').origin).parent/'bundled'/'addon.py'
    env=dict(os.environ,PYTHONUTF8='1',BLENDER_HOST='127.0.0.1',BLENDER_PORT=port,
        LJ_READY=str(ready),LJ_ADDON=str(addon),LJ_DIGEST=hashlib.sha256(code.encode('utf8')).hexdigest(),
        DISABLE_TELEMETRY='1',BLENDER_MCP_DISABLE_TELEMETRY='1',BLENDERMCP_NO_UPDATE_CHECK='1',
        BLENDERMCP_ADDONS_DIR=str(ROOT/'.tools'/'addons'))
    cmd=[blender(),'-b','--factory-startup','--disable-autoexec','--python-exit-code','17','-P',str(ROOT/'src'/'mcp_headless.py')]
    p=subprocess.Popen(cmd,env=env,cwd=ROOT)
    try:
        t=time.time()
        while not ready.exists():
            if p.poll()!=None:raise RuntimeError('Blender startup failed')
            if time.time()-t>90:raise TimeoutError('Blender startup timed out')
            time.sleep(.1)
        asyncio.run(control(env,code))
        return p.wait()
    finally:
        if p.poll() is None:
            p.terminate()
            p.wait()
        ready.unlink(missing_ok=True)
if __name__=='__main__':sys.exit(run(sys.argv[1:]))
