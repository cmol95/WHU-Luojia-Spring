"""Campus scene assembler and photographic resection tests."""
from geo import *
import cine,mats,dorm
sys.path.insert(0,str(ROOT/'reference'/'geography'))
import whu_geo as wg
REF=json.loads((ROOT/'reference'/'geography'/'camera_refs.json').read_text('utf8'))['cameras']
CANDIDATES=json.loads((ROOT/'reference'/'geography'/'trial_cameras.json').read_text('utf-8-sig'))['cameras']
for photo in ('club_camera.json','civic_cameras.json','lake_cameras.json','walk_cameras.json','museum_cameras.json','library_cameras.json','fifth_cameras.json','residence_cameras.json','guiyuan_cameras.json','north_cameras.json','athletic_cameras.json','science_cameras.json','administration_cameras.json','track_cameras.json','meiyuan_cameras.json','snow_cameras.json'):
    extra=ROOT/'reference'/'geography'/photo
    if extra.exists():REF.update(json.loads(extra.read_text('utf8'))['cameras'])
for key in ('cc13','cc42','cc11','cc58','cc62','cc66'):REF[key+'r']=CANDIDATES[key].copy()
_oblique=ROOT/'reference'/'geography'/'overlook_camera.json'
if _oblique.exists():REF['cjn']=json.loads(_oblique.read_text('utf8'))
_east=ROOT/'reference'/'geography'/'east_cameras.json'
if _east.exists():REF.update(json.loads(_east.read_text('utf8'))['cameras'])
CLG=ROOT/'reference'/'geography'/'college_cameras.json'
if CLG.exists():
    for key,val in json.loads(CLG.read_text('utf8'))['cameras'].items():REF[key+'r']=val
FIT={'cc66r':(-.50926,2.2432,1.54361,1.16515,22.48138,99.0322),'cc42r':(.3657,44.8687,14.8203,182.31318,-18.31695,27.647),'cc11r':(-.239,38.18,12.475,178.105,-1.35,32.98)}
def rephoto(code,where='摄影测量 / 复核'):
    item=REF[code]
    cam=cine.camera(code+' '+item['label'],item['lens_mm_sensor_36_horizontal'],None,where)
    cam.matrix_world=Matrix(item['camera_world_matrix'])
    if item.get("shift_y"):cam.data.shift_y=item["shift_y"]
    if code in FIT:
        x,y,z,pan,tilt,lens=FIT[code]
        p=v(x,y,z);t=p+v(sin(radians(pan)),cos(radians(pan)),math.tan(radians(tilt)))*20
        cine.aim(cam,p,t,lens=lens)
    cam['source']=item.get('source_url','');cam['grade']=item.get('grade','trial')
    s=bpy.context.scene
    s.render.resolution_x,s.render.resolution_y=item['image_px']
    return cam
def test_views(tag,views,samples=14,width=1140,override=None):
    s=bpy.context.scene;dest=ROOT/'review'/tag
    dest.mkdir(parents=True,exist_ok=True)
    for key in views:
        cine.set_quality(width,samples,False)
        if key in REF:
            cam=rephoto(key)
            w,h=REF[key]['image_px'];k=min(width/w,1550/h)
            s.render.resolution_x=round(k*w);s.render.resolution_y=round(k*h)
        else:
            cam=cine.camera(key,35,7)
            p,t,l=override[key]
            cine.aim(cam,p,t,lens=l)
        s.camera=cam
        s.render.filepath=str(dest/(key+'.png'))
        bpy.ops.render.render(write_still=True)
        print('REPHOTO',s.render.filepath,flush=True)
def run(args):
    mode=args[0]
    s=bpy.context.scene
    if mode=='campus_master':
        import world_master
        return world_master.build()
    if mode in ('build','study','candidate'):
        import unit
        return unit.assemble(args)
    raise ValueError('只支持 build 和 campus_master')
