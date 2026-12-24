# EP1 "They laughed": python ep1.py OUT W H SPP f0 f1 step
from lib import *
import lib
rnd=random.Random(4)
AMBER=(1,.42,.08)
def cl(y): return -.0105*max(0,y-58)**2 if y<130 else -.0105*72**2-1.512*(y-130)      # road centreline, bends left after y=58
from mathutils import noise as mn
def N(x,y,s,seed=0): return mn.noise(Vector((x*s,y*s,seed)))
def ground(s,y):       # height at signed distance s from the centreline
    x=cl(y)+s
    if abs(s)<=5.3: return 0
    if s<0:
        d=-s-5.3; return min(d*1.1,1.5+d*.5)+ (min(d,6)/6)*(3.2*N(x,y,.09)+1.1*N(x,y,.33,3)+.35*N(x,y,1.1,5))
    d=s-5.3-.9; 
    if d<0: return -.03
    return max(-75,-d*1.0-.03*d*d*.3+(min(d,5)/5)*(3*N(x,y,.08,7)+.9*N(x,y,.4,9)))
def noisy(name,c1,c2,scale,rough,bump,dist):
    m=principled(name,c1,rough); nt=m.node_tree; n=nt.nodes; L=nt.links; b=next(q for q in n if q.type=='BSDF_PRINCIPLED')
    g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],t.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.66; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; L.new(t.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
rock=noisy('rock',(.028,.026,.026),(.10,.092,.085),.9,.85,1,.35)
dirt=noisy('dirt',(.02,.02,.016),(.055,.05,.04),2.2,.9,.8,.1)
road=noisy('road',(.022,.022,.025),(.05,.05,.054),1.3,.5,.12,.02)
nt=road.node_tree; b_=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); g_=nt.nodes.new('ShaderNodeNewGeometry')
fn=nt.nodes.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value=70; nt.links.new(g_.outputs['Position'],fn.inputs['Vector'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.008; nt.links.new(fn.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b_.inputs['Normal'])
def strip(name,ss,ys,mat,z=None,smooth=True):
    bm=bmesh.new(); V=[[bm.verts.new((cl(y)+s,y,ground(s,y) if z is None else z)) for s in ss] for y in ys]
    for a,b in zip(V,V[1:]):
        for i in range(len(ss)-1): bm.faces.new((a[i],a[i+1],b[i+1],b[i])).smooth=smooth
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,mat)
ys=[-90+1.0*i for i in range(230)]
strip('road',[-5.3+.53*i for i in range(21)],ys,road)
strip('hill',[-5.3-.55*i**1.22 for i in range(46)][::-1],ys,rock); strip('drop',[5.3+.5*i**1.25 for i in range(46)],ys,dirt)
wl=noisy('wl',(.2,.2,.19),(.62,.62,.58),6,.55,.1,.004); yl=noisy('yl',(.25,.14,.02),(.7,.4,.05),6,.55,.1,.004)
strip('e1',[-4.55,-4.42],ys,wl,.006); strip('e2',[4.42,4.55],ys,wl,.006); strip('m1',[-.2,-.09],ys,yl,.006); strip('m2',[.09,.2],ys,yl,.006)
for q in range(-9,9): box('sl',.4,.4,.006,wl if q%2 else M['black'],(q*.5+.25,8.6,.008)); box('sl',.4,.4,.006,M['black'] if q%2 else wl,(q*.5+.25,9.1,.008))
# guardrail along the drop with a gap where she hits
YC=78.0; XC=cl(YC)+4.95
galv=principled('galv',(.42,.43,.45),.38,.9)
def rail(ys_,off=lambda y:(0,0)):
    prof=[(0,.42),(.05,.47),(.05,.53),(0,.58),(.05,.63),(.05,.69),(0,.74)]
    bm=bmesh.new(); V=[[bm.verts.new((cl(y)+4.95-p+off(y)[0],y,z+off(y)[1])) for p,z in prof] for y in ys_]
    for a,b in zip(V,V[1:]):
        for i in range(6): bm.faces.new((a[i],a[i+1],b[i+1],b[i])).smooth=True
    me=bpy.data.meshes.new('rail'); bm.to_mesh(me); bm.free(); o=obj('rail',me,galv); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.012
    for i_,y in enumerate(ys_[::4]): box('post',.09,.14,.85,galv,(cl(y)+5.05,y,.4)); i_%4==0 and box('rf',.012,.07,.1,emis('refl',AMBER,.7),(cl(y)+4.9+off(y)[0],y,.58+off(y)[1]))
    return o
rail([-60+.5*i for i in range(2*int(YC-1.6+60))]); rail([YC+2.2+.5*i for i in range(100)])
bent=rail([YC-1.6+.19*i for i in range(21)],lambda y:(.95*math.sin(math.pi*(y-YC+1.6)/3.8)**.8 if YC-1.6<y<YC+2.2 else 0,-.18*math.sin(math.pi*max(0,min(1,(y-YC+1.6)/3.8)))))
straight=rail([YC-1.6+.19*i for i in range(21)])
# conifers
def conifer(seed):
    q=random.Random(seed); bm=bmesh.new(); h=1.0
    for i in range(6):
        a,b=i*math.tau/6,(i+1)*math.tau/6; bm.faces.new([bm.verts.new(p) for p in ((.018*math.cos(a),.018*math.sin(a),0),(.018*math.cos(b),.018*math.sin(b),0),(0,0,.97))])
    z=.1
    while z<.98:
        for k in range(q.randint(6,9)):
            a=q.uniform(0,math.tau); L_=(.23*(1-z)**.8+.012)*q.uniform(.7,1.15); d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-d.y,d.x,0)); dr=q.uniform(.25,.5)
            for j in range(9):   # needle sprays on both sides of a drooping branch
                u=(j+.6)/9; c0=d*L_*u+Vector((0,0,z-dr*L_*u*u)); w=.055*(1-.75*u)*(1-z*.55)
                for sg in (-1,1):
                    tip=c0+sd*sg*w+d*w*.8-Vector((0,0,w*.45)); bm.faces.new([bm.verts.new(p) for p in (c0-d*.008,c0+d*.010,tip)])
        z+=.030*(1.25-z*.5)
    me=bpy.data.meshes.new('con'); bm.to_mesh(me); bm.free(); return me
fir=noisy('fir',(.008,.018,.012),(.025,.05,.03),3,.7,0,.01); CON=[conifer(i) for i in range(5)]
for m in CON: m.materials.append(fir)
def tree(s,y,h):
    o=bpy.data.objects.new('t',rnd.choice(CON)); col.objects.link(o); o.location=(cl(y)+s,y,ground(s,y)-.25); w=h*rnd.uniform(.85,1.2); o.scale=(w,w,h); o.rotation_euler=(rnd.uniform(-.04,.04),rnd.uniform(-.04,.04),rnd.uniform(0,6.28))
for _ in range(330): tree(-rnd.uniform(9.5,48),rnd.uniform(-85,135),rnd.uniform(7,17))
for _ in range(120): tree(rnd.uniform(11,34),rnd.uniform(-85,135),rnd.uniform(5,10))
# valley: city lights and ridges
lm=[emis(f'v{i}',c,s,False) for i,(c,s) in enumerate([((1,.55,.2),26),((1,.75,.45),22),((.7,.85,1),22),((1,.2,.1),20)])]
for k,m in enumerate(lm):
    bm=bmesh.new()
    for _ in range([1500,900,420,120][k]):
        r_=rnd.uniform(230,1300)*rnd.uniform(.7,1); a=rnd.gauss(.25,.62); x,y=r_*math.cos(a),40+r_*math.sin(a)
        if rnd.random()<.55: x=round(x/46)*46+rnd.uniform(-3,3)
        elif rnd.random()<.5: y=round(y/52)*52+rnd.uniform(-3,3)
        s=.0011*r_*rnd.uniform(.5,1.25); z=-95+rnd.uniform(0,10); vs=[bm.verts.new((x+q[0]*s,y+q[1]*s,z+q[2]*s)) for q in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1.),(0,0,-1.))]
        for f in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)): bm.faces.new([vs[i] for i in f])
    me=bpy.data.meshes.new('vl'); bm.to_mesh(me); bm.free(); obj('vl',me,m)
fl=box('vf',5000,5000,1,principled('vf',(.006,.008,.012),.9),(0,0,-97))
for k,(R_,h) in enumerate(((1500,170),(2100,330))):
    bm=bmesh.new(); V=[]
    for i in range(241):
        a=i*math.tau/240; z=h*(.45+.55*abs(N(math.cos(a)*R_,math.sin(a)*R_,.0022,k*9))*1.6+.12*N(math.cos(a)*R_,math.sin(a)*R_,.012,k)); V.append((bm.verts.new((R_*math.cos(a),R_*math.sin(a),-100)),bm.verts.new((R_*1.05*math.cos(a),R_*1.05*math.sin(a),z-60))))
    for a,b in zip(V,V[1:]): bm.faces.new((a[0],b[0],b[1],a[1]))
    me=bpy.data.meshes.new('rg'); bm.to_mesh(me); bm.free(); obj('rg',me,principled('rg',[(.010,.014,.024),(.018,.027,.045)][k],1,em=[(.010,.016,.030),(.018,.030,.055)][k],es=1))
# ---------- cast
def lamps(k,uc): return dict(tail=emis('tail'+k,RED,16),head=emis('head'+k,(.85,.92,1) if k=='a' else (1,.86,.62),40),under=emis('un'+k,uc,.0))
A_=make_car(dict(paint=principled('pa',(.13,.02,.17),.3,.7,1),**lamps('a',VIO)),VIO,0)
B_=make_car(dict(paint=principled('pb',(.006,.006,.008),.22,.6,1),**lamps('b',RED)),RED,0)
A_['ul'].hide_render=B_['ul'].hide_render=True
E_=make_elara(True,1.0)
R_=make_elara(False,.0); R_['hairm'].hide_render=True
hel=principled('helm',(.008,.008,.01),.12,.2,1); vis=principled('vis',(.002,.002,.003),.03,0,1); strp=emis('hs',RED,1.6)
def helmet(p):
    loft('hm',[ell(.60,.085,.095,0,.02,16),ell(.64,.118,.135,0,.025,16),ell(.72,.138,.162,0,.02,16),ell(.80,.138,.165,0,.01,16),ell(.88,.11,.135,0,0,16),ell(.925,.05,.065,0,0,16),ell(.93,.01,.015,0,0,16)],hel,p)
    loft('vs',[[( .143*math.cos(a)*k,.02+.176*math.sin(a)*k,z) for a in [math.pi*(.12+.76*i/11) for i in range(12)]]+[(.10*math.cos(a)*k,.01+.10*math.sin(a)*k,z) for a in [math.pi*(.88-.76*i/11) for i in range(12)]] for z,k in ((.71,.95),(.73,1),(.80,.985),(.825,.93))],vis,p,sub=1)
helmet(R_['hip'])
# crowd: hooded people, one mesh per pose, linked copies
def person(seed):
    q=random.Random(seed); p=make_elara(False,0); p['hairm'].hide_render=True
    p['hip'].location=(0,0,.955); p['hip'].rotation_euler=(q.uniform(-.06,.10),q.uniform(-.05,.05),q.uniform(-.2,.2))
    for i,(th,kn) in enumerate(p['legs']): th.rotation_euler=(q.uniform(-.05,.12),(-.08 if i==0 else .08)*-1,0); kn.rotation_euler=(-.08,0,0)
    loft('hood',[ell(.52,.13,.12,0,-.01,14),ell(.60,.115,.12,0,-.01,14),ell(.70,.118,.128,0,-.012,14),ell(.80,.112,.122,0,-.02,14),ell(.88,.07,.085,0,-.03,14),ell(.90,.02,.03,0,-.03,14)],M['coat'],p['hip'])
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new()
    kids=[o for o in p['el'].children_recursive]
    for o in kids:
        if o.type=='MESH' and not o.hide_render and o.name.split('.')[0] not in ('belt','head'):
            ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); me.transform(p['el'].matrix_world.inverted()@ev.matrix_world)
            if o.name.startswith('coatj'):
                b2=bmesh.new(); b2.from_mesh(me); bmesh.ops.delete(b2,geom=[v for v in b2.verts if v.co.z<.80 and abs(v.co.x)<.222],context='VERTS'); b2.to_mesh(me); b2.free()
            bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if False],context='VERTS'); me=bpy.data.meshes.new('pp'); bm.to_mesh(me); bm.free(); me.materials.clear()
    for o in kids+[p['el']]: bpy.data.objects.remove(o)
    for f in me.polygons: f.material_index=0; f.use_smooth=True
    return me
cloth=[principled(f'cl{i}',c,.75) for i,c in enumerate([(.02,.02,.024),(.09,.015,.015),(.05,.055,.065),(.02,.035,.06),(.10,.08,.05),(.03,.045,.03)])]
base=[person(i) for i in range(3)]; PP=[]
for i,m in enumerate(cloth): me=base[i%3].copy(); me.materials.append(m); PP.append(me)
phone=emis('ph',(.75,.88,1),7); crowd=[]
def stand(x,y,face,ph=False,k=None):
    root=empty('cr',loc=(x,y,0)); root.rotation_euler=(0,0,face); o=obj('pp',PP[rnd.randrange(6) if k is None else k],None,root); s=rnd.uniform(1.0,1.1); o.scale=(s*1.05,s*1.05,s)
    if ph: box('phb',.075,.012,.15,M['black'],(.12,.42,1.47),root,(.25,0,0)); box('phl',.02,.006,.02,phone,(.145,.427,1.52),root,(.25,0,0)); rod_=cyl('arm',.045,.42,None,(.15,.26,1.36),root,(1.15,0,0),12,.032); rod_.data.materials.append(o.data.materials[0])
    crowd.append((root,o,rnd.uniform(0,6),rnd.uniform(5,8)))
for s in (-1,1):
    for i in range(9):
        y=3.4+i*1.05+rnd.uniform(-.25,.25); x=s*(3.75+rnd.uniform(-.1,.45)); stand(x,y,math.atan2(x-0,0-y+1.5)+rnd.uniform(-.2,.2) if 1 else 0,i%2==(s>0))
    for i in range(7): y=4+i*1.4+rnd.uniform(-.3,.3); x=s*(4.65+rnd.uniform(0,.35)); stand(x,y,math.atan2(x,1.5-y)+rnd.uniform(-.3,.3),rnd.random()<.4)
BK=[]
for i,(x,y) in enumerate(((-3.3,10.9),(-2.35,11.5),(-1.35,10.8),(-.45,11.7),(.5,10.9),(1.25,11.6),(2.2,10.8),(3.1,11.4))): stand(x,y,math.pi+x*.1+rnd.uniform(-.25,.25),i in (1,3,6)); BK.append(crowd[-1][0])
M['coat'].node_tree.nodes; fset0=[n for n in M['coat'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; fset0.inputs['Roughness'].default_value=.72; fset0.inputs['Coat Weight'].default_value=0
# road flares
flare=emis('flare',(1,.10,.04),260); fls=[]
for x,y in ((-3.05,9.9),(3.05,9.9),(-3.05,3.0),(3.05,2.6)):
    cyl('fr',.014,.22,M['tail'],(x,y,.02),None,(0,math.pi/2,.5)); box('ff',.05,.05,.05,flare,(x+.1,y,.05)); l=bpy.data.lights.new('f','POINT'); l.energy=130; l.color=(1,.13,.05); l.shadow_soft_size=.06; o=bpy.data.objects.new('f',l); col.objects.link(o); o.location=(x+.1,y,.16); fls.append(l)
# ---------- cut brake line, 10x scale, far from the set
Z0=Vector((0,-600,0)); mac=empty('mac',loc=Z0)
rub=noisy('rub',(.010,.010,.011),(.022,.022,.024),9,.5,.5,.03); cutm=principled('cutm',(.16,.15,.14),.6); brass=principled('brass',(.75,.5,.2),.3,1); fluid=principled('fluid',(.85,.38,.05),.03,0,1)
def fset(m,**k):
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
fset(fluid,Transmission_Weight=.75,IOR=1.45)
def hose(pts,r,mat,dr):   # smooth tube with a clean angled cut on its last point
    P=[Vector(p) for p in pts]; Q=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for j in range(12): u=j/12; Q.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    Q.append(P[-1]); rings=[]
    for i,p in enumerate(Q): 
        d=(Q[min(len(Q)-1,i+1)]-Q[max(0,i-1)]).normalized(); R=d.to_track_quat('Z','Y').to_matrix(); sk=.55 if i==len(Q)-1 else 0
        rings.append([p+R@Vector((r*math.cos(a),r*math.sin(a),sk*r*math.cos(a)*dr)) for a in (math.tau*k/28 for k in range(28))])
    o=loft('hose',rings,mat,mac,sub=0,cap=False); e=rings[-1]; c_=sum(e,Vector())/28
    bm=bmesh.new(); a=[bm.verts.new(v) for v in e]; b=[bm.verts.new(c_+(v-c_)*.52) for v in e]; d_=(Q[-2]-Q[-1]).normalized(); g=[bm.verts.new(c_+(v-c_)*.5+d_*.5) for v in e]
    for i in range(28): j=(i+1)%28; bm.faces.new((a[i],a[j],b[j],b[i])).material_index=0; bm.faces.new((b[i],b[j],g[j],g[i])).material_index=1
    me=bpy.data.meshes.new('ce'); bm.to_mesh(me); bm.free(); me.materials.append(cutm); me.materials.append(M['black']); q=obj('ce',me,None,mac); return c_,e
tipA,_=hose([(-4.6,1.2,7.2),(-3.3,.7,6.2),(-2.0,.1,5.0),(-1.0,-.2,3.9),(-.55,-.3,3.05)],.33,rub,1)
hose([(4.6,1.6,.2),(3.2,1.0,-.1),(2.0,.4,.3),(1.15,0,1.1),(.72,-.15,1.75)],.33,rub,-1)
cyl('ft',.48,.8,brass,(-2.9,.52,5.84),mac,(0,-.80,.3),6); cyl('ft',.42,.35,galv,(-2.5,.35,5.45),mac,(0,-.80,.3),32)
# brake disc, caliper and tyre behind
disc=noisy('dsc',(.10,.095,.09),(.26,.24,.22),1.4,.38,.25,.03); cyl('d',8.0,.35,disc,(2.5,7.5,3.5),mac,(math.pi/2,0,0),96); cyl('d2',4.2,1.2,M['metal'],(2.5,7.0,3.5),mac,(math.pi/2,0,0),64)
for i in range(30): a=i*math.tau/30; rr=5.2+(i%3)*1.0; cyl('dh',.16,.05,M['black'],(2.5+rr*math.cos(a),7.31,3.5+rr*math.sin(a)),mac,(math.pi/2,0,0),16)
for i in range(5): a=i*math.tau/5; cyl('nut',.5,.6,galv,(2.5+2.6*math.cos(a),6.2,3.5+2.6*math.sin(a)),mac,(math.pi/2,0,0),6)
box('cal',4.2,2.2,7.5,principled('cal',(.13,.012,.010),.45,.2,.2),(-5.3,6.6,4.6),mac,(0,.12,0),.35); box('arm',14,1.4,1.3,rust:=noisy('rust',(.03,.022,.018),(.10,.05,.03),1.1,.7,.6,.06),(0,4.6,-1.9),mac,(0,.12,0),.2)
drop=loft('drop',[ell(z*1.0,r_,r_,0,0,14) for z,r_ in ((-.30,.02),(-.27,.10),(-.17,.17),(-.05,.175),(.07,.12),(.18,.06),(.28,.02))],fluid,mac); film=loft('film',[ell(z,r_,r_,0,0,14) for z,r_ in ((-.12,.02),(-.10,.12),(0,.22),(.12,.24),(.2,.2))],fluid,mac)
film.location=tipA+Vector((.02,-.05,-.02))
def aim(loc,to,sx,sy,c,p,par=None): return area(loc,(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(),sx,sy,c,p,par)
maclights=[aim((-5,-7,8),(0,0,3),2.2,2.2,(.85,.92,1),620,mac),aim((7,1.5,7),(0,0,3),1,4,(1,.35,.12),420,mac),aim((-3,3.5,-1),(0,0,2.5),2,2,(.4,.6,1),160,mac)]
fset(disc,Metallic=.9); box('bd',80,1,80,M['black'],(0,22,0),mac)
# ---------- steam / tyre smoke sprites (colour set by light only)
sprites=[]; bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=24,radius=1); sme=bpy.data.meshes.new('sm'); bm.to_mesh(sme); bm.free(); sme.materials.append(M['smoke'])
fs=next(n for n in M['smoke'].node_tree.nodes if n.type=='EMISSION'); fs.inputs[0].default_value=(.45,.55,.8,1); fs.inputs[1].default_value=.03
for i in range(110): o=bpy.data.objects.new('sm',sme); col.objects.link(o); o.hide_render=True; o.visible_shadow=False; sprites.append(o)
# ---------- sky, moon, camera, render
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.sensor_width=36; cd.clip_end=6000
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; n=nt.nodes; L=nt.links; bg=next(q for q in n if q.type=='BACKGROUND')
tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0]); cr=n.new('ShaderNodeValToRGB'); L.new(sp.outputs[2],cr.inputs[0]); e=cr.color_ramp.elements
e[0].position=0; e[0].color=(.12,.085,.095,1); e[1].position=1; e[1].color=(.006,.011,.03,1); x=e.new(.10); x.color=(.05,.065,.12,1); x=e.new(.35); x.color=(.014,.026,.066,1)
ns=n.new('ShaderNodeTexVoronoi'); ns.inputs['Scale'].default_value=95; L.new(tc.outputs['Generated'],ns.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); L.new(ns.outputs['Distance'],mr.inputs[0]); mr.inputs[1].default_value=.05; mr.inputs[2].default_value=.0; mr.inputs[4].default_value=1.6
sq=n.new('ShaderNodeSeparateColor'); L.new(ns.outputs['Color'],sq.inputs[0]); pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=5; L.new(sq.outputs[0],pw.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(pw.outputs[0],mu.inputs[0]); L.new(mr.outputs[0],mu.inputs[1])
cm=n.new('ShaderNodeMapping'); cm.inputs['Scale'].default_value=(1.6,1.6,7); L.new(tc.outputs['Generated'],cm.inputs[0]); cn=n.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=1.9; cn.inputs['Detail'].default_value=7; L.new(cm.outputs[0],cn.inputs['Vector'])
cr2=n.new('ShaderNodeValToRGB'); L.new(cn.outputs[0],cr2.inputs[0]); q=cr2.color_ramp.elements; q[0].position=.42; q[0].color=(.35,.35,.4,1); q[1].position=.68; q[1].color=(1.7,1.5,1.45,1)
cx=n.new('ShaderNodeVectorMath'); cx.operation='MULTIPLY'; L.new(cr.outputs[0],cx.inputs[0]); L.new(cr2.outputs[0],cx.inputs[1])
mx=n.new('ShaderNodeVectorMath'); mx.operation='ADD'; L.new(cx.outputs[0],mx.inputs[0]); L.new(mu.outputs[0],mx.inputs[1]); L.new(mx.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
su=bpy.data.lights.new('moon','SUN'); su.energy=.55; su.color=(.55,.70,1); su.angle=.03; so=bpy.data.objects.new('moon',su); col.objects.link(so); so.rotation_euler=(math.radians(52),0,math.radians(118))
r=sc.render; r.resolution_x,r.resolution_y=W,H; r.fps=FPS; r.use_motion_blur=True; r.motion_blur_shutter=.35; r.use_persistent_data=True
vl=sc.view_layers[0]; vl.use_pass_mist=True; w.mist_settings.start=8; w.mist_settings.depth=260; w.mist_settings.falloff='LINEAR'
r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'
c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.max_bounces=5; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
# ---------- animation
CUT=[0,3.2,7.0,11.5,12.0,15.2,18.8,25.9]
def shot(t):
    for i in range(7):
        if t<CUT[i+1]-1e-6: return i
    return 6
def look(p,t,lens,roll=0,fs_=None,fd=None):
    p,t=Vector(p),Vector(t); cam.location=p; cam.rotation_mode='XYZ'; cam.rotation_euler=((t-p).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cd.lens=lens
    cd.dof.use_dof=fs_ is not None
    if fs_: cd.dof.aperture_fstop=fs_; cd.dof.focus_distance=fd if fd else (t-p).length
def setcar(C,p,yaw,on,v=0,steer=0,roll=0,pitch=0,tail=1,t=0,trav=0,spot=1.0):
    C['car'].location=p; C['car'].rotation_euler=(0,0,yaw); C['body'].location=(0,0,.0012*math.sin(t*150)*(on>0)+(.006*math.sin(t*61) if v else 0)); C['body'].rotation_euler=(pitch,roll,0)
    for hub,sp_,front,sx in C['wheels']: hub.rotation_euler=(0,0,steer if front else 0); sp_.rotation_euler=(-trav/.345,0,0)
    for l in C['hl']: l.energy=1500*on*spot
    fset(C['M']['head'],Emission_Strength=40*on+.01); fset(C['M']['tail'],Emission_Strength=9*tail+.01); C['tl'].data.energy=26*tail
def person_pose(P,loc,yaw,t,walk=0,sp=1.25,lean=.03):
    ph=t*sp/1.35*math.tau; P['el'].location=loc; P['el'].rotation_euler=(0,0,yaw); P['hip'].location=(.015*math.sin(ph)*walk,0,.955+.018*math.cos(2*ph)*walk+.003*math.sin(t*2.2)); P['hip'].rotation_euler=(lean,0,.07*math.sin(ph)*walk+.015*math.sin(t*.9)*(1-walk))
    for i,(th,kn) in enumerate(P['legs']): q=ph+math.pi*i; th.rotation_euler=(.27*math.sin(q)*walk+.02*(1-walk),(.05 if i==0 else -.05)*(1-walk),0); kn.rotation_euler=(-(.12+.75*max(0,math.cos(q))**2)*walk-.03,0,0)
    P['hair'].rotation_euler=(-.05+.035*math.sin(2*ph+.6)*walk+.025*math.sin(t*1.7),.05*math.sin(ph-.7)*walk+.04*math.sin(t*2.1),0)
def puff(k,loc,size,alpha,rot,cq):
    s=sprites[k]; s.location=loc
    if (s.location-cam.location).length<size+.5: return
    s.rotation_euler=(cq@Matrix.Rotation(rot,3,'Z').to_quaternion()).to_euler(); s.scale=(size,)*3; s.color=(1,1,1,alpha); s.hide_render=False
AW=Vector((0,-3000,-5000)); OFF=Vector((0,-3200,-5000))
def s3(t):   # her car in the corner
    u=t-7.0; y=8+17.2*u-.35*u*u; ye=8+17.2*4.5-.35*4.5**2; y=y-ye+(YC-1.9); xe=XC-1.0; q=ease((y-(YC-46))/44); return Vector((lerp(-1.2,xe,q),y,0)),17.2-.7*u
def pose(t):
    k=shot(t); sh=lambda a,f,o: a*(math.sin(t*f+o)+.6*math.sin(t*f*1.7+o*2))
    for s in sprites: s.hide_render=True
    straight.hide_render=k in (4,6); bent.hide_render=not straight.hide_render
    fl_=1+.25*math.sin(t*37)+.18*math.sin(t*61+1); 
    for l in fls: l.energy=130*fl_*(k in (0,1))
    for m in maclights: m.data.energy=m.data.get('e',m.data.energy); m.data['e']=m.data.energy; m.hide_render=k!=5
    su.energy=1.1 if k!=5 else 0
    for root,o,p0,fq in crowd:
        a=abs(math.sin(t*fq+p0)); o.location=(0,0,.018*a if k<2 else 0); o.rotation_euler=(.07*math.sin(t*fq+p0) -.04 if k<2 else 0,0,.05*math.sin(t*1.3+p0)); 
        if k>=2 or (k==1 and root in BK): root.location.z=-4000
        else: root.location.z=0
    person_pose(E_,AW,0,t); person_pose(R_,OFF,0,t)
    if k==0:
        u=t/3.2; setcar(A_,Vector((-1.75,6.6,0)),0,1,t=t,tail=.35); setcar(B_,Vector((1.75,6.6,0)),0,1,t=t,tail=.35)
        person_pose(E_,Vector((-.15,.9+.55*u*1.6,0)),0,t,1,.55*1.6/2.0)
        look((.85-.35*u+sh(.004,3,0),-2.3+1.25*u,1.30+.10*u+sh(.004,2.3,1)),(.02,6,1.28),25,0)
    elif k==1:
        t0=5.55; u=max(0,t-t0); d=6.5*u*u if u<1 else 6.5+13*(u-1)+2*(u-1)**2; dv=d*1.10; sq=.022*min(1,u*6)*max(0,1-u*.4)
        setcar(A_,Vector((-1.75+.05*math.sin(u*9)*min(1,u*3),6.6+d,0)),.02*math.sin(u*10)*min(1,u*3),1,u>0,0,0,sq,.3,t,d*1.0+u*4,.10); setcar(B_,Vector((1.75,6.6+dv,0)),-.015*math.sin(u*12)*min(1,u*3),1,u>0,0,0,sq,.3,t,dv+u*5,.10)
        look((.1+sh(.012*(1+3*(u>0)),19,0),17.6-.9*(t-3.2)/3.8,.50+sh(.010*(1+3*(u>0)),23,1)),(-.05,6,1.02),40-6*ease((t-3.2)/3.6))
        cq=cam.rotation_euler.to_quaternion(); n_=0
        if u>0:
            for i in range(46):
                born=i/26
                if born>u: break
                q=(u-born)/1.6; rr=random.Random(i)
                if q>1: continue
                C=[A_,B_][i%2]; dd=6.5*born*born if born<1 else 6.5+13*(born-1); puff(n_,Vector(([-1.75,1.75][i%2]+rr.choice((-.8,.8))+rr.uniform(-.3,.3)*(1+q),6.6+dd-1.5,.3+.8*q)),.30+1.0*q**.6,.6*min(1,(u-born)*7)*(1-q),rr.uniform(0,6)+q,cq); n_+=1
    elif k==2:
        p,v=s3(t); u=t-7.0; dv=(s3(min(t+.02,11.49))[0]-s3(t-.02 if t>7.02 else t)[0]); yaw=-math.atan2(dv.x,dv.y); fear=ease((t-9.0)/2.0)
        pump=1 if (t>=8.65 and math.sin((t-8.65)*2*math.pi*2.6)>-.25) else .12
        setcar(A_,p,yaw+.03*math.sin(t*7)*fear,1,1,.18*fear+.05*math.sin(t*9)*fear,.02*fear,0,pump,t,p.y,3.0)
        yb=8+24*u; xb=cl(yb)-1.0; s_=-(2*.0105*max(0,yb-58)); setcar(B_,Vector((xb,yb,0)) if yb<128 else AW,math.atan2(-s_,1),1,1,0,0,0,.5,t,yb)
        am=.008+.035*fear; look((p.x-.9+1.3*ease(u/4.5)+sh(am,27,0),p.y-lerp(6.6,4.9,ease(u/4.4)),lerp(1.05,1.9,ease(u/4.5))+sh(am,33,2)),(p.x+lerp(.1,.6,fear),p.y+5,1.05-.25*fear),lerp(30,24,ease(u/4.5)),math.radians(5*math.sin(u*1.3)*fear))
    elif k==3: look((0,0,800),(0,1,1000),30)
    elif k==4 or k==6:
        flick=1 if math.sin(t*23)+math.sin(t*9.7)>-.5 else .15
        setcar(A_,Vector((XC-1.15,YC-1.0,-.02)),-.52,flick,0,-.3,.035,-.02,.4,t,0,.5); A_['hl'][0].energy=0
        if k==4:
            u=(t-12)/3.2; person_pose(E_,Vector((XC-3.6,YC-2.7,0)),-.75,t,0,lean=.10)
            look((XC-5.4+.5*u,YC-8.2+.9*u,1.7+.12*u),(XC-1.0,YC+1.2,1.75),30)
            yb=YC+26+9*(t-12); setcar(B_,AW,0,0,tail=0)
        else:
            u=(t-18.8)/7.1; person_pose(E_,Vector((cl(YC-6)+.55,YC-6.0,0)),math.pi,t,0,lean=.02 if t<21.2 else -.01)
            on=0 if (t<21.2 or t>25.45) else (.3 if t<21.28 else (0 if t<21.36 else 1)); walk=1 if t>22.2 else 0; yy=YC-15.5+.85*max(0,t-22.2)
            setcar(B_,Vector((cl(YC-24)+.1,YC-24.5,0)),0,on,0,0,0,0,0,t,0,1.0)
            person_pose(R_,Vector((-.42,yy,0)) if t>=21.2 else Vector((-.42,yy,-60)),0,t,walk,.85)
            look((cl(YC-6)+1.05-.25*u+sh(.004,2.1,0),YC-2.7-.3*u,1.52-.05*u+sh(.004,1.7,1)),(.12,YC-16,1.28),29+3*ease((t-21.2)/4.5),0,2.4,lerp(3.0,11.5,ease((t-21.4)/1.0)))
        cq=cam.rotation_euler.to_quaternion(); n_=0; src=A_['car'].location+Matrix.Rotation(-.52,3,'Z')@Vector((0,1.5,.85))
        if k==4:
            for i in range(-30,60):
                born=12+i/11; q=(t-born)/2.6
                if q<0 or q>1: continue
                rr=random.Random(i); puff(n_,src+Vector((rr.uniform(-.35,.35)+.9*q,rr.uniform(-.3,.3)+.3*q,1.9*q)),.22+.95*q**.7,.42*min(1,q*6)*(1-q),rr.uniform(0,6)+q*.8,cq); n_+=1
    elif k==5:
        u=(t-15.2)/3.6; setcar(A_,AW,0,0,tail=0); setcar(B_,AW,0,0,tail=0)
        ph=((t-15.2)/1.2)%1; g=ease(min(1,ph/.62)); fall=max(0,ph-.62)*1.2; drop.location=film.location+Vector((0,0,-.12-.30*g-.5*9.8*10*fall*fall*.45)); s=.45+.55*g; drop.scale=(s,s,s)
        dx=lerp(-1.6,1.0,ease(u*1.25)); maclights[0].location=(-5+dx*1.6,-7,8)
        look(Z0+Vector((lerp(1.6,.6,ease(u)),lerp(-13.0,-9.6,ease(u)),lerp(3.6,2.75,ease(u)))),Z0+Vector((lerp(-.6,.0,ease(u)),0,lerp(3.3,2.55,ease(u)))),46,math.radians(3-3*u),.28)
    mac.location=Z0 if k==5 else Z0-Vector((0,0,5000)); bg.inputs[1].default_value=.12 if k==5 else 1.0
MOV=[x for C in (A_,B_) for x in [C['car'],C['body']]+[q for h in C['wheels'] for q in h[:2]]]+[x for P in (E_,R_) for x in [P['el'],P['hip'],P['hair']]+[q for l in P['legs'] for q in l]]+[cam,drop]
def bake(f):
    t=f/FPS; k=shot(t); lo,hi=CUT[k],CUT[k+1]; e=1e-3; ev=[21.2,21.36]
    for o in MOV: o.animation_data_clear()
    prev={}
    for df in (-1,0,1):
        pose(min(max(t+df/FPS,lo+(e if lo else 0)),hi-e))
        for o in MOV:
            eu=o.rotation_euler.copy()
            if o in prev: eu.make_compatible(prev[o][0]); o.rotation_euler=eu
            loc=o.location.copy()
            if o in prev and (loc-prev[o][1]).length>10: o.animation_data_clear()
            prev[o]=(eu,loc); o.keyframe_insert('location',frame=f+df); o.keyframe_insert('rotation_euler',frame=f+df)
    pose(min(max(t,lo+(e if lo else 0)),hi-e)); sc.frame_set(f)
os.makedirs(OUT,exist_ok=True); todo=[int(q) for q in os.environ['FR'].split(',')] if os.environ.get('FR') else range(F0,F1,STEP)
for f in todo:
    p=f'{OUT}/f{f:04d}'
    if os.path.exists(p+'.exr') or 276<=f<288: continue
    t0=time.time(); bake(f); r.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p+'.exr'); print('frame',f,round(time.time()-t0,1),flush=True)
