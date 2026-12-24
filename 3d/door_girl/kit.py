from lib import *
import glob, addon_utils
addon_utils.enable('io_scene_gltf2')
AS=os.path.expanduser('~/skill-libs/assets'); rnd=random.Random(5)
from mathutils import noise as mn
def bs(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def fset(m,**k):
    for a,v in k.items(): bs(m).inputs[a.replace('_',' ')].default_value=v
_img={}
def img(p,data=False):
    if p not in _img:
        i=bpy.data.images.load(p); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; _img[p]=i
    return _img[p]
def tex(name,size,tint=(1,1,1),bump=.6,rough=1.0,metal=0,world=True,dist=.05,sat=1,var=.35):
    """box-projected Poly Haven material; size = metres per tile"""
    m=principled(name,(.5,.5,.5)); nt=m.node_tree; N=nt.nodes; L=nt.links; b=bs(m); d=f'{AS}/tex/{name}'
    g=N.new('ShaderNodeNewGeometry') if world else N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size,)*3; L.new(g.outputs['Position' if world else 'Object'],mp.inputs[0])
    def T(f,data):
        t=N.new('ShaderNodeTexImage'); t.image=img(f'{d}/{f}.jpg',data); t.projection='BOX'; t.projection_blend=.25; L.new(mp.outputs[0],t.inputs[0]); return t
    c=T('Diffuse',False); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L.new(c.outputs[0],hs.inputs['Color'])
    mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=tint; L.new(hs.outputs[0],mu.inputs[0])
    ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.35/size; ns.inputs['Detail'].default_value=5; L.new(g.outputs['Position' if world else 'Object'],ns.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var*.5; L.new(ns.outputs[0],mr.inputs[0])
    m2=N.new('ShaderNodeVectorMath'); m2.operation='SCALE'; L.new(mu.outputs[0],m2.inputs[0]); L.new(mr.outputs[0],m2.inputs['Scale']); L.new(m2.outputs[0],b.inputs['Base Color'])
    r=T('Rough',True); rm=N.new('ShaderNodeMath'); rm.operation='MULTIPLY'; rm.use_clamp=True; rm.inputs[1].default_value=rough; L.new(r.outputs[0],rm.inputs[0]); L.new(rm.outputs[0],b.inputs['Roughness'])
    h=T('Displacement',True); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist*size; L.new(h.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Metallic'].default_value=metal; return m
LIB=bpy.data.collections.new('lib')
def model(n):
    """import once; returns {name: mesh object} kept out of the scene"""
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{AS}/model/{n}/{n}.gltf'); new=[o for o in bpy.data.objects if o not in old]; r={}
    for o in new:
        if o.type=='MESH':
            mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw; r[o.name]=o
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
    return r
def inst(o,loc,rz=0,s=1,rx=0,ry=0,parent=None):
    q=bpy.data.objects.new('i',o.data); col.objects.link(q); q.location=loc; q.rotation_euler=(rx,ry,rz); q.scale=(s,)*3 if not hasattr(s,'__len__') else s; q.parent=parent; return q
def world(h,strength,rot=0,cam_strength=None,tint=(1,1,1)):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes; L=nt.links; bg=next(q for q in N if q.type=='BACKGROUND')
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rot); L.new(tc.outputs['Generated'],mp.inputs[0]); e=N.new('ShaderNodeTexEnvironment'); e.image=img(f'{AS}/hdri/{h}.hdr',True); e.image.colorspace_settings.name='Linear Rec.709'; L.new(mp.outputs[0],e.inputs[0])
    mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=tint; L.new(e.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],bg.inputs[0])
    lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMapRange'); mx.inputs[3].default_value=strength; mx.inputs[4].default_value=strength if cam_strength is None else cam_strength; L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(mx.outputs[0],bg.inputs[1]); return w
def sun(e,c,elev,az,ang=.02):
    l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.color=c; l.angle=ang; o=bpy.data.objects.new('sun',l); col.objects.link(o)
    d=Vector((math.cos(elev)*math.sin(az),math.cos(elev)*math.cos(az),math.sin(elev))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def aim(loc,to,sx,sy,c,p,par=None,vis=False): o=area(loc,(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(),sx,sy,c,p,par); o.visible_camera=vis; return o
def spot(loc,to,ang,c,p,soft=.3,blend=.4):
    l=bpy.data.lights.new('s','SPOT'); l.energy=p; l.color=c; l.spot_size=ang; l.spot_blend=blend; l.shadow_soft_size=soft; o=bpy.data.objects.new('s',l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def glow(name,c,s,ax='Z',pw=2.0,lo=0,hi=1):
    """soft light shaft: brightest where the surface faces the camera, fades along object Z (generated 0..1)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); ad=N.new('ShaderNodeAddShader'); tr=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*c,1)
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L.new(lw.outputs['Facing'],inv.inputs[1]); p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=pw; L.new(inv.outputs[0],p.inputs[0])
    tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=lo; mr.inputs[4].default_value=hi; L.new(sx.outputs[ax],mr.inputs[0])
    ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=3; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(4,4,.25); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],ns.inputs[0])
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; L.new(p.outputs[0],a.inputs[0]); L.new(mr.outputs[0],a.inputs[1]); b=N.new('ShaderNodeMath'); b.operation='MULTIPLY'; L.new(a.outputs[0],b.inputs[0]); L.new(ns.outputs[0],b.inputs[1]); c_=N.new('ShaderNodeMath'); c_.operation='MULTIPLY'; c_.inputs[1].default_value=s*2; L.new(b.outputs[0],c_.inputs[0]); L.new(c_.outputs[0],em.inputs[1])
    L.new(tr.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); L.new(ad.outputs[0],o.inputs[0]); m['str']=1; return m
def person(seed,arm=0,hood=False):
    q=random.Random(seed); p=make_elara(False,0); p['hairm'].hide_render=True; p['hip'].location=(0,0,.955)
    for i,(th,kn) in enumerate(p['legs']): th.rotation_euler=(q.uniform(-.05,.12),.08*(1 if i==0 else -1),0); kn.rotation_euler=(-.08,0,0)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); kids=list(p['el'].children_recursive); mats=[M['coat'],M['pants'],M['skin'],M['hair']]
    for o in kids:
        nm=o.name.split('.')[0]
        if o.type!='MESH' or nm in ('belt','hairm'): continue
        ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); me.transform(p['el'].matrix_world.inverted()@ev.matrix_world)
        if nm=='coatj':
            b2=bmesh.new(); b2.from_mesh(me); bmesh.ops.delete(b2,geom=[v for v in b2.verts if v.co.z<.80 and abs(v.co.x)<.222],context='VERTS'); b2.to_mesh(me); b2.free()
        k={'coatj':0,'head':2,'hand':2}.get(nm,1); n0=len(bm.faces); me.materials.clear(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index=k; f.smooth=True
    # hair cap
    h=loft('hc',[ell(1.60,.075,.075,0,-.035,14),ell(1.68,.092,.10,0,-.02,14),ell(1.76,.09,.106,0,0,14),ell(1.82,.06,.075,0,0,14),ell(1.845,.02,.03,0,0,14)],None,None,sub=1); dg.update(); n0=len(bm.faces); me=bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index=3; f.smooth=True
    me=bpy.data.meshes.new('pp'); bm.to_mesh(me); bm.free()
    for o in kids+[p['el'],h]: bpy.data.objects.remove(o)
    for m in mats: me.materials.append(m)
    return me
CL=[(.35,.30,.22),(.10,.02,.02),(.04,.06,.11),(.45,.42,.38),(.03,.03,.035),(.05,.09,.06),(.22,.10,.03),(.12,.12,.14)]; HA=[(.02,.013,.01),(.09,.04,.015),(.25,.16,.07),(.01,.01,.01)]
def people(n=8):
    base=[person(i) for i in range(3)]; out=[]
    for i in range(n):
        me=base[i%3].copy(); me.materials[0]=principled(f'cl{i}',CL[i%8],.8); me.materials[1]=principled(f'pt{i}',CL[(i*3+4)%8],.8); me.materials[3]=principled(f'hr{i}',HA[i%4],.55); out.append(me)
    return out
def pose(P,loc,yaw,lean=.03,walk=0,ph=0):
    P['el'].location=loc; P['el'].rotation_euler=(0,0,yaw); P['hip'].location=(0,0,.955); P['hip'].rotation_euler=(lean,0,0)
    for i,(th,kn) in enumerate(P['legs']): q=ph+math.pi*i; th.rotation_euler=(.27*math.sin(q)*walk+.02*(1-walk),(.05 if i==0 else -.05)*(1-walk),0); kn.rotation_euler=(-(.12+.75*max(0,math.cos(q))**2)*walk-.03,0,0)
    P['hair'].rotation_euler=(-.05,0,0)
def shaft(r0,r1,d,mat,loc,rot=(0,0,0),seg=64):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=False,segments=seg,radius1=r0,radius2=r1,depth=d)
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new('shaft'); bm.to_mesh(me); bm.free(); o=obj('shaft',me,mat,None,loc,rot); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_end=20000
def look(p,t,lens,roll=0,fs=None,fd=None):
    p,t=Vector(p),Vector(t); cam.location=p; cam.rotation_euler=((t-p).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cd.lens=lens; cd.dof.use_dof=fs is not None
    if fs: cd.dof.aperture_fstop=fs; cd.dof.focus_distance=fd or (t-p).length
def setup(mist0,mistd):
    r=sc.render; r.resolution_x,r.resolution_y=W,H; r.fps=FPS; r.use_motion_blur=False; r.use_persistent_data=True
    vl=sc.view_layers[0]; vl.use_pass_mist=True; sc.world.mist_settings.start=mist0; sc.world.mist_settings.depth=mistd; sc.world.mist_settings.falloff='LINEAR'
    r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'
    c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
def shoot(name):
    os.makedirs(OUT,exist_ok=True); t0=time.time(); sc.render.filepath=f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True); print('done',name,round(time.time()-t0,1),flush=True)

import tl
def ex(t,a,b): return ease((t-a)/(b-a)) if b>a else float(t>=a)
def hand(t,a=.01,s=1): return Vector((a*(math.sin(t*2.3*s)+.6*math.sin(t*3.9*s+1)),0,a*(math.sin(t*1.9*s+2)+.6*math.sin(t*4.3*s))))
def run(name,pose):
    """pose(t) sets everything from absolute film time"""
    os.makedirs(OUT,exist_ok=True); t0=time.time(); k=0
    for f in tl.F(name):
        if f%STEP!=F0%STEP: continue
        p=f'{OUT}/f{f:04d}'
        if os.path.exists(p+'.exr'): continue
        sc.frame_set(f); pose(f/FPS); sc.render.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p+'.exr'); k+=1
    print('scene',name,k,round(time.time()-t0,1),flush=True)
def setemis(m,v): bs(m).inputs['Emission Strength'].default_value=v
def gain(m):   # the final multiplier node of a glow material
    n=[q for q in m.node_tree.nodes if q.type=='MATH' and q.operation=='MULTIPLY' and not q.inputs[1].is_linked][-1]; return n.inputs[1]
