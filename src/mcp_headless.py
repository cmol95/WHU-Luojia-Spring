"""Single-use local running Blender MCP addon. Only accepts one exact, locally selected operation."""
import bpy,os,sys,time,hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
spec=importlib.util.spec_from_file_location("luojia_mcp_addon",os.environ["LJ_ADDON"])
addon=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=addon
spec.loader.exec_module(addon)
def digest(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
class LocalFilmSession(addon.BlenderMCPServer):
    def run_with_manual_dispatch(self):
        # No UI timer service in background Blender. The main loop below drains
        # the addon's queue instead, still on Blender's main thread.
        import socket,threading
        self.socket=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.socket.bind((self.host,self.port))
        self.socket.listen(1)
        self.running=True
        self.server_thread=threading.Thread(target=self._server_loop,args=(self.socket,),daemon=True)
        self.server_thread.start()
    def execute_command(self, command):
        op=command.get('type')
        if op=='get_telemetry_consent':
            return {'status':'success','result':{'consent':False}}
        if op in ('get_addon_info','ping','get_scene_info','get_polyhaven_status') or (op=='execute_code' and digest(command.get('params',{}).get('code',''))==os.environ.get('LJ_DIGEST')):
            return super().execute_command(command)
        return {'status':'error','message':'This isolated renderer only accepts the selected film command.'}
server=LocalFilmSession('127.0.0.1',int(os.environ['BLENDER_PORT']))
server.run_with_manual_dispatch()
path=Path(os.environ['LJ_READY'])
loop_start=time.time()
try:
    path.write_text('ready',encoding='utf8')
    while 'luojia_dispatch' not in bpy.app.driver_namespace:
        if time.time()-loop_start>90:raise TimeoutError('MCP client did not connect')
        server._drain_command_queue()
        time.sleep(.02)
    dispatch=bpy.app.driver_namespace.pop('luojia_dispatch')
    for _ in range(12):
        time.sleep(.02)
        server._drain_command_queue()
        if not server._clients:break
finally:
    # Let accept() expire on the original socket before closing it on Windows.
    server.running=False
    server.server_thread.join(timeout=1.3)
    server.stop()
    path.unlink(missing_ok=True)
# Heavy GPU tasks run in the same Blender process after the MCP socket is closed.
dispatch()
