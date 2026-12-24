from kit import *; import mh
world('qwantani_sunset_puresky',.34,-1.75,.3,(.8,.95,1.25))
nt=sc.world.node_tree; N=nt.nodes; L=nt.links; bg=next(q for q in N if q.type=='BACKGROUND')   # painted dusk sky for the camera
tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0]); cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(1.0,.50,.24,1); e[1].position=.62; e[1].color=(.018,.065,.22,1)
for p,c in ((.07,(.95,.42,.27)),(.16,(.50,.27,.33)),(.30,(.13,.17,.36))): x=e.new(p); x.color=(*c,1)
L.new(sx.outputs[2],cr.inputs[0]); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,1.3,6.5); L.new(tc.outputs['Generated'],mp.inputs[0]); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.6; ns.inputs['Detail'].default_value=9; ns.inputs['Roughness'].default_value=.58; ns.inputs['Distortion'].default_value=.35; L.new(mp.outputs[0],ns.inputs[0])
mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.50; mr.inputs[2].default_value=.72; mr.interpolation_type='SMOOTHSTEP'; L.new(ns.outputs[0],mr.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(mr.outputs[0],mx.inputs[0]); L.new(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1.0,.50,.36,1)
lp=N.new('ShaderNodeLightPath'); b2=N.new('ShaderNodeBackground'); L.new(mx.outputs[2],b2.inputs[0]); b2.inputs[1].default_value=.8; ms=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],ms.inputs[0]); L.new(bg.outputs[0],ms.inputs[1]); L.new(b2.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],next(q for q in N if q.type=='OUTPUT_WORLD').inputs[0]); KEYF=aim((-3,-1.5,66),(-.5,5,64),3,3,(1,.7,.45),160)
sun(5.2,(1,.60,.30),.24,-2.05,.02)
wall=tex('grey_plaster_02',14,(1.0,.93,.82),.3,1.0,sat=.6,world=False); wall2=tex('large_sandstone_blocks_01',22,(1.0,.86,.68),.7,sat=.8,world=False); roof=tex('clay_roof_tiles',9,(1.0,.62,.45),.8,world=False); gold=principled('gold',(1,.66,.22),.22,1); win=principled('win',(.02,.02,.03),.2,em=(1,.50,.17),es=.75); rock=tex('rock_face_03',46,(.85,.78,.74),1,dist=.06,var=.5); green=tex('aerial_grass_rock',60,(.75,.9,.55),.6)
class B:     # small mesh builder with material slots 0 wall 1 roof 2 window 3 gold
    def __init__(s): s.bm=bmesh.new()
    def add(s,fn,mi,mat): n=len(s.bm.faces); r=fn(); s.bm.faces.ensure_lookup_table(); [setattr(f,'material_index',mi) for f in s.bm.faces[n:]]; bmesh.ops.transform(s.bm,matrix=mat,verts=r['verts']) if r else None
    def box(s,x,y,z,sx,sy,sz,mi=0): s.add(lambda:bmesh.ops.create_cube(s.bm,size=1),mi,Matrix.Translation((x,y,z+sz/2))@Matrix.Diagonal((sx,sy,sz,1)))
    def cone(s,x,y,z,r,r2,h,mi=0,seg=20): s.add(lambda:bmesh.ops.create_cone(s.bm,cap_ends=True,segments=seg,radius1=r,radius2=r2,depth=h),mi,Matrix.Translation((x,y,z+h/2)))
    def dome(s,x,y,z,r,mi=3,k=1): s.add(lambda:bmesh.ops.create_uvsphere(s.bm,u_segments=28,v_segments=16,radius=r),mi,Matrix.Translation((x,y,z))@Matrix.Diagonal((1,1,k,1)))
    def gable(s,x,y,z,sx,sy,h,mi=1):
        v=[s.bm.verts.new((x+a*sx/2,y+b*sy/2,z)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]+[s.bm.verts.new((x,y-sy/2,z+h)),s.bm.verts.new((x,y+sy/2,z+h))]
        for f in ((0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5),(3,2,1,0)): s.bm.faces.new([v[i] for i in f]).material_index=mi
    def windows(s,x,y,z,sx,sz,nx,nz):   # on the -Y face
        for i in range(nx):
            for j in range(nz): s.box(x-sx/2+(i+.5)*sx/nx,y,z+(j+.35)*sz/nz,sx/nx*.32,.25,sz/nz*.5,2)
    def done(s,w=None):
        me=bpy.data.meshes.new('b'); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free(); [me.materials.append(m) for m in (w or wall,roof,win,gold)]; return me
def house(q):
    b=B(); w,d,h=q.uniform(9,15),q.uniform(8,12),q.uniform(8,18); b.box(0,0,-6,w,d,h+6); b.windows(0,-d/2,0,w,h,int(w/3),max(2,int(h/4.2))); b.box(0,0,h-.6,w+1,d+1,.7); b.gable(0,0,h+.1,w+1.6,d+1.6,q.uniform(3,5)); 
    if q.random()<.5: b.box(w*.55,1,-6,w*.5,d*.7,h*.7+6); b.gable(w*.55,1,h*.7,w*.6,d*.85,2.6); b.windows(w*.55,1-d*.35,0,w*.5,h*.65,2,2)
    if q.random()<.4: b.box(-w*.3,1,h,2,2,5)
    return b.done()
def temple():
    b=B(); b.box(0,0,-6,26,18,7.5)
    for i in range(6): b.cone(-10.5+4.2*i,-7.4,1.5,1.05,.85,11,0,16)
    for s in (-1,1):
        for i in range(4): b.cone(s*10.5,-3.4+3.6*i,1.5,1.05,.85,11,0,16)
    b.box(0,1.5,1.5,17,11,11); b.box(0,-4.1,1.5,4,.4,8,2); b.box(0,0,12.5,25,17.5,2.2); b.gable(0,0,14.7,27,19,6,1); b.cone(0,-9.4,20.4,.5,.0,3,3); return b.done(wall)
def tower(q):
    b=B(); h=q.uniform(26,44); r=q.uniform(3.2,4.4); b.cone(0,0,-6,r*1.15,r,h+6,0,24)
    for i in range(6): b.box(r*.98*math.cos(-math.pi/2+(i-2.5)*.35),r*.98*math.sin(-math.pi/2+(i-2.5)*.35),h*.35+(i%3)*h*.2,.8,.8,2.4,2)
    b.cone(0,0,h,r*1.35,r*1.35,.8,0,24)
    for i in range(10): a=i*math.tau/10; b.cone(r*1.08*math.cos(a),r*1.08*math.sin(a),h+.8,.32,.32,5,0,8)
    b.cone(0,0,h+5.8,r*1.35,r*1.35,.7,0,24); b.cone(0,0,h+6.5,r*1.5,0,r*2.6,1,24); b.cone(0,0,h+6.3+r*2.5,.35,0,4,3,8); return b.done()
def palace():
    b=B(); b.box(0,0,-10,62,44,24); b.windows(0,-22,0,60,12,16,2)
    for i in range(12): b.cone(-27.5+5*i,-23,0,1.2,1,14,0,14)
    b.box(0,0,14,66,48,2); b.box(0,0,16,44,30,14); b.windows(0,-15,17,42,11,11,2); b.box(0,0,30,47,33,1.6); b.cone(0,0,31.6,15,14.6,9,0,48)
    for i in range(20): a=i*math.tau/20; b.cone(15*math.cos(a),15*math.sin(a),31.6,.9,.9,9,0,10); b.box(14.9*math.cos(a+.157),14.9*math.sin(a+.157),34,1.4,1.4,5,2)
    b.cone(0,0,40.6,16.2,16.2,1.4,0,48); b.dome(0,0,42,14.8,3,1.12); b.cone(0,0,58,2.4,2.0,5,0,16); b.dome(0,0,63,2.4,3,1.2); b.cone(0,0,65,.5,0,12,3,8)
    for s in (-1,1): b.cone(s*27,-16,16,4.6,4.2,16,0,24); b.cone(s*27,-16,32,5.6,0,11,1,24); b.cone(s*27,-16,42.6,.4,0,5,3,8)
    return b.done()
q=random.Random(8); HO=[house(q) for _ in range(9)]; TO=[tower(q) for _ in range(4)]; TE=temple(); PA=palace()
def put(me,x,y,z,rz,s=1): o=bpy.data.objects.new('b',me); col.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,rz); o.scale=(s,)*3; return o
C=Vector((8,330,0)); TI=[(150,14,30),(118,40,26),(88,66,20),(60,92,13)]
def hill(r,a): # terraced rock
    n=mn.noise(Vector((math.cos(a)*2,math.sin(a)*2,r*.012)))*14+mn.noise(Vector((math.cos(a)*7,math.sin(a)*7,r*.05)))*6; r=r+n; z=-60
    for (R,h,_) in TI: z=lerp(z,h,ease((R+13-r)/8))
    return z
bm=bmesh.new(); V=[]
for i in range(150):
    r=i*1.5; V.append([bm.verts.new((C.x+r*math.cos(a),C.y+r*math.sin(a),hill(r,a)+(2.2*mn.noise(Vector((r*math.cos(a)*.11,r*math.sin(a)*.11,2)))) )) for a in (math.tau*k/320 for k in range(320))])
for a,b in zip(V,V[1:]):
    for k in range(320): f=bm.faces.new((a[k],b[k],b[(k+1)%320],a[(k+1)%320])); f.smooth=True; 
bmesh.ops.remove_doubles(bm,verts=V[0],dist=.01); bm.normal_update()
for f in bm.faces: f.material_index=1 if f.normal.z>.8 else 0
me=bpy.data.meshes.new('hill'); bm.to_mesh(me); bm.free(); me.materials.append(rock); me.materials.append(green); col.objects.link(bpy.data.objects.new('hill',me))
for k,(R,h,n) in enumerate(TI):
    for row in range(2):
        for i in range(int(n*1.5)):
            a=-math.pi/2+(i+.5*row+rnd.uniform(-.2,.2))*math.tau/(n*1.5); r=R-3-row*13+rnd.uniform(-2,2); 
            if math.sin(a)>.45: continue
            u=rnd.random(); me=TE if u<.10 else (TO[rnd.randrange(4)] if u<.24 else HO[rnd.randrange(9)]); put(me,C.x+r*math.cos(a),C.y+r*math.sin(a),h-.5,a+math.pi/2+rnd.uniform(-.12,.12),rnd.uniform(.8,1.05)*(.75 if me is TE else 1))
put(PA,C.x,C.y-4,TI[-1][1]+1,.0,1.12)
F_=[o for n,o in model('fir_tree_01').items() if '_c_' in n][0]
for i in range(170):
    R,h,n=TI[rnd.randrange(4)]; a=rnd.uniform(math.pi*.95,math.pi*2.05); r=R+rnd.choice((6,7,-9,-21))+rnd.uniform(-2,2); inst(F_,(C.x+r*math.cos(a),C.y+r*math.sin(a),h-1),rnd.uniform(0,6),rnd.uniform(.45,.95))
# waterfalls
wf=principled('wf',(.9,.95,1),.35,em=(.8,.9,1),es=.25)
for a,k in ((-1.95,0),(-1.35,1),(-1.0,0),(-2.4,1)):
    R,h,_=TI[k]; bm=bmesh.new(); L_=[]
    for j in range(30):
        u=j/29; r=R+15+5*u**.5; w=2.2+2.4*u; z=h+.8-(74 if k==0 else 27)*u*u-1*u; c=Vector((C.x+r*math.cos(a),C.y+r*math.sin(a),z)); t=Vector((-math.sin(a),math.cos(a),0)); L_.append([bm.verts.new(c+t*(x*w)+Vector((math.cos(a),math.sin(a),0))*(1.1*math.sin(x*5+j*.3))) for x in (-1,-.6,-.2,.2,.6,1)])
    for p,s in zip(L_,L_[1:]): [setattr(bm.faces.new((p[i],p[i+1],s[i+1],s[i])),'smooth',True) for i in range(5)]
    me=bpy.data.meshes.new('wf'); bm.to_mesh(me); bm.free(); obj('wf',me,wf)
# sea of clouds: puffy cumulus clusters over a soft floor
cl=principled('cl',(.97,.95,.96),1); fset(cl,Subsurface_Weight=.75,Subsurface_Radius=(9,7.5,6.5),Subsurface_Scale=1.0,Specular_IOR_Level=0,Emission_Color=(1,.72,.62,1),Emission_Strength=.16)
def cumulus(seed):
    q=random.Random(seed); bm=bmesh.new()
    for i in range(34):
        r=q.uniform(5,13); a=q.uniform(0,6.28); d=q.random()**.6*30; bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r,matrix=Matrix.Translation((d*math.cos(a)*1.5,d*math.sin(a),(1-(d/34)**2)*q.uniform(0,17))))
    me=bpy.data.meshes.new('cu'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('cu',me); col.objects.link(o); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.8; m.use_smooth_shade=True
    for sz,st in ((9,5.5),(3.4,2.9),(1.5,1.5)):
        t=bpy.data.textures.new('t','CLOUDS'); t.noise_scale=sz; t.noise_depth=1; t.noise_type='SOFT_NOISE'; m=o.modifiers.new('d','DISPLACE'); m.texture=t; m.strength=st; m.mid_level=.45
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(cl); return me
CU=[cumulus(i) for i in range(5)]
def cloud(x,y,z,s): o=bpy.data.objects.new('cu',CU[rnd.randrange(5)]); col.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,rnd.uniform(0,6.28)); o.scale=(s*rnd.uniform(.9,1.3),s*rnd.uniform(.9,1.3),s*rnd.uniform(.7,1.05))
for i in range(120):
    y=rnd.uniform(60,360); x=C.x+rnd.uniform(-1,1)*(60+y*.6); d=math.hypot(x-C.x,y-C.y)
    if d<165: continue
    cloud(x,y,-28+rnd.uniform(-8,6),rnd.uniform(.7,1.3))
for i in range(46): a=rnd.uniform(math.pi*.9,math.pi*2.1); r=rnd.uniform(158,185); cloud(C.x+r*math.cos(a),C.y+r*math.sin(a),-16+rnd.uniform(-6,8),rnd.uniform(.5,.95))
for i in range(130): y=rnd.uniform(520,2600); cloud(rnd.uniform(-1,1)*y*.75,y,-34+rnd.uniform(-10,25),rnd.uniform(1.6,3.6))
for x,y,z,s in ((-95,210,52,.42),(120,250,85,.5),(-150,420,130,.9),(190,480,175,1.1)): cloud(x,y,z,s)
box('cf',6000,6000,1,cl,(0,1500,-48))
# flyers
def fly(H,q,i):
    for sd,g in(('.L',1),('.R',-1)): H.rot('upperarm01'+sd,('Y',-g*.85),('X',2.75 if (i+(g>0))%2 else -.25)); H.rot('lowerarm01'+sd,('X',.08)); H.rot('upperleg01'+sd,('Y',-g*.07),('X',-.10-.18*(g>0))); H.rot('lowerleg01'+sd,('X',-.15-.5*(g>0))); H.rot('foot'+sd,('X',-.7))
    H.rot('neck02',('X',.75)); H.rot('spine03',('X',.12))
FL=[mh.extra(col,i,fly) for i in (4,1,7,12,3)]
tr=glow('trail',(1,.72,.35),.13,pw=2.2,lo=0,hi=1.4); 
FY=[]
for k,(x,y,z,h,sp) in enumerate(((-1.5,3.6,63.75,.72,.55),(1.9,8.5,66.0,-.55,.8),(-3.6,17,68.6,.6,1.6),(-9.5,60,75,.5,4),(12,75,66,.2,4),(-16,95,72,.9,5),(20,120,86,-.6,5),(5,130,92,-.4,5))):
    o=inst(FL[k%5],(x,y,z)); o.rotation_mode='QUATERNION'; m=glow(f'tr{k}',(1,.72,.35),.13,pw=2.2,lo=0,hi=1.4); L_=9 if k else 4; c=shaft(.0 if k==0 else .06,.10 if k==0 else .22,L_,m,(0,0,0),(0,0,0),20); FY.append((o,c,gain(m),Vector((x,y,z)),h,sp,L_))
setup(60,1500); S=os.environ.get('SHOT','city'); LP=[(n,n.inputs[1].default_value) for n in sc.world.node_tree.nodes if n.type=='BACKGROUND']; SU=next(o for o in bpy.data.objects if o.name=='sun').data; g0=FY[1][2].default_value; scr=[random.Random(i).uniform(0,6) for i in range(8)]
def pose(t):
    d=S=='dark'; u=t-tl.SH[S][0]; off=(1-ex(u,.55,.75)) if d else 1
    for k,(o,c,g,p,h,sp,L_) in enumerate(FY):
        v=Vector((math.sin(h),math.cos(h),.14)).normalized(); q=p+v*sp*(u+(.4 if d else 0)); R=Matrix.Rotation(-h,3,'Z')@Matrix.Rotation(-1.36+.06*math.sin(t*2+k),3,'X')@Matrix.Rotation(.12*math.sin(t*1.3+k),3,'Y')
        if d:
            f=max(0,u-.7); q=q-Vector((0,0,4.9*f*f)); R=Matrix.Rotation(f*(2.2+.3*k),3,'X')@Matrix.Rotation(f*1.7*(-1)**k,3,'Y')@R
        o.location=q; o.rotation_quaternion=R.to_quaternion(); o.location.z+=.06*math.sin(t*1.8+scr[k]); c.location=q-v*(L_/2+(.6 if k else .95)); c.rotation_euler=v.to_track_quat('Z','Y').to_euler(); g.default_value=g0*off
    if d:
        for n,v in LP: n.inputs[1].default_value=v*lerp(.10,.34,off)
        SU.energy=5.2*lerp(.05,.45,off); setemis(win,3.2*(off if u<.55 else (1 if (u*17)%1<off else 0)))
        look(Vector((0,0,63.5))+hand(t,.05),(4.5,200,82),25)
    else: look(Vector((-.7+.35*u,-3+1.5*u,62.9+.25*u))+hand(t,.012),(4.5,200,82-1.2*u),25)
run(S,pose)
