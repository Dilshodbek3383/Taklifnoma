from kit import *; import mh
world('qwantani_night_puresky',.10,2.2,.13,(.45,.62,1.35))
fl=tex('marble_tiles',5,(.62,.60,.60),.5,.7); st=tex('marble_01',4,(.75,.72,.68),.5,.9,sat=.6); sd=tex('large_sandstone_blocks_01',5,(.8,.74,.66),.8,sat=.6); gold=principled('gold',(.95,.62,.20),.28,1)
box('fl',80,80,.4,fl,(0,10,-.2)); 
for i in range(3): cyl('st',3.6-.45*i,.16,st,(0,0,.08+.16*i),None,(0,0,0),96,smooth=False)
for i in range(3): cyl('rg',3.62-.45*i,.03,gold,(0,0,.14+.16*i),None,(0,0,0),96)
def column(x,y,h,r=.55):
    me=getattr(column,'me',None)
    if not me:
        bm=bmesh.new(); n=80; rs=[(0,1.0),(.02,1),(.5,.95),(1,.84)]; R=[[bm.verts.new(((k*(1-.07*abs(math.sin(a*10))))*math.cos(a),(k*(1-.07*abs(math.sin(a*10))))*math.sin(a),z)) for a in (math.tau*i/n for i in range(n))] for z,k in rs]
        for a,b in zip(R,R[1:]):
            for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])).smooth=False
        me=bpy.data.meshes.new('colm'); bm.to_mesh(me); bm.free(); me.materials.append(st); column.me=me
    o=bpy.data.objects.new('cl',me); col.objects.link(o); o.location=(x,y,.5); o.scale=(r,r,h)
    box('cb',r*2.6,r*2.6,.5,st,(x,y,.25),bev=.05); cyl('cc',r*1.02,.35,gold,(x,y,h+.55),None,(0,0,0),48,r*1.35); box('ca',r*3,r*3,.4,st,(x,y,h+.9),bev=.05)
# grand temple behind
Y=21
for i in range(8): box('sp',30-1.0*i,9-.5*i,.32,st,(0,Y+2+.25*i,.16+.32*i),bev=.03)
def raise_(f,dz): 
    old=set(bpy.data.objects); f(); 
    for o in set(bpy.data.objects)-old: o.location.z+=dz
raise_(lambda:[column(-9.6+3.84*i,Y+1.6,10,.75) for i in range(6)],2.4)
box('en',23.5,5,1.5,sd,(0,Y+3.5,14.0),bev=.08); box('en2',24.6,5.6,.45,st,(0,Y+3.4,14.95),bev=.08)
bm=bmesh.new(); v=[bm.verts.new(p) for p in ((-12.3,Y+.7,15.1),(12.3,Y+.7,15.1),(0,Y+.7,19.6),(-12.3,Y+9,15.1),(12.3,Y+9,15.1),(0,Y+9,19.6))]; [bm.faces.new([v[i] for i in f]) for f in ((0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1))]; me=bpy.data.meshes.new('pd'); bm.to_mesh(me); bm.free(); obj('pd',me,sd)
cyl('sunr',1.5,.2,gold,(0,Y+.6,16.7),None,(math.pi/2,0,0),64); box('cella',19,6,12,sd,(0,Y+7.5,8)); box('dr',3.6,.4,7,emis('dr',(1,.5,.16),.8),(0,Y+4.4,5.5))
for i in range(4):
    for s in (-1,1): column(s*8.2,5.0+i*4.3,7.5,.5); 
for s in (-1,1): box('ar',1.6,16,.9,sd,(s*8.2,11.4,9.05),bev=.06)
G=next(iter(model('gothic_statue').values())); 
for s in (-1,1): box('pd',1.7,1.7,1.7,st,(s*5.7,16.5,.85),bev=.06); inst(G,(s*5.7,16.5,1.6),-s*.4,1.55)
fire=emis('fire',(1,.42,.08),32)
for x,y in ((-6.6,7.2),(6.6,7.2),(-6.6,12.5),(6.6,12.5),(-5,19),(5,19)):
    cyl('bz',.22,1.2,gold,(x,y,.6),None,(0,0,0),24,.12); cyl('bw',.2,.3,gold,(x,y,1.3),None,(0,0,0),24,.45)
    for k in range(5): loft('fl',[ell(z*1.1,.16*math.sin(math.pi*min(1,z*1.1+.12))*rnd.uniform(.6,1),.16*math.sin(math.pi*min(1,z*1.1+.12)),.05*math.sin(z*7+k),.05*math.cos(z*6+k*2),8) for z in (0,.15,.35,.55,.8)],fire,None,(x+rnd.uniform(-.16,.16),y+rnd.uniform(-.16,.16),1.4),1)
    l=bpy.data.lights.new('f','POINT'); l.energy=620; l.color=(1,.45,.13); l.shadow_soft_size=.25; o=bpy.data.objects.new('f',l); col.objects.link(o); o.location=(x,y,2.1)
# crowd ring facing her
X=[mh.extra(col,i,mh.cheer if i%3 else None) for i in range(14)]
for ring,(R,n) in enumerate(((4.3,24),(5.1,28),(5.9,30))):
    for i in range(n):
        a=math.radians(-28)+math.radians(236)*(i+.5*(ring%2))/n+rnd.uniform(-.03,.03); r=R+rnd.uniform(-.2,.2); x,y=r*math.cos(a),r*math.sin(a)
        if (abs(x)>5.8 and any(abs(y-c)<1.0 for c in (5,7.2,9.3))): continue
        inst(X[rnd.randrange(14)],(x,y,0),math.atan2(x,-y)+rnd.uniform(-.25,.25),rnd.uniform(.96,1.05))
E_=mh.elara(col); E_.stand(arm=.62,elbow=.18,lean=-.05,head=-.35); E_.root.location=(0,0,.48)
for sd,g in(('.L',1),('.R',-1)): E_.rot('lowerarm01'+sd,('X',.35),('Z',-g*.9))
# divine beam
spot((0,.0,38),(0,0,0),.115,(1,.80,.42),150000,.25,.35); 
for r0,r1,k in ((1.75,1.45,.085),(1.0,.8,.15),(.45,.35,.16)): shaft(r0,r1,40,glow(f'bm{r0}',(1,.72,.32),k,pw=1.3,lo=.6,hi=1.5),(0,0,20.4))
dust=emis('dust',(1,.75,.35),26,False)
for i in range(170):
    a=rnd.uniform(0,6.28); r=1.6*rnd.random()**.5; z=.6+rnd.random()**1.4*9; cyl('d',rnd.uniform(.004,.013),.01,dust,(r*math.cos(a),r*math.sin(a),z),seg=6)
aim((0,-3,7),(0,7,1),8,2,(1,.72,.4),260)
look((.45,-5.6,1.75),(0,3,3.35),22)
setup(7,60); shoot('plaza')
