import bpy, math, sys
def neu(w=720,h=1280,smp=10):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render
    r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=smp; c.use_denoising=True; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
    r.resolution_x=w; r.resolution_y=h; r.use_persistent_data=True; r.threads_mode='AUTO'; s.view_settings.view_transform='Standard'; r.image_settings.file_format='JPEG'; r.image_settings.quality=94
    return s
def mat(n,rgb,rough=.32,coat=.5,emit=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*[(x/255)**2.2 for x in rgb],1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    return m
def welt(s,hell,strength,kamera):
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear()
    o=t.nodes.new('ShaderNodeOutputWorld'); a=t.nodes.new('ShaderNodeBackground'); b=t.nodes.new('ShaderNodeBackground'); mx=t.nodes.new('ShaderNodeMixShader'); lp=t.nodes.new('ShaderNodeLightPath')
    a.inputs[0].default_value=(*hell,1); a.inputs[1].default_value=strength; b.inputs[0].default_value=(*kamera,1); b.inputs[1].default_value=1
    t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(a.outputs[0],mx.inputs[1]); t.links.new(b.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
def licht(s,loc,ziel,groesse,watt,farbe=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=groesse; l.energy=watt; l.color=farbe; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=loc; schau(o,ziel); return o
def schau(o,z):
    from mathutils import Vector
    o.rotation_euler=(Vector(z)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
def kamera(s,loc,ziel,lens):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=loc; schau(o,ziel); c.lens=lens; c.sensor_fit='HORIZONTAL'; s.camera=o; return o
def smooth(me):
    for p in me.polygons: p.use_smooth=True
