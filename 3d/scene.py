# usage: python scene.py OUTDIR W H SAMPLES f0 f1 [step]
import bpy, bmesh, math, random, sys, os, time
from mathutils import Vector, Matrix
import addon_utils; addon_utils.enable('cycles')
OUT,W,H,SPP,F0,F1=sys.argv[1],*map(int,sys.argv[2:7]); STEP=int(sys.argv[7]) if len(sys.argv)>7 else 1
FPS=24; random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; col=sc.collection
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
# ---------- materials
def principled(name,c,rough=.5,metal=0,coat=0,em=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.04
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return m
def emis(name,c,s,sample=True):
    m=principled(name,(0,0,0),.6,em=c,es=s)
    if not sample:
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
    return m
PINK=(1,.05,.42); CYAN=(.02,.75,1); VIO=(.42,.08,1); AMB=(1,.42,.1); RED=(1,.015,.02); WHITE=(1,.9,.78)
M={}
M['paint']=principled('paint',(.11,.012,.16),.28,.75,1)
M['black']=principled('black',(.008,.008,.01),.45)
M['trim']=principled('trim',(.015,.015,.018),.3,.3,.4)
M['glass']=principled('glass',(.004,.005,.008),.04,0,1)
M['rubber']=principled('rubber',(.012,.012,.012),.75)
M['rim']=principled('rim',(.55,.55,.6),.22,1)
M['tail']=emis('tail',RED,22); M['head']=emis('head',(.8,.9,1),45); M['under']=emis('under',CYAN,9)
M['conc']=principled('conc',(.045,.045,.055),.55); M['metal']=principled('metal',(.06,.06,.07),.4,.8)
M['coat']=principled('coat',(.012,.011,.014),.5,0,.15); M['skin']=principled('skin',(.5,.3,.22),.5)
M['hair']=principled('hair',(.09,.038,.016),.36,0,.2); M['pants']=principled('pants',(.012,.013,.02),.6)
# windows shader
def windows(name,seed,tint):
    m=principled(name,(.03,.03,.04),.6); nt=m.node_tree; N=nt.nodes; L=nt.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0])
    def math_(op,a,bv=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,bv)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    u=math_('ADD',sp.outputs['X'],sp.outputs['Y']); u=math_('DIVIDE',math_('ADD',u,1000+seed*3.1),1.7); v=math_('DIVIDE',sp.outputs['Z'],3.1)
    fu,fv=math_('FRACT',u),math_('FRACT',v); iu,iv=math_('FLOOR',u),math_('FLOOR',v)
    box=lambda f,a,bb: math_('MULTIPLY',math_('GREATER_THAN',f,a),math_('LESS_THAN',f,bb))
    mask=math_('MULTIPLY',box(fu,.2,.8),box(fv,.28,.78))
    cx=N.new('ShaderNodeCombineXYZ'); L.new(iu,cx.inputs[0]); L.new(iv,cx.inputs[1]); cx.inputs[2].default_value=seed
    wn=N.new('ShaderNodeTexWhiteNoise'); L.new(cx.outputs[0],wn.inputs[0])
    lit=math_('GREATER_THAN',wn.outputs['Value'],.72)
    s2=N.new('ShaderNodeSeparateColor'); L.new(wn.outputs['Color'],s2.inputs[0])
    ramp=N.new('ShaderNodeValToRGB'); L.new(s2.outputs[1],ramp.inputs[0]); e=ramp.color_ramp.elements
    e[0].color=(1,.5,.17,1); e[1].color=(*tint,1); e[1].position=.85; x=e.new(.6); x.color=(1,.72,.4,1)
    st=math_('MULTIPLY',math_('MULTIPLY',mask,lit),math_('ADD',math_('MULTIPLY',s2.outputs[2],2.2),.35))
    L.new(ramp.outputs[0],b.inputs['Emission Color']); L.new(st,b.inputs['Emission Strength'])
    r=math_('SUBTRACT',.75,math_('MULTIPLY',mask,.65)); L.new(r,b.inputs['Roughness'])
    try: m.cycles.emission_sampling='NONE'
    except Exception: pass
    return m
WM=[windows(f'w{i}',i,c) for i,c in enumerate([CYAN,PINK,VIO,(.5,.8,1)])]
def asphalt():
    m=principled('asphalt',(.018,.018,.022),.3); nt=m.node_tree; N=nt.nodes; L=nt.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); g=N.new('ShaderNodeNewGeometry')
    def noise(s,d=4):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; L.new(g.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    pud=noise(.33); r=N.new('ShaderNodeMapRange'); L.new(pud,r.inputs[0]); r.inputs[1].default_value=.44; r.inputs[2].default_value=.6; r.inputs[3].default_value=.035; r.inputs[4].default_value=.42
    L.new(r.outputs[0],b.inputs['Roughness'])
    bs=N.new('ShaderNodeMapRange'); L.new(pud,bs.inputs[0]); bs.inputs[1].default_value=.44; bs.inputs[2].default_value=.6; bs.inputs[3].default_value=.05; bs.inputs[4].default_value=.5
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.012; L.new(noise(45,3),bp.inputs['Height']); L.new(bs.outputs[0],bp.inputs['Strength'])
    L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value=.8
    return m
M['asphalt']=asphalt()
def smoke_mat(i):
    m=bpy.data.materials.new(f'smoke{i}'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); mix=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent'); add=N.new('ShaderNodeAddShader')
    d=N.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(.75,.72,.8,1); d2=N.new('ShaderNodeBsdfDiffuse'); d2.inputs[0].default_value=(.6,.58,.65,1)
    L.new(d.outputs[0],add.inputs[0]); L.new(d2.outputs[0],add.inputs[1])
    tc=N.new('ShaderNodeTexCoord'); vm=N.new('ShaderNodeVectorMath'); vm.operation='LENGTH'; L.new(tc.outputs['Object'],vm.inputs[0])
    mr=N.new('ShaderNodeMapRange'); L.new(vm.outputs['Value'],mr.inputs[0]); mr.inputs[1].default_value=1; mr.inputs[2].default_value=.0; mr.interpolation_type='SMOOTHSTEP'
    oi=N.new('ShaderNodeObjectInfo'); no=N.new('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.7; no.inputs['Detail'].default_value=5
    L.new(tc.outputs['Object'],no.inputs['Vector']); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=50; L.new(oi.outputs['Random'],mm.inputs[0]); L.new(mm.outputs[0],no.inputs['W'])
    nr=N.new('ShaderNodeMapRange'); L.new(no.outputs[0],nr.inputs[0]); nr.inputs[1].default_value=.3; nr.inputs[2].default_value=.62
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; L.new(mr.outputs[0],a.inputs[0]); L.new(nr.outputs[0],a.inputs[1])
    a2=N.new('ShaderNodeMath'); a2.operation='MULTIPLY'; L.new(a.outputs[0],a2.inputs[0]); L.new(oi.outputs['Alpha'],a2.inputs[1])
    L.new(a2.outputs[0],mix.inputs[0]); L.new(tr.outputs[0],mix.inputs[1]); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(.62,.45,.85,1); em.inputs[1].default_value=.16; ad2=N.new('ShaderNodeAddShader'); L.new(add.outputs[0],ad2.inputs[0]); L.new(em.outputs[0],ad2.inputs[1]); L.new(ad2.outputs[0],mix.inputs[2]); L.new(mix.outputs[0],o.inputs[0]); return m
M['smoke']=smoke_mat(0)
# ---------- geometry helpers
def obj(name,me,mat=None,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.location=loc; o.rotation_euler=rot
    if mat: me.materials.append(mat)
    if parent: o.parent=parent
    return o
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); col.objects.link(o); o.location=loc; o.parent=parent; return o
def box(name,sx,sy,sz,mat,loc,parent=None,rot=(0,0,0),bev=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,mat,parent,loc,rot)
def cyl(name,r,d,mat,loc,parent=None,rot=(0,0,0),seg=32,r2=None,smooth=True):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=d)
    for f in bm.faces: f.smooth=smooth and len(f.verts)==4
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,mat,parent,loc,rot)
def loft(name,rings,mat,parent=None,loc=(0,0,0),sub=2,cap=True):
    bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rings]; n=len(R[0])
    for a,b in zip(R,R[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=obj(name,me,mat,parent,loc)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def ell(z,rx,ry,cx=0,cy=0,n=10): return [(cx+rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n),z) for i in range(n)]
FONT=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf')
def text(s,size,mat,loc,rot,vert=False):
    c=bpy.data.curves.new(s,'FONT'); c.body='\n'.join(s) if vert else s; c.size=size; c.extrude=.03; c.font=FONT; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.8
    o=bpy.data.objects.new(s,c); col.objects.link(o); c.materials.append(mat); o.location=loc; o.rotation_euler=rot; return o
def area(loc,rot,sx,sy,c,p,parent=None,name='a'):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.color=c; l.energy=p
    o=bpy.data.objects.new(name,l); col.objects.link(o); o.location=loc; o.rotation_euler=rot; o.parent=parent; return o
# ---------- street
Y0,Y1=-40,190
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1); bmesh.ops.scale(bm,vec=(7,(Y1-Y0)/2,1),verts=bm.verts)
me=bpy.data.meshes.new('road'); bm.to_mesh(me); bm.free(); obj('road',me,M['asphalt'],loc=(0,(Y0+Y1)/2,0))
line=principled('line',(.55,.55,.5),.4)
for y in range(Y0,Y1,7): box('ln',.14,3,.008,line,(0,y,.004))
for s in (-1,1):
    box('sw',3.2,Y1-Y0,.18,M['conc'],(s*8.6,(Y0+Y1)/2,.09)); box('edge',.1,Y1-Y0,.008,line,(s*6.5,(Y0+Y1)/2,.004))
def shopmat(i,c):
    m=emis(f'sh{i}',c,1); nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(1,1.1,.9); L.new(g.outputs['Position'],mp.inputs[0])
    vo=N.new('ShaderNodeTexVoronoi'); vo.distance='CHEBYCHEV'; vo.inputs['Randomness'].default_value=.35; vo.inputs['Scale'].default_value=1.3; L.new(mp.outputs[0],vo.inputs['Vector'])
    sc_=N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'],sc_.inputs[0]); mr=N.new('ShaderNodeMapRange'); L.new(sc_.outputs[0],mr.inputs[0]); mr.inputs[3].default_value=.08; mr.inputs[4].default_value=2.6
    sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); mz=N.new('ShaderNodeMapRange'); L.new(sp.outputs[2],mz.inputs[0]); mz.inputs[1].default_value=.4; mz.inputs[2].default_value=2.9; mz.inputs[3].default_value=.25; mz.inputs[4].default_value=1.2
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(mr.outputs[0],mu.inputs[0]); L.new(mz.outputs[0],mu.inputs[1]); L.new(mu.outputs[0],b.inputs['Emission Strength']); b.inputs['Roughness'].default_value=.08; b.inputs['Base Color'].default_value=(.02,.02,.025,1); return m
words=['ELARA','HOTEL','CLUB 9','DRIFT','NOODLES','24H','ARCADE','MIDNIGHT','BAR','TOKEN','MOTEL','NEON']
SC=[PINK,CYAN,VIO,AMB,RED,(.1,1,.5)]
sig={i:emis(f'sg{i}',c,14) for i,c in enumerate(SC)}; shop={i:shopmat(i,c) for i,c in enumerate([WHITE,AMB,CYAN,PINK,(1,.6,.3)])}
k=0
for s in (-1,1):
    y=Y0
    while y<Y1:
        w=random.uniform(9,16); h=random.uniform(14,42); d=12; x=s*(10.2+d/2+random.uniform(0,.6)); cy=y+w/2; fx=x-s*d/2
        box('b',d,w-.25,h,random.choice(WM),(x,cy,h/2)); box('b0',.5,w-.25,.5,M['conc'],(fx-s*.1,cy,4.1))
        if random.random()<.85:
            sw=w*random.uniform(.45,.8); box('shop',.1,sw,2.5,shop[random.randrange(5)],(fx-s*.03,cy,1.65))
            for q in range(int(sw/1.4)+1): box('mu',.12,.08,2.6,M['black'],(fx-s*.08,cy-sw/2+q*1.4,1.65))
            box('aw',1.3,sw+.6,.1,M['trim'],(fx-s*.7,cy,3.15),rot=(0,s*.22,0))
        ci=random.randrange(6); m=sig[ci]; t=words[k%len(words)]; k+=1
        if random.random()<.55:
            zc=random.uniform(6.5,9); text(t.replace(' ',''),1.0,m,(fx-s*1.0,cy-w*.35,zc),(math.pi/2,0,0),True)
            n=len(t.replace(' ','')); box('sb',1.25,.14,n*.98+.4,M['black'],(fx-s*1.0,cy-w*.35+.12,zc))
        else: text(t,1.5,m,(fx-s*.2,cy,5.6),(math.pi/2,0,-s*math.pi/2))
        if random.random()<.6: box('tube',.07,w*.85,.07,sig[(ci+2)%6],(fx-s*.12,cy,4.5+random.random()))
        if random.random()<.5: box('tubv',.07,.07,h*.6,sig[(ci+1)%6],(fx-s*.12,cy+w*.44,h*.4+3))
        for _ in range(3): box('ac',.5,.8,.6,M['metal'],(fx-s*.25,cy+random.uniform(-w*.3,w*.3),random.uniform(6,14)))
        y+=w
    for j,yy in enumerate(range(Y0+8,Y1,22)):
        yy+=6*(s>0); cyl('lp',.08,7,M['metal'],(s*7.4,yy,3.5)); box('la',2,.1,.1,M['metal'],(s*6.5,yy,7)); box('lh',.7,.25,.08,emis('lamp',AMB,30),(s*5.7,yy,6.92))
        area((s*5.7,yy,6.8),(0,0,0),.7,.3,(1,.55,.25),160)
box('end',60,4,60,WM[1],(0,Y1+6,30)); text('ELARA',7,sig[0],(0,Y1+3,22),(math.pi/2,0,0))
for y in range(-20,170,16):  # cables
    c=bpy.data.curves.new('cb','CURVE'); c.dimensions='3D'; c.bevel_depth=.02; sp=c.splines.new('POLY'); sp.points.add(12); z=random.uniform(9,12); dy=random.uniform(-6,6)
    for i in range(13): t=i/12; sp.points[i].co=(-10+20*t,y+dy*t,z-1.4*(1-(2*t-1)**2),1)
    obj('cb',c,M['black'])
# parked cars silhouettes are omitted: street stays clear
# ---------- car (forward = +Y)
car=empty('car'); body=empty('body',car)
def ring(y,w,zb,zs,zt,cr=.03):
    h=[(0,zb),(w*.7,zb),(w*.97,zb+.07),(w,zb+(zs-zb)*.5),(w*.985,zs),(w*.88,zt),(w*.5,zt+cr*.8),(0,zt+cr)]
    return [(x,y,z) for x,z in h]+[(-x,y,z) for x,z in h[-2:0:-1]]
st=[(-2.22,.80,.42,.74,.86),(-2.16,.90,.30,.78,.93),(-1.95,.95,.22,.80,.955),(-1.4,.985,.18,.80,.95),(-.85,.95,.17,.76,.92),(0,.935,.17,.74,.90),(.7,.945,.17,.74,.88),(1.3,.975,.18,.72,.83),(1.8,.95,.18,.66,.75),(2.1,.88,.20,.58,.66),(2.24,.74,.26,.50,.57)]
b=loft('bodym',[ring(*q) for q in st],M['paint'],body)
cutters=[]
for sx in (-1,1):
    for wy in (1.36,-1.38):
        c=cyl('cut',.395,.62,M['black'],(sx*.95,wy,.345),body,(0,math.pi/2,0),48); c.hide_render=True; c.hide_viewport=False; c.display_type='WIRE'
        md=b.modifiers.new('b','BOOLEAN'); md.operation='DIFFERENCE'; md.object=c; md.solver='EXACT'
        cyl('well',.40,.02,M['black'],(sx*.66,wy,.345),body,(0,math.pi/2,0),48)
        # flare
        bm=bmesh.new(); R=[]
        for i in range(25):
            a=math.pi*(-.06+1.12*i/24); R.append([bm.verts.new((sx*xo,wy+math.cos(a)*r,.345+math.sin(a)*r)) for xo,r in ((.93,.392),(1.015,.40),(1.015,.42),(.94,.475))])
        for a_,b_ in zip(R,R[1:]):
            for i in range(3): bm.faces.new((a_[i],a_[i+1],b_[i+1],b_[i])).smooth=True
        me=bpy.data.meshes.new('fl'); bm.to_mesh(me); bm.free(); obj('fl',me,M['trim'],body)
# greenhouse
def gr(y,w,z0,z1,tw): return [(w,y,z0),(tw+.03,y,(z0+z1)/2+.04),(tw,y,z1-.02),(tw*.6,y,z1),(-tw*.6,y,z1),(-tw,y,z1-.02),(-tw-.03,y,(z0+z1)/2+.04),(-w,y,z0)]
G=[(1.05,.72,.84,.86,.70),(.55,.78,.84,1.10,.66),(.12,.80,.84,1.265,.60),(-.35,.80,.84,1.295,.585),(-.8,.80,.86,1.255,.585),(-1.35,.77,.88,1.09,.60),(-1.85,.70,.90,.945,.64)]
loft('gh',[gr(*q) for q in G],M['glass'],body,sub=2)
rf=[[(x*f,y,z+.012) for x in (-1,-.5,0,.5,1) for f in (tw*.98,)] for (y,_,_,z,tw) in G[2:5]]
bm=bmesh.new(); R=[[bm.verts.new((p[0],p[1],p[2]-.022*(abs(i-2)==2))) for i,p in enumerate(r)] for r in rf]
for a_,b_ in zip(R,R[1:]):
    for i in range(4): bm.faces.new((a_[i],a_[i+1],b_[i+1],b_[i])).smooth=True
me=bpy.data.meshes.new('rf'); bm.to_mesh(me); bm.free(); o=obj('rf',me,M['paint'],body); m_=o.modifiers.new('s','SOLIDIFY'); m_.thickness=.02; m_=o.modifiers.new('q','SUBSURF'); m_.levels=m_.render_levels=2
def rod(p,q,r,mat,parent):
    p,q=Vector(p),Vector(q); d=q-p; o=cyl('rod',r,d.length,mat,(p+q)/2,parent,seg=10); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
for sx in (-1,1):
    rod((sx*.745,.95,.865),(sx*.595,.14,1.235),.017,M['paint'],body); rod((sx*.585,-.82,1.225),(sx*.67,-1.7,.955),.04,M['paint'],body); rod((sx*.79,-.42,.88),(sx*.60,-.38,1.24),.016,M['trim'],body)
    box('mir',.2,.11,.12,M['paint'],(sx*.93,.62,.97),body,bev=.03)
    box('hl',.42,.05,.055,M['head'],(sx*.55,2.205,.565),body,(0,sx*.06,-sx*.36),.01); box('hl2',.05,.05,.12,M['head'],(sx*.76,2.10,.53),body,(0,0,-sx*.5),.01)
    box('sk',.06,2.1,.09,M['trim'],(sx*.925,0,.185),body,bev=.02); box('ug',.03,1.9,.02,M['under'],(sx*.82,0,.125),body)
    rod((sx*.62,-1.95,.95),(sx*.62,-2.12,1.2),.022,M['trim'],body); box('wp',.03,.36,.16,M['trim'],(sx*.86,-2.14,1.21),body,bev=.01)
    cyl('ex',.055,.2,M['rim'],(sx*.45,-2.22,.29),body,(math.pi/2,0,0)); 
box('wing',1.72,.32,.035,M['trim'],(0,-2.14,1.215),body,(-.12,0,0),.012)
box('tl',1.5,.03,.05,M['tail'],(0,-2.215,.77),body,bev=.01)
for sx in (-1,1): box('tl2',.3,.04,.1,M['tail'],(sx*.62,-2.205,.74),body,(0,0,sx*.12),.015)
box('dif',1.3,.12,.16,M['trim'],(0,-2.18,.27),body,bev=.03); box('gri',1.1,.06,.13,M['black'],(0,2.2,.35),body,bev=.03); box('spl',1.45,.3,.03,M['trim'],(0,2.06,.165),body,bev=.01)
wheels=[]
for sx in (-1,1):
    for wy in (1.36,-1.38):
        hub=empty('hub',car,(sx*.86,wy,.345)); sp_=empty('spin',hub); wheels.append((hub,sp_,wy>0,sx))
        prof=[(-.125,.23),(-.13,.31),(-.10,.34),(0,.345),(.10,.34),(.13,.31),(.125,.23)]; bm=bmesh.new(); R=[]
        for i in range(48): a=i*math.tau/48; R.append([bm.verts.new((x,math.cos(a)*r,math.sin(a)*r)) for x,r in prof])
        for i in range(48):
            for j in range(6): bm.faces.new((R[i][j],R[i][j+1],R[(i+1)%48][j+1],R[(i+1)%48][j])).smooth=True
        me=bpy.data.meshes.new('ty'); bm.to_mesh(me); bm.free(); obj('ty',me,M['rubber'],sp_)
        bm=bmesh.new(); R=[]
        for i in range(48): a=i*math.tau/48; R.append([bm.verts.new((sx*x,math.cos(a)*r,math.sin(a)*r)) for x,r in ((.13,.245),(.115,.225),(-.1,.215))])
        for i in range(48):
            for j in range(2): bm.faces.new((R[i][j],R[i][j+1],R[(i+1)%48][j+1],R[(i+1)%48][j])).smooth=True
        me=bpy.data.meshes.new('ri'); bm.to_mesh(me); bm.free(); obj('ri',me,M['rim'],sp_)
        for i in range(5):
            for q in (-.13,.13):
                a=i*math.tau/5+q; rod((sx*.07,0,0),(sx*.10,math.cos(a)*.23,math.sin(a)*.23),.016,M['rim'],sp_)
        cyl('hb',.05,.05,M['rim'],(sx*.08,0,0),sp_,(0,math.pi/2,0)); cyl('disc',.17,.02,M['metal'],(sx*-.02,0,0),sp_,(0,math.pi/2,0)) 
hl=[]
for sx in (-1,1):
    l=bpy.data.lights.new('hl','SPOT'); l.energy=2600; l.spot_size=1.0; l.spot_blend=.6; l.color=(.85,.92,1); l.shadow_soft_size=.08; o=bpy.data.objects.new('hl',l); col.objects.link(o); o.parent=body; o.location=(sx*.6,2.3,.56); o.rotation_euler=(math.pi/2-.10,0,0); hl.append(l)
area((0,0,.11),(0,0,0),1.5,3.2,CYAN,45,body,'under'); tl_=area((0,-2.3,.75),(-math.pi/2,0,0),1.4,.1,RED,26,body,'tl')
# ---------- Elara (faces +Y, seen from behind)
el=empty('elara'); hip=empty('hip',el,(0,0,.94))
def fold(z,rx,ry,k,cy=0,n=40):
    return [((rx*(1+k*(.6*math.cos(7*a+1)+.4*math.cos(12*a+z*2))))*math.cos(a),cy+(ry*(1+k*(.6*math.cos(7*a+1)+.4*math.cos(12*a+z*2))))*math.sin(a),z) for a in (math.tau*q/n for q in range(n))]
def tube(pts,n=14):
    out=[]
    for q,(p,rad) in enumerate(pts):
        a=Vector(pts[max(0,q-1)][0]); b_=Vector(pts[min(len(pts)-1,q+1)][0]); R_=(b_-a).to_track_quat('Z','Y').to_matrix(); out.append([Vector(p)+R_@Vector((rad*math.cos(math.tau*i/n),rad*math.sin(math.tau*i/n),0)) for i in range(n)])
    return out
parts=[loft('coat',[fold(-.60,.265,.255,.085),fold(-.42,.24,.225,.07),fold(-.2,.213,.178,.04),fold(-.02,.185,.148,.015),fold(.13,.142,.112,.0),fold(.22,.146,.112,0),fold(.36,.172,.12,0),fold(.45,.178,.112,0),fold(.505,.15,.092,0),fold(.54,.085,.07,0),fold(.60,.075,.072,0)],M['coat'],hip,sub=1)]
for sx in (-1,1): parts.append(loft('arm',tube([((sx*.12,0,.475),.055),((sx*.178,0,.445),.062),((sx*.215,-.01,.33),.054),((sx*.243,-.035,.19),.049),((sx*.25,-.03,.13),.049),((sx*.232,.03,.05),.044),((sx*.195,.085,-.03),.042),((sx*.16,.11,-.07),.036)]),M['coat'],hip,sub=1))
dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new()
for o in parts:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bm.from_mesh(me)
me=bpy.data.meshes.new('coatj'); bm.to_mesh(me); bm.free()
for o in parts: bpy.data.objects.remove(o)
me.materials.clear(); cj=obj('coatj',me,M['coat'],hip); q_=cj.modifiers.new('r','REMESH'); q_.mode='VOXEL'; q_.voxel_size=.011; q_.use_smooth_shade=True; q_=cj.modifiers.new('sm','SMOOTH'); q_.factor=.5; q_.iterations=7
belt=loft('belt',[fold(.115,.149,.119,0),fold(.12,.155,.125,0),fold(.16,.153,.123,0),fold(.165,.147,.117,0)],M['trim'],hip,sub=1)
loft('head',[ell(.60,.045,.05,0,.01),ell(.66,.06,.07,0,.02),ell(.74,.078,.095,0,.02),ell(.81,.075,.092,0,.01),ell(.865,.04,.05,0,0)],M['skin'],hip)
hair=empty('hair',hip,(0,0,.72))
loft('hairm',[ell(.172,.02,.022,0,-.01),ell(.165,.055,.06,0,-.008),ell(.145,.082,.09,0,-.008),ell(.11,.101,.11,0,-.012),ell(.06,.110,.116,0,-.02),ell(-.02,.115,.10,0,-.045),ell(-.14,.135,.085,0,-.085),ell(-.27,.15,.075,0,-.12),ell(-.40,.13,.06,0,-.135),ell(-.50,.07,.035,0,-.135)],M['hair'],hair)
for i in range(150):  # strands
    a=random.uniform(math.pi*1.02,math.pi*1.98); c=bpy.data.curves.new('st','CURVE'); c.dimensions='3D'; c.bevel_depth=random.uniform(.0015,.004); s_=c.splines.new('BEZIER'); s_.bezier_points.add(5)
    L_=random.uniform(-.38,-.56); j=random.uniform(-.02,.02)
    for p_,(z,rx,ry,cy_) in zip(s_.bezier_points,((.176,.015,.02,-.01),(.14,.088,.096,-.01),(.07,.110,.118,-.02),(-.02,.119,.105,-.045),(-.25,.155,.082,-.12),(L_,.12,.05,-.14))):
        p_.co=(rx*math.cos(a)+j*(z<0),cy_+ry*math.sin(a),z); p_.handle_left_type=p_.handle_right_type='AUTO'; p_.radius=1 if z>L_ else .2
    obj('st',c,M['hair'],hair)
legs=[]; arms=[]
for sx in (-1,1):
    th=empty('th',hip,(sx*.09,0,-.02)); loft('t',[ell(0,.095,.10),ell(-.2,.082,.09),ell(-.42,.062,.066),ell(-.5,.058,.062),ell(-.52,.05,.055)],M['pants'],th)
    kn=empty('kn',th,(0,0,-.44)); loft('c',[ell(.03,.05,.055),ell(.02,.058,.064),ell(-.1,.060,.068,0,-.01),ell(-.3,.043,.048),ell(-.42,.040,.05),ell(-.47,.040,.055)],M['black'],kn)
    loft('f',[[(x*w,y,z) for x,z in ((-1,-.43),(-1,-.485),(1,-.485),(1,-.43))] for y,w in ((-.07,.035),(0,.045),(.12,.045),(.19,.025))],M['black'],kn,sub=2); legs.append((th,kn))
for p_,c_,e_,z_ in (((-1.5,1.3,2.3),CYAN,75,1.2),((1.5,1.0,2.3),PINK,80,1.2),((.5,-2.3,2.7),(1,.75,.6),42,1.2)):
    d_=Vector((0,0,z_))-Vector(p_); area(p_,d_.to_track_quat('-Z','Y').to_euler(),.5,.9,c_,e_,el,'rim').visible_camera=False
# ---------- smoke sprites
sprites=[]
bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=24,radius=1); sme=bpy.data.meshes.new('sm'); bm.to_mesh(sme); bm.free(); sme.materials.append(M['smoke'])
for i in range(110): o=bpy.data.objects.new('sm',sme); col.objects.link(o); o.hide_render=True; o.visible_shadow=False; sprites.append(o)
# ---------- camera / world / render
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cd.sensor_width=36
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.02,.014,.045,1); bg.inputs[1].default_value=.55
r=sc.render; r.resolution_x,r.resolution_y=W,H; r.fps=FPS; r.use_motion_blur=True; r.motion_blur_shutter=.3; r.use_persistent_data=True

vl=sc.view_layers[0]; vl.use_pass_mist=True; w.mist_settings.start=6; w.mist_settings.depth=150; w.mist_settings.falloff='LINEAR'
r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'
c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.max_bounces=5; c.diffuse_bounces=1; c.glossy_bounces=3; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_denoising=True
try: c.denoiser='OPENIMAGEDENOISE'
except Exception as e: print('denoiser',e)
# ---------- animation (function of time)
A,B,T=3.2,6.4,9.6
def look(p,t,lens,roll=0):
    p,t=Vector(p),Vector(t); cam.location=p; q=(t-p).to_track_quat('-Z','Y').to_euler(); cam.rotation_mode='XYZ'; m=(t-p).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z'); cam.rotation_euler=m.to_euler(); cd.lens=lens
def path(t):
    if t<A: return Vector((1.6,9.5,0)),math.radians(196),0,0      # parked, nose toward camera
    if t<B:
        u=(t-A); y=40-13.5*u+.9*u*u; x=2.4*math.sin(u*1.15+.5)+.5; yaw=math.pi+math.radians(44*math.sin(min(u*1.5,1.45))+7*math.sin(u*3.1)); return Vector((x,y,0)),yaw,-1,17
    u=(t-B); y=2+19*u; x=-2.4+4.3*ease(u/3.0); s_=math.cos(ease((u-.9)/1.0)*math.pi); yaw=math.radians(-40*s_*(1-.15*math.sin(u*4))); return Vector((x,y,0)),yaw,s_,19
def pose(t):
    p,yaw,sd,v=path(t); jit=(.006*math.sin(t*61) if v else .0012*math.sin(t*90))
    car.location=p; car.rotation_euler=(0,0,yaw); body.location=(0,0,jit); body.rotation_euler=(math.radians(.6 if v else 0),math.radians(-3.0*sd if t<B else 3.0*sd),0)
    if v: vel=(path(t+.02)[0]-path(t-.02)[0]) if (A<=t-.02 and (t+.02<B or t-.02>=B)) else Vector((0,-1 if t<B else 1,0)); va=math.atan2(-vel.x,vel.y); st_=(va-yaw+math.pi)%math.tau-math.pi; st_=max(-.65,min(.65,st_))
    else: st_=.25
    for hub,sp_,front,sx in wheels:
        hub.rotation_euler=(0,0,st_ if front else 0); sp_.rotation_euler=(-(t*(v/.345 if front else 75)) if v else 0,0,0)
    on=1 if t>=1.6 or v else 0
    if 1.6<=t<1.75: on=.25
    for l in hl: l.energy=2600*on*(.35 if t<A else 1)
    for m,s_ in ((M['head'],45),(M['tail'],22),(M['under'],9)):
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=s_*max(on,.02)
    bpy.data.lights['under'].energy=45*on; tl_.data.energy=26*on
    # Elara walks toward the car in shot 1
    vis=t<A; sp=1.25; ph=t*sp/1.35*math.tau
    el.location=(-.35,.2+sp*t,.0) if vis else (0,-300,0); hip.location=(.015*math.sin(ph),0,.955+.018*math.cos(2*ph)); hip.rotation_euler=(.03,0,.07*math.sin(ph))
    for i,(th,kn) in enumerate(legs): q=ph+math.pi*i; th.rotation_euler=(.27*math.sin(q),0,0); kn.rotation_euler=(-(.12+.75*max(0,math.cos(q))**2),0,0)
    hair.rotation_euler=(-.05+.035*math.sin(2*ph+.6),.05*math.sin(ph-.7)+.03*math.sin(t*2.1),0)
    # camera
    sh_=lambda a,f,o: a*math.sin(t*f+o)
    if t<A: u=t/A; look((-1.15+.35*u,-3.1+3.0*u,.95+.18*u),(.35,6.5+1.5*u,1.12),32+3*u)
    elif t<B:
        u=(t-A)/3.2; d=car.location; look((-5.6+.9*u+sh_(.02,23,0),7.5+3.5*u,.42+.12*u+sh_(.015,31,1)),(d.x*.93-.2*0,d.y,.72),lerp(95,30,ease(min(1,u*1.1))),math.radians(-3+5*u))
    else:
        u=(t-B)/3.2; d=car.location; look((d.x*.45+lerp(2.6,-2.2,ease(u))+sh_(.02,27,0),d.y-lerp(5.6,7.6,u),lerp(.7,1.75,ease(u))+sh_(.015,33,2)),(d.x*.9,d.y+1.2,.75),lerp(26,28,u),math.radians(4*math.cos(u*3)))
    # smoke
    k=0
    for s_ in sprites: s_.hide_render=True
    if v:
        t0=A if t<B else B; cq=cam.rotation_euler.to_quaternion(); rate=24
        n=int((t-t0+1.2)*rate)
        for i in range(n):
            born=t0-1.2+i/rate; age=t-born
            if age>2.0 or age<0: continue
            tb=max(born,t0+1e-4); pb,yb,_,vb=path(tb); 
            if born<t0: pb=pb-(path(t0+.03)[0]-path(t0+1e-4)[0])/.03*(t0-born)
            rnd=random.Random(i*7+int(t0*10)); sx=rnd.choice((-1,1)); off=Matrix.Rotation(yb,3,'Z')@Vector((sx*.85,-1.5,0)); s_=sprites[k%len(sprites)]; k+=1
            q=age/2.0; sz=.35+1.75*q**.6
            s_.location=pb+off+Vector((rnd.uniform(-.4,.4)*(1+q),rnd.uniform(-.4,.4),.25+.95*q+rnd.uniform(0,.3)))
            if (s_.location-cam.location).length<sz+.9: continue
            s_.rotation_euler=(cq@Matrix.Rotation(rnd.uniform(0,6.28)+age*rnd.uniform(-.5,.5),3,'Z').to_quaternion()).to_euler(); s_.scale=(sz,sz,sz); s_.color=(1,1,1,.8*min(1,age*7)*(1-q)**1.2); s_.hide_render=False
def bake(f):  # key prev/this/next so motion blur sees movement, clamped inside the shot
    t=f/FPS; lo,hi=(0,A) if t<A-1e-6 else ((A,B) if t<B-1e-6 else (B,T)); e=1e-3
    movers=[car,body,el,hip,hair,cam]+[x for h in wheels for x in h[:2]]+[x for q in legs+arms for x in q]
    for o in movers: o.animation_data_clear()
    prev={}
    for df in (-1,0,1):
        pose(min(max(t+df/FPS,lo+(e if lo else 0)),hi-e) if df else max(t,lo+(e if lo else 0)))
        for o in movers:
            eu=o.rotation_euler.copy()
            if o in prev: eu.make_compatible(prev[o]); o.rotation_euler=eu
            prev[o]=eu; o.keyframe_insert('location',frame=f+df); o.keyframe_insert('rotation_euler',frame=f+df)
    st=sc.cycles
    pose(max(t,lo+(e if lo else 0))); sc.frame_set(f)
os.makedirs(OUT,exist_ok=True)
if __name__=='__main__':
    # mist in alpha-free second pass: cheap depth via view layer + compositor is avoided; depth is written by a 1-spp pass
    for f in range(F0,F1,STEP):
        p=f'{OUT}/f{f:04d}'
        if os.path.exists(p+'.exr'): continue
        t0=time.time(); bake(f)
        if os.environ.get('CAR'):
            for o in [cam]: o.animation_data_clear()
            a=float(os.environ['CAR']); d=car.location; look((d.x+6.2*math.cos(a),d.y+6.2*math.sin(a),1.3),(d.x,d.y,.6),40); area((d.x+3,d.y+3,6),(0,0,0),5,5,(1,1,1),900); area((d.x-3,d.y-4,6),(0,0,0),5,5,(1,1,1),900); r.use_motion_blur=False
        r.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p+'.exr'); print('frame',f,round(time.time()-t0,1),flush=True)
