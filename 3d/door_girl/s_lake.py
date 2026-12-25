from kit import *; import mh
S_=os.environ.get('SHOT','lake')
world('kloofendal_48d_partly_cloudy_puresky',.75,2.4,.55); sun(3.6,(1,.88,.72),.62,-2.3,.01)
bed=tex('brown_mud_leaves_01',7,(.62,.55,.48),1,.55,dist=.03); shore=tex('coast_sand_rocks_02',6,(.85,.85,.82),1,dist=.04); rockm=tex('rock_face_03',30,(.75,.75,.8),1,dist=.05); grass=tex('aerial_grass_rock',26,(.8,1.0,.55),.8)
def gz(x,y):
    d=math.hypot(x*.8,(y-46))/33; b=ease((d-.55)/.6); n=mn.noise(Vector((x*.09,y*.09,2))); return lerp(-7+1.2*n,.0+.5*n*max(0,d-1),b)+(max(0,d-1.25)**1.3*8*(1+.6*n) if y>40 or abs(x)>32 else 0)
bm=bmesh.new(); V=[[bm.verts.new((-110+220*i/200,-14+230*j/200,gz(-110+220*i/200,-14+230*j/200))) for i in range(201)] for j in range(201)]
for a,b in zip(V,V[1:]):
    for i in range(200): f=bm.faces.new((a[i],a[i+1],b[i+1],b[i])); f.smooth=True; c=f.calc_center_median(); f.material_index=0 if c.z<-1.2 else (1 if math.hypot(c.x*.8,c.y-46)<41 or c.y<5 else 2)
me=bpy.data.meshes.new('gd'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in (bed,shore,grass)]; col.objects.link(bpy.data.objects.new('gd',me))
for k,(R_,h) in enumerate(((330,95),(560,190))):
    bm=bmesh.new(); V=[[bm.verts.new(((R_+j*22+9*mn.noise(Vector((i*.1,j*.3,k))))*math.cos(math.pi*(.02+.96*i/240)),(R_+j*22)*math.sin(math.pi*(.02+.96*i/240)),-5+h*(j/8)*(.55+.9*abs(mn.noise(Vector((i*.028,k*3,1))))+.16*mn.noise(Vector((i*.10,j*.3,k)))+.04*mn.noise(Vector((i*.4,j*.9,k)))) )) for i in range(241)] for j in range(9)]
    for a,b in zip(V,V[1:]):
        for i in range(240): bm.faces.new((a[i],a[i+1],b[i+1],b[i])).smooth=True
    me=bpy.data.meshes.new('mt'); bm.to_mesh(me); bm.free(); obj('mt',me,rockm)
F_=[o for n,o in model('fir_tree_01').items() if '_c_' in n or '_b_' in n]
for i in range(260):
    a=rnd.uniform(-.15,math.pi+.15); r=rnd.uniform(50,105); x,y=r*math.cos(a)*1.15,46+r*math.sin(a); inst(F_[rnd.randrange(2)],(x,y,gz(x,y)-.3),rnd.uniform(0,6),rnd.uniform(.7,1.25))
B1=next(iter(model('namaqualand_boulder_02').values())); 
for i in range(60): a=rnd.uniform(0,6.28); r=rnd.uniform(24,37); x,y=r*math.cos(a)*1.2,46+r*math.sin(a); inst(B1,(x,y,gz(x,y)),rnd.uniform(0,6),rnd.uniform(.6,2.2))
water=principled('water',(.62,.90,.95),.015); fset(water,Transmission_Weight=.93,IOR=1.33)
nt=water.node_tree; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); va=nt.nodes.new('ShaderNodeVolumeAbsorption'); va.inputs[0].default_value=(.12,.55,.72,1); va.inputs[1].default_value=.022; nt.links.new(va.outputs[0],out.inputs['Volume'])
foam=principled('foam',(.85,.93,.97),.4)
# the lake itself, as a flying blob
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1); D0=[v.co.copy() for v in bm.verts]
for f in bm.faces: f.smooth=True
me=bpy.data.meshes.new('blob'); bm.to_mesh(me); bm.free(); BL=obj('blob',me,water)
def blob(t,c,rx,rz,k=1):
    co=[]
    for d in D0:
        n=mn.noise(d*1.5+Vector((0,t*.55,t*.3)))*.22+mn.noise(d*3.6+Vector((t*.9,0,7)))*.085+mn.noise(d*8+Vector((0,3,t*1.8)))*.022; r=1+n*k; co+=[c[0]+d.x*r*rx,c[1]+d.y*r*rx,c[2]+d.z*r*rz]
    BL.data.vertices.foreach_set('co',co); BL.data.update()
DR=[]; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); [setattr(f,'smooth',True) for f in bm.faces]; dm=bpy.data.meshes.new('dr'); bm.to_mesh(dm); bm.free(); dm.materials.append(water)
for i in range(260): o=bpy.data.objects.new('dr',dm); col.objects.link(o); DR.append((o,rnd.uniform(0,6.28),rnd.random(),rnd.random(),rnd.uniform(.05,.26)))
# stranded fish and a rowing boat in the mud
fm=principled('fish',(.62,.66,.70),.25,.5); FI=[]
fr=[[(x,w*math.cos(a),h*math.sin(a)) for a in (math.tau*i/10 for i in range(10))] for x,w,h in ((-.5,.01,.20),(-.40,.02,.07),(-.2,.07,.14),(.1,.10,.19),(.35,.07,.13),(.48,.02,.04))]
for i in range(26): x=rnd.uniform(-15,15); y=rnd.uniform(17,46); o=loft('fi',fr,fm,None,(x,y,gz(x,y)+.12),1); s=rnd.uniform(1.0,1.9); o.scale=(s,)*3; FI.append((o,rnd.uniform(0,6),rnd.uniform(0,6)))
wd=tex('wood_cabinet_worn_long',2,(.8,.6,.45),.8,world=False); rg=[[(x,w*c,z0+(1-abs(c))*-.0+(.55 if abs(c)>.9 else (.1 if abs(c)>.5 else -.05))) for c in (-1,-.75,-.3,.3,.75,1)] for x,w,z0 in ((-1.9,.55,.1),(-1,.75,0),(0,.8,0),(1,.68,.04),(1.9,.08,.25))]
bm=bmesh.new(); VV=[[bm.verts.new(p) for p in r] for r in rg]; [bm.faces.new((a[i],a[i+1],b[i+1],b[i])) for a,b in zip(VV,VV[1:]) for i in range(5)]; bm.faces.new(VV[0]); me=bpy.data.meshes.new('boat'); bm.to_mesh(me); bm.free(); bo=obj('boat',me,wd,None,(5.2,22,gz(5.2,22)+.35),(.32,.05,.7)); bo.modifiers.new('s','SOLIDIFY').thickness=.06; bo.scale=(1.5,)*3
E_=mh.elara(col); E_.root.location=(0,3.4,gz(0,3.4)+.02); E_.root.rotation_euler=(0,0,0)
aim((-2.2,.4,3),(0,3.4,1.3),1.2,1.6,(1,.9,.8),90)
SM=principled('spray',(.93,.97,1),.55,em=(.75,.9,1),es=.12); fset(SM,Transmission_Weight=.35)
sm=bpy.data.meshes.new('sp'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); [setattr(f,'smooth',True) for f in bm.faces]; bm.to_mesh(sm); bm.free(); sm.materials.append(SM); SPY=[]
for i in range(0 if S_=='lake' else 1500): o=bpy.data.objects.new('sp',sm); col.objects.link(o); SPY.append((o,rnd.uniform(0,6.28),rnd.random(),rnd.uniform(7,21),rnd.uniform(.03,.24)**1.15,rnd.uniform(0,.16)))
PL=box('wl',150,150,.02,water,(0,46,-1.0)); PL.hide_render=True
setup(20,700)
def pose(t):
    if S_=='lake': u=t-tl.SH['lake'][0]; up=ex(u,-.9,2.4); arm=1; c=(0,46,lerp(5,21,up)); rx,rz=15.5,11.5; fall=0
    else: u=t-tl.SH['splash'][0]; arm=1-ex(u,.0,.35); f=max(0,u-.12); fall=f; c=(0,46,21-4.9*f*f*2.2); sq=ex(u,.9,1.4); rx,rz=15.5*(1+1.0*sq),11.5*(1-.72*sq)
    blob(t,c,rx,rz,1+1.4*min(1,fall))
    E_.stand(arm=.75,elbow=.2,lean=-.05*arm,head=.32)
    for sd,g in(('.L',1),('.R',-1)): E_.rot('upperarm01'+sd,('Y',g*(.72*arm-.75*(1-arm))),('X',.18*arm)); E_.rot('lowerarm01'+sd,('Y',g*.55*arm),('X',.12)); E_.rot('lowerarm02'+sd,('Z',.0))
    if S_!='lake' and u>.45: E_.stand(arm=.62,elbow=.7,lean=-.12,head=.38)
    for o,a,r,h,s in DR:
        if S_=='lake': z=(h-u*.55)%1; R=13*r**.5; o.location=(R*math.cos(a),46+R*math.sin(a),lerp(-5,c[2]-rz*.8,z)); o.scale=(s,s,s*2.4)
        else: q=fall; o.location=(17*math.cos(a)*(1+q*(.5+r)),46+17*math.sin(a)*(1+q*(.5+r)),21*h+9*q*r*2-9*q*q+3); o.scale=(s*2.2,)*3
    for o,a,r,v,s,d in SPY:   # crown of spray thrown up where the lake lands
        q=u-1.0-d; o.hide_render=q<0; R=15+q*(4+9*r); o.location=(R*math.cos(a),46+R*math.sin(a),-1+v*max(q,0)-4.9*q*q); o.scale=(s,s,s*1.7)
    for o,a,b in FI: j=abs(math.sin(t*9+a)); o.location.z=gz(o.location.x,o.location.y)+.12+.42*j; o.rotation_euler=(1.4*math.sin(t*9+a),.5*math.sin(t*13+a),b+t*.4)
    if S_=='lake': look(Vector((1.35-.18*u,-1.9+.25*u,1.25))+hand(t,.01),(.1,20,8.6),21)
    else: look(Vector((1.0,-1.6,1.35))+hand(t,.03*(1+u)),(.1,20,7.6),21)
run(S_,pose)
