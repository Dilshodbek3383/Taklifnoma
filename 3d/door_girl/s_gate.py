from kit import *
fset(M['coat'],Base_Color=(.20,.045,.03,1),Roughness=.75,Coat_Weight=0)
stone=tex('large_sandstone_blocks_01',7,(.62,.60,.62),.9,1.0,sat=.45,dist=.02); step=tex('large_sandstone_blocks_01',9,(.50,.49,.52),.6,1.0,sat=.4,dist=.012); moss=tex('mossy_rock',9,(.75,.75,.78),1.0,dist=.03)
world('qwantani_moonrise_puresky',.55,2.3,.45,(.85,.9,1.15))
sun(1.1,(.55,.7,1),.75,-2.2,.03)
# terrace + stairs
box('g',21,16,1,step,(0,-16.6,-4.12),bev=.05)
for i in range(14): box('st',17-.0*i,1.0,.35,step,(0,-9+.62*i,-3.55+.25*i),bev=.03)
box('pl',26,14,1.2,step,(0,6.2,-.62),bev=.05)
# gate
G=5.4; d=model('large_castle_door'); Y=9.0; ld=[]
for n,o in d.items():
    if 'frame' in n: inst(o,(0,Y,0),0,(G,)*3)
    else: ld.append((n,inst(o,(o.location.x*G,Y+o.location.y*G,o.location.z*G),0,G)))
op=.55
for n,q in ld: q.rotation_euler=(0,0,(1 if 'left' in n else -1)*op)
for s in (-1,1):
    box('jamb',3.4,4,19,stone,(s*7.2,Y+.6,9),bev=.12); box('pil',2.0,1.6,17,stone,(s*8.6,Y-1.6,8.2),bev=.1); box('cap',2.8,2.4,1.1,stone,(s*8.6,Y-1.6,17),bev=.12); box('bas',2.8,2.4,1.5,stone,(s*8.6,Y-1.6,.7),bev=.12)
    box('wall',7,5,20,stone,(s*12.3,Y+2.6,9),bev=.1)
box('lin',19,4.4,3.6,stone,(0,Y+.4,19.2),bev=.15); box('lin2',21,5.2,1.0,stone,(0,Y+.2,21.4),bev=.1); box('fill',12,3.4,3,stone,(0,Y+.9,16.6),bev=.05)
L_=next(iter(model('lion_head').values())); inst(L_,(0,Y-1.9,18.0),0,6)
S_=next(iter(model('gothic_statue').values()))
for s in (-1,1): box('ped',3,3,2.6,stone,(s*8.4,-1.0,1.0),bev=.12); inst(S_,(s*8.4,-1.0,2.2),-s*.5,2.9)
# inside: light void
box('in',26,1,30,emis('void',(.55,.86,1),3.5),(0,Y+15,12))
aim((0,Y+9,7),(0,-10,0),9,13,(.6,.87,1),16000)
for s in (-1,1): box('inw',1,14,30,stone,(s*8,Y+9,12))
for i,(w0,w1,a) in enumerate(((1.2,4.4,.0),(.7,2.4,.10),(.7,2.8,-.12))):
    shaft(w0,w1,20,glow(f'ry{i}',(.55,.85,1),.13,pw=1.6,lo=1,hi=0),(math.sin(a)*10,Y-10.5,4.6),(math.pi/2+.16,0,a))
# cliffs: one displaced mountain mesh with a notch for the gate
def cliff(x,y):
    d=max(0,abs(x)-10.5); back=max(0,y-(Y+1.5)); h=(d**.82*5.2 if d>0 else 0)*min(1,max(0,(y+16)/9))
    h=max(h,min(60,back*3.6+ (24 if back>0 else 0)) if abs(x)<16 else 0) if y>Y+3.5 else h
    n=mn.noise(Vector((x*.07,y*.07,1)))*7+mn.noise(Vector((x*.19,y*.19,h*.05)))*4+mn.noise(Vector((x*.5,y*.5,3)))*1.3
    return -4.0+(h+n*min(1,h/9) if h>0 else .15*n*0)
bm=bmesh.new(); nx,ny=230,130; V=[[None]*(nx+1) for _ in range(ny+1)]
for j in range(ny+1):
    for i in range(nx+1):
        x=-58+116*i/nx; y=-26+72*j/ny; z=min(cliff(x,y),46+6*mn.noise(Vector((x*.06,y*.06,9)))); V[j][i]=bm.verts.new((x+1.6*mn.noise(Vector((z*.16,y*.12,x*.1)))*min(1,max(0,(z+4)/6)),y+2.4*mn.noise(Vector((x*.14,z*.2,5)))*min(1,max(0,(z+4)/6)),z))
for j in range(ny):
    for i in range(nx): bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i])).smooth=True
bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)<9.2 and v.co.z<20.5 and Y-1<v.co.y<Y+22],context='VERTS'); me=bpy.data.meshes.new('mt'); bm.to_mesh(me); bm.free(); obj('mt',me,tex('rock_face_03',9,(.62,.62,.68),1.0,dist=.06,sat=.5,var=.5))
B1=next(iter(model('namaqualand_boulder_02').values()))
for s_ in (-1,1):
    for x,y,k in ((10.6,-6,1.3),(12.5,-9.5,2.2),(10.2,-12.5,.9),(9.6,-3.4,.7)): inst(B1,(s_*x,y,-3.9),rnd.uniform(0,6),k)
F_=[o for n,o in model('fir_tree_01').items() if '_c_' in n or '_b_' in n]
for x,y,k in ((-12.8,-4,.75),(13.3,-5.5,.85),(-15.5,-9,1.0),(16.5,-10,1.05),(-11.8,-13,.45),(12.4,-13.5,.5),(-19,-2,.9),(20,-3,.95),(-24,3,1),(25,4,1.0),(-27,10,.9),(28,12,.9)): inst(F_[rnd.randrange(2)],(x,y,max(-4,cliff(x,y))-.4),rnd.uniform(0,6),k)
import mh
S_=os.environ.get('SHOT','gate'); E_=mh.doorman(col)
K1=aim((-3,-10,1.5),(-.55,-7.2,-1.6),1.5,2.5,(.6,.72,1),45); K2=aim((2,-5.0,1.5),(-.55,-7.2,-1.4),1.2,2,(.6,.88,1),70); VL=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.energy>10000][0]; VM=bpy.data.materials['void']; RG=[(gain(bpy.data.materials[f'ry{i}']),gain(bpy.data.materials[f'ry{i}']).default_value) for i in range(3)]
eye=emis('eye',(1,.10,.02),60); EY=[loft('ey',[ell(-.17,.02,.01,n=12),ell(-.08,.20,.05,n=12),ell(0,.30,.07,n=12),ell(.08,.24,.05,n=12),ell(.15,.02,.01,n=12)],eye,None,(s*.62,Y+1.6,8.6),1) for s in (-1,1)]
for o,s in zip(EY,(-1,1)): o.rotation_euler=(0,s*.28,0); o.scale=(1.35,1,1.15); o.hide_render=True
WB=[n for n in sc.world.node_tree.nodes if n.type=='MAP_RANGE'][0]; w0=(WB.inputs[3].default_value,WB.inputs[4].default_value); SU=[o for o in bpy.data.objects if o.name=='sun'][0].data
EL=aim((0,Y+2.4,8.5),(0,-10,-3),2,2,(1,.12,.03),0)
setup(8,60)
def stairz(y): return -3.375+.25*max(-1,min(13,math.floor((y+9+.5)/.62))) if y>-9.5 else -3.62
def pose(t):
    if S_=='gate':
        u=t-tl.SH['gate'][0]; op=ex(u,4.0,6.1); op=op*.30+.0; li=ex(u,3.95,5.1)
        w=min(u,3.4); y=-11.2+1.09*w; a=1-ex(u,3.1,3.45); dz=mh.walk(E_,u*4.6,a,lean=.05,head=.22*ex(u,1.4,2.2)); 
        yf=y; z=lerp(stairz(yf-.31),stairz(yf+.31),.5+.5*math.sin(((yf+9)/.62%1-.5)*math.pi)) if yf>-9.4 else -3.62
        E_.root.location=(-.55,yf-.10*ex(u,5.0,5.6),z+dz+.02); E_.root.rotation_euler=(0,0,0)
        if u>5.0: E_.stand(arm=.72,elbow=.3,lean=-.06*ex(u,5.0,5.3),head=.22)
        sh=.0 if u<4.0 else .035*(1-ex(u,4.5,6.1)); look(Vector((.75,-15.4+.42*u,-2.05+.06*u))+hand(t,.008)+Vector((sh*math.sin(t*61),0,sh*math.sin(t*47))),(-.25,0,4.4),22)
        for m in EY: m.hide_render=True
    else:
        u=t-tl.SH['eyes'][0]; op=lerp(.30,.52,ex(u,.1,.9)); li=0; E_.stand(arm=.72,elbow=.35,lean=-.05,head=.25); E_.root.location=(-.55,-7.7-.25*ex(u,1.0,1.7),stairz(-7.7)+.02); on=(1 if u>.95 else 0)*(0 if .99<u<1.06 else 1); bl=1-.92*(math.exp(-((u-2.05)/.055)**2))
        for m,s in zip(EY,(-1,1)): m.hide_render=not on; m.scale=(2.0,1,1.9*bl); m.location=(s*.78+.02*math.sin(t*1.1),Y+1.6,8.0+.25*ex(u,1,3.6)+.03*math.sin(t*1.7))
        EL.data.energy=1500*on*bl; look(Vector((.62,-14.2+.55*u,-1.75+.05*u))+hand(t,.008),(-.12,0,4.7),lerp(24,28,ex(u,1,3.6)))
    for n,q in ld: q.rotation_euler=(0,0,(1 if 'left' in n else -1)*op*1.8)
    fk=1+.06*math.sin(t*29)
    setemis(VM,3.5*li*fk+.0); VL.data.energy=16000*li*fk
    for g,v in RG: g.default_value=v*li*fk
    k=1 if S_=='gate' else .42; WB.inputs[3].default_value=w0[0]*k; WB.inputs[4].default_value=w0[1]*k; SU.energy=1.1*k
run(S_,pose)
