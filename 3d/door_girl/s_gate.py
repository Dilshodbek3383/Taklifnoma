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
E_=mh.elara(col); E_.stand(arm=.74,elbow=.12,head=-.12); E_.root.location=(-.55,-7.2,-2.72)
aim((-3,-10,1.5),(-.55,-7.2,-1.6),1.5,2.5,(.6,.72,1),45); aim((2,-5.0,1.5),(-.55,-7.2,-1.4),1.2,2,(.6,.88,1),70)
look((.75,-13.6,-1.75),(-.25,0,4.9),21)
setup(8,60); shoot('gate')
