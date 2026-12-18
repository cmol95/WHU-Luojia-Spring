"""Water vapour over a metric scene. The antialiased Cycles mist pass includes aperture and shutter.
Compute colour in the scene-linear domain, before AgX. Airlight colours are linear radiance."""
from geo import *
def mist(start=4,depth=118,amount=.296,colour=(.38,.442,.505),soft=.0,night=False,filter_mist=0):
    s=bpy.context.scene
    w=s.world.mist_settings;w.use_mist=True
    w.start=start;w.depth=depth;w.falloff='LINEAR';w.intensity=0.
    s.view_layers[0].use_pass_mist=True
    g=bpy.data.node_groups.new('空气透视 / '+s.name,'CompositorNodeTree')
    s.compositing_node_group=g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    def node(key,label,x,y):
        ob=g.nodes.new(key);ob.location=(x,y);ob.label=label;return ob
    def out(a,b):g.links.new(a,b)
    raw=node('CompositorNodeRLayers','真实景深 · 水汽距离',-720,120)
    raw.scene=s
    if 'Mist' not in raw.outputs:
        s.view_layers[0].update_render_passes()
    atten=node('ShaderNodeMath','消光系数',-451,-164);atten.operation='MULTIPLY';atten.use_clamp=True
    mask=raw.outputs['Mist']
    if filter_mist:
        denoise=node('CompositorNodeDenoise','只处理距离遮罩',-420,-398)
        out(mask,denoise.inputs[0])
        blend=node('CompositorNodeBilateralblur','保留树梢和屋檐边缘',-150,-379)
        blend.inputs['Size'].default_value=int(filter_mist)
        blend.inputs['Threshold'].default_value=.031
        out(raw.outputs['Image'],blend.inputs['Determinator'])
        out(denoise.outputs[0],blend.inputs[0])
        mask=blend.outputs[0]
    out(mask,atten.inputs[0]);atten.inputs[1].default_value=amount
    fog=node('ShaderNodeMix','前景保留反差',-222,120);fog.data_type='RGBA';fog.blend_type='MIX'
    out(atten.outputs[0],fog.inputs[0]);out(raw.outputs['Image'],fog.inputs[6])
    fog.inputs[7].default_value=tuple(colour)+(1.,)
    render=fog.outputs[2]
    if soft:
        halo=node('CompositorNodeGlare','亮部渗光',.0,120)
        halo.inputs['Type'].default_value='Fog Glow'
        halo.inputs['Quality'].default_value='Medium'
        halo.inputs['Strength'].default_value=soft
        halo.inputs['Saturation'].default_value=.753
        halo.inputs['Threshold'].default_value=.726 if night else 1.27
        halo.inputs['Size'].default_value=.242
        out(render,halo.inputs['Image']);render=halo.outputs[0]
    target=node('NodeGroupOutput','胶片',298,120)
    out(render,target.inputs[0]);s.render.use_compositing=True
    return g
