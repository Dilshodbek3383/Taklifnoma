# usage: python scene.py OUTDIR W H SAMPLES f0 f1 [step]
import bpy, bmesh, math, random, sys, os, time
from mathutils import Vector, Matrix
import addon_utils; addon_utils.enable('cycles')
OUT,W,H,SPP,F0,F1=sys.argv[1],*map(int,sys.argv[2:7]); STEP=int(sys.argv[7]) if len(sys.argv)>7 else 1
FPS=24; random.seed(21)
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
G_M=M
def make_car(mats,ucol,uen=45):
    # ---------- car (forward = +Y)
    M=dict(G_M); M.update(mats); car=empty('car'); body=empty('body',car)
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
    ul_=area((0,0,.11),(0,0,0),1.5,3.2,ucol,uen,body,'under'); tl_=area((0,-2.3,.75),(-math.pi/2,0,0),1.4,.1,RED,26,body,'tl')
    return dict(car=car,body=body,wheels=wheels,hl=hl,tl=tl_,ul=ul_,M=M)
def make_elara(hairy=True,rim=1.0,coat=None):
    # ---------- Elara (faces +Y, seen from behind)
    el=empty('elara'); hip=empty('hip',el,(0,0,.94))
    def fold(z,rx,ry,k,cy=0,n=40):
        return [((rx*(1+k*(.6*math.cos(7*a+1)+.4*math.cos(12*a+z*2))))*math.cos(a),cy+(ry*(1+k*(.6*math.cos(7*a+1)+.4*math.cos(12*a+z*2))))*math.sin(a),z) for a in (math.tau*q/n for q in range(n))]
    def tube(pts,n=14):
        out=[]
        for q,(p,rad) in enumerate(pts):
            a=Vector(pts[max(0,q-1)][0]); b_=Vector(pts[min(len(pts)-1,q+1)][0]); R_=(b_-a).to_track_quat('Z','Y').to_matrix(); out.append([Vector(p)+R_@Vector((rad*math.cos(math.tau*i/n),rad*math.sin(math.tau*i/n),0)) for i in range(n)])
        return out
    parts=[loft('coat',[fold(-.60,.265,.255,.085),fold(-.42,.24,.225,.07),fold(-.2,.213,.178,.04),fold(-.02,.185,.148,.015),fold(.13,.142,.112,.0),fold(.22,.146,.112,0),fold(.36,.172,.12,0),fold(.45,.188,.112,0),fold(.505,.168,.092,0),fold(.54,.085,.07,0),fold(.60,.075,.072,0)],M['coat'],hip,sub=1)]
    for sx in (-1,1): parts.append(loft('arm',tube([((sx*.13,0,.48),.055),((sx*.195,0,.455),.06),((sx*.228,-.01,.34),.053),((sx*.244,-.012,.2),.047),((sx*.256,.01,.08),.043),((sx*.262,.045,-.06),.038),((sx*.262,.06,-.12),.034)]),M['coat'],hip,sub=1))
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new()
    for o in parts:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bm.from_mesh(me)
    me=bpy.data.meshes.new('coatj'); bm.to_mesh(me); bm.free()
    for o in parts: bpy.data.objects.remove(o)
    me.materials.clear(); cj=obj('coatj',me,M['coat'],hip); q_=cj.modifiers.new('r','REMESH'); q_.mode='VOXEL'; q_.voxel_size=.011; q_.use_smooth_shade=True; q_=cj.modifiers.new('sm','SMOOTH'); q_.factor=.5; q_.iterations=7
    for sx in (-1,1): loft('hand',tube([((sx*.262,.06,-.11),.024),((sx*.262,.066,-.15),.032),((sx*.258,.074,-.20),.030),((sx*.252,.08,-.25),.014)]),M['black'],hip,sub=1)
    belt=loft('belt',[fold(.115,.149,.119,0),fold(.12,.155,.125,0),fold(.16,.153,.123,0),fold(.165,.147,.117,0)],M['trim'],hip,sub=1)
    loft('head',[ell(.60,.045,.05,0,.01),ell(.66,.06,.07,0,.02),ell(.74,.078,.095,0,.02),ell(.81,.075,.092,0,.01),ell(.865,.04,.05,0,0)],M['skin'],hip)
    hair=empty('hair',hip,(0,0,.72))
    hairm=loft('hairm',[ell(.172,.02,.022,0,-.01),ell(.165,.055,.06,0,-.008),ell(.145,.082,.09,0,-.008),ell(.11,.101,.11,0,-.012),ell(.06,.110,.116,0,-.02),ell(-.02,.115,.10,0,-.045),ell(-.14,.135,.085,0,-.085),ell(-.27,.15,.075,0,-.12),ell(-.40,.13,.06,0,-.135),ell(-.50,.07,.035,0,-.135)],M['hair'],hair)
    for i in range(150 if hairy else 0):  # strands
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
    for p_,c_,e_,z_ in (((-1.6,1.4,2.5),(.45,.65,1),70,1.2),((1.6,1.2,2.4),(1,.55,.25),45,1.2),((.5,-2.3,2.7),(.7,.8,1),26,1.2)) if rim else ():
        d_=Vector((0,0,z_))-Vector(p_); area(p_,d_.to_track_quat('-Z','Y').to_euler(),.5,.9,c_,e_*rim,el,'rim').visible_camera=False
    return dict(el=el,hip=hip,hair=hair,hairm=hairm,legs=legs,coat=cj)
