from kit import *; import mh
S_=os.environ.get('SHOT','bolt')
def M1(n): return list(model(n).values())
if S_=='bolt':
    world('qwantani_night_puresky',.09,1.0,.12,(.5,.65,1.3)); wall=tex('castle_brick_02_red',2.4,(.75,.68,.66),.9); wh=principled('wh',(.75,.75,.72),.5); lawn=tex('aerial_grass_rock',3,(.6,.85,.45),.8)
    box('g',40,30,.2,lawn,(0,0,-.1)); box('pt',9,4,.12,tex('concrete_pavers',2.2,(.7,.7,.7),.7),(0,1.6,.0)); Y=3.6
    box('w',16,.4,8,wall,(0,Y+.2,4)); wn=emis('wn',(1,.62,.28),1.4)
    for x in (-2.5,2.6): box('wf',1.7,.14,1.8,wh,(x,Y-.03,1.95),bev=.02); box('wg',1.45,.1,1.55,wn,(x,Y-.07,1.95)); box('wm',.05,.05,1.55,wh,(x,Y-.14,1.95)); box('wm',1.45,.05,.05,wh,(x,Y-.14,1.95))
    box('mt',.42,.2,.62,principled('mtr',(.35,.37,.38),.4,.7),(.2,Y-.1,1.75),bev=.03); cyl('mg',.15,.06,principled('gls',(.6,.7,.7),.05,0,1),(.2,Y-.22,1.85),None,(math.pi/2,0,0)); box('cb',.05,.05,6,M['black'],(.2,Y-.05,4.9))
    cw=emis('cw',(.5,.55,.6),.12)   # cobweb on the electricity meter
    for i in range(9): a=i*math.pi/16+.05; c=cyl('w',.0022,.55,cw,(.41+.27*math.cos(a)*1,Y-.2,1.44-.0+.27*math.sin(a)),None,(0,math.pi/2-a,0),6)
    for r in (.12,.22,.32,.42,.52):
        for i in range(8): a=(i+.5)*math.pi/16+.05; cyl('w',.0018,r*.2,cw,(.41+r*math.cos(a),Y-.2,1.44+r*math.sin(a)),None,(0,-a,0),6)
    for o in M1('potted_plant_02'): inst(o,(-3.6,2.7,.06),.4,1.2)
    CH=M1('dining_chair_02')
    H=mh.Human(col,sex='male',skin='middleage_caucasian_male/middleage_caucasian_male',parts=[('clothes/male_casualsuit06',dict(rough=.85,legs=dict(val=.6,sat=.6,rough=.85))),('clothes/shoes03',dict(rough=.5)),('hair/short02',dict(hair=True,rough=.55))]+mh.FACE,height=.1,ideal=.3,age='young')
    H.root.location=(-.35,.6,.06); H.root.rotation_euler=(0,0,math.pi+.55)
    ph=empty('ph'); box('pb',.076,.010,.155,M['black'],(0,0,0),ph,bev=.004); scm=emis('scr',(.10,1,.35),3); box('ps',.068,.002,.14,principled('psb',(.01,.01,.012),.1,0,1),(0,-.0058,0),ph); 
    for i in range(5): box('bt',.045,.001,.013,scm,(0,-.0072,-.036+.019*i),ph)
    wht=emis('bolt',(.45,.66,1),16); BO=[]
    for i in range(26): o=cyl('bo',1,1,wht,(0,0,0),seg=6); BO.append(o)
    pl=bpy.data.lights.new('pl','POINT'); pl.color=(.55,.72,1); pl.shadow_soft_size=.05; PLo=bpy.data.objects.new('pl',pl); col.objects.link(PLo)
    aim((2.8,-2.6,2.8),(-.3,.6,1.3),1,1.6,(1,.7,.42),48); aim((-3,-1.5,2.6),(-.3,.6,1.3),.8,1.4,(.45,.6,1),50); setup(5,60)
    dg=bpy.context.evaluated_depsgraph_get
    def bpos(b,tail=True): p=H.rig.pose.bones[b]; return H.rig.matrix_world@(p.tail if tail else p.head)
    def seg(o,a,b,r): d=b-a; o.location=(a+b)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.scale=(r,r,d.length)
    def pose(t):
        u=t-tl.SH['bolt'][0]; f=round(t*24)//2; q=random.Random(f*7); H.stand(arm=.72,elbow=.3,head=-.18+.05*math.sin(t*2),lean=.02,turn=.12)
        H.rot('upperarm01.L',('Y',-.70),('X',.55)); H.rot('lowerarm01.L',('X',1.25),('Z',.42)); H.rot('upperarm01.R',('Y',.60),('X',.62)); H.rot('lowerarm01.R',('X',1.30),('Z',-.22))
        for k in (3,4,5):
            for j in (1,2,3): H.rot(f'finger{k}-{j}.R',('X',.9))
        for j in (1,2,3): H.rot(f'finger2-{j}.R',('X',.02))
        bpy.context.view_layer.update(); hL=bpos('finger3-1.L'); ph.location=hL+Vector((.0,-.02,.05)); ph.rotation_euler=(-.45,0,.25); tip=bpos('finger2-3.R'); on=1 if (.35<u and q.random()<.86) else 0
        tgt=ph.location+Vector((0,-.01,.06)); P=[tip.lerp(tgt,i/9)+Vector((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)))*.045*math.sin(math.pi*i/9) for i in range(10)]
        for i,o in enumerate(BO):
            o.hide_render=not on
            if i<9: seg(o,P[i],P[i+1],.0045)
            else:
                j=q.randrange(1,9); a=P[j]; b=a+Vector((q.uniform(-1,1),q.uniform(-.8,.4),q.uniform(-.6,1)))*.13; seg(o,a,b,.0018); P.append(b)
        PLo.location=tip.lerp(tgt,.5)+Vector((0,-.12,.05)); pl.energy=5*on*q.uniform(.6,1.2); setemis(wn,1.4*(1-.55*on*q.random()))
        for i in range(5): pass
        look(Vector((.55-.09*u,-2.3+.10*u,1.52))+hand(t,.006),(-.20,1.0,1.42),36,0,2.8,2.7)
elif S_=='fridge':
    world('qwantani_night_puresky',.05,1.0,.05,(.5,.65,1.3)); wl=tex('white_plaster_02',2.5,(.75,.80,.82),.4); fl=tex('wood_floor',2.2,(.8,.75,.7),.6,.8); cab=principled('cab',(.10,.20,.19),.45,0,.2); top=tex('marble_01',2,(.9,.9,.88),.2,.5); st=principled('steel',(.55,.56,.58),.28,1)
    box('f',8,10,.1,fl,(0,0,-.05)); box('w',8,.2,3.2,wl,(0,3.0,1.6)); box('w',.2,10,3.2,wl,(-3.2,0,1.6)); box('w',.2,10,3.2,wl,(3.2,0,1.6)); box('c',8,10,.1,wl,(0,0,3.0)); X0=.75
    def carc(x,y,z,w,d,h,m):
        for a in ((x-w/2,y,z+h/2,.03,d,h),(x+w/2,y,z+h/2,.03,d,h)): box('s',a[3],a[4],a[5],m,a[:3])
        for zz in (z,z+h): box('s',w,d,.03,m,(x,y,zz))
        box('s',w,.03,h,m,(x,y+d/2,z+h/2))
    wi=principled('wi',(.85,.88,.9),.35); DO=[]
    def door(x,y,z,w,h,m,side,dly,amp=1.9): p=empty('dp',None,(x+side*w/2,y,z)); box('d',w-.012,.035,h-.012,m,(-side*w/2,0,h/2),p,bev=.006); box('hd',.016,.03,min(.5,h*.4),st,(-side*(w-.09),-.035,h/2),p,bev=.006); DO.append((p,side,dly,amp)); return p
    carc(X0,2.55,.06,.82,.75,1.9,wi); door(X0,2.15,.06,.86,1.9,st,1,.18,2.0)
    for z in (.45,.85,1.2,1.55): box('sh',.78,.6,.012,principled('shg',(.7,.85,.85),.1),(X0,2.52,z))
    FLI=aim((X0,2.4,1.92),(X0,2.3,0),.6,.35,(.85,.95,1),0); FLF=aim((X0,2.75,1.0),(X0,-2,1.1),.6,1.6,(.85,.95,1),0); fe=emis('fel',(.9,.97,1),0); box('fl',.6,.02,.1,fe,(X0,2.86,1.86))
    def food(n,x,y,z,s=1,r=0,mx=9): [inst(o,(x+(o.location.x if mx<2 else 0),y,z),r,s) for o in M1(n)[:mx]]
    food('strawberry_chocolate_cake',X0-.15,2.45,1.21,.8); food('croissant',X0+.2,2.4,1.56,1.0,.5); food('croissant',X0+.05,2.45,1.56,1.0,1.4); food('long_life_food',X0-.22,2.45,.86,1.0,0,1); food('pot_enamel_01',X0+.12,2.5,.46,.9,.4,3)
    for i in range(7): food('food_apple_01',X0-.28+.085*i,2.35+.05*(i%2),.86 if i>2 else 1.56,1.0,i)
    pr=[principled(f'jr{i}',c,.2,0,.6) for i,c in enumerate([(.6,.05,.03),(.7,.4,.03),(.85,.85,.82),(.05,.3,.08)])]
    for i in range(6): cyl('bo',.036,.24,pr[i%4],(X0-.3+.12*i,2.5,.58),seg=20); cyl('bn',.014,.08,pr[(i+1)%4],(X0-.3+.12*i,2.5,.73),seg=12)
    for k,x in enumerate((-2.7,-2.05,-1.4,-.75)): carc(x,2.6,0,.64,.6,.88,cab); door(x,2.28,.05,.64,.80,cab,-1 if k%2 else 1,.05+.09*k,1.6); carc(x,2.75,1.55,.64,.35,.8,cab); door(x,2.56,1.55,.64,.8,cab,-1 if k%2 else 1,.0+.10*k,1.8)
    box('ct',2.75,.68,.05,top,(-1.72,2.58,.92),bev=.01)
    for o in M1('vintage_microwave')[:4]: inst(o,(-2.2,2.6,.95),0,1)
    food('russian_food_cans_01',-.95,2.55,.95,1,0,1)
    E_=mh.doorman(col); aim((-2.6,-.5,2.7),(0,2.4,1),1.2,1.2,(1,.72,.46),190); aim((2.4,-1.5,2.6),(.2,.8,1.2),.8,1,(.5,.65,1),90); aim((0,.6,2.9),(-.6,2.4,.8),2.4,1,(1,.80,.58),75); setup(3,40)
    def pose(t):
        u=t-tl.SH['fridge'][0]
        for p,s,d,a in DO: k=ex(u,.12+d,.42+d); p.rotation_euler=(0,0,s*a*k*(1+.05*math.sin((u-d)*22)*math.exp(-max(0,u-d-.4)*6)))
        k=ex(u,.36,.6); FLI.data.energy=16*k; FLF.data.energy=34*k; setemis(fe,7*k)
        dz=mh.walk(E_,u*5.6+.5,1,head=.0); E_.root.location=(-1.15+1.0*u,.55,dz); E_.root.rotation_euler=(0,0,-math.pi/2+.35)
        look(Vector((-.05+.12*u,-1.95,1.42))+hand(t,.008),(-.02,2.3,1.22),24)
elif S_=='lift':
    world('qwantani_night_puresky',.05,1.0,.05); mb=tex('marble_tiles',2.6,(.85,.80,.74),.3,.45); wd=tex('wood_cabinet_worn_long',2.4,(.65,.42,.30),.4,.7); st=principled('steel',(.62,.60,.56),.22,1); br=principled('br',(.85,.58,.22),.22,1)
    box('f',8,10,.1,mb,(0,0,-.05)); Y=2.2
    for s in (-1,1): box('w',3,.3,4,mb,(s*2.3,Y+.15,2),bev=.01); box('fr',.12,.38,2.45,br,(s*.82,Y+.1,1.22),bev=.01)
    box('w',1.6,.3,4.8,mb,(0,Y+.15,4.95)); [box('w',3,.3,3,mb,(s*2.3,Y+.15,5.5)) for s in (-1,1)]; box('fr',1.76,.38,.12,br,(0,Y+.1,2.5),bev=.01); lit=emis('lit',(1,.45,.08),0); cyl('ar',.055,.02,lit,(1.12,Y-.02,1.15),None,(math.pi/2,0,0)); text('8',.17,emis('nu',(1,.25,.05),8),(0,Y-.06,2.68),(math.pi/2,0,0))
    for s in (-1,1): box('cw',.06,1.7,2.5,wd,(s*.95,Y+1.15,1.25))
    box('cb',1.9,.06,2.5,wd,(0,Y+2.0,1.25)); box('cc',1.9,1.7,.05,principled('cc',(.8,.78,.7),.5),(0,Y+1.15,2.5)); box('cf',1.9,1.7,.02,mb,(0,Y+1.15,.01)); LI=aim((0,Y+1.1,2.42),(0,Y+1,0),1.2,1.1,(1,.84,.6),46); D_=[box('dr',.80,.05,2.42,st,(s*.4,Y+.12,1.22),bev=.004) for s in (-1,1)]
    def scare(H,q,i): H.stand(arm=.6,elbow=.4,lean=-.10); [H.rot('upperarm01'+sd,('Y',-g*.7),('X',1.0)) or H.rot('lowerarm01'+sd,('X',1.55),('Z',g*.45)) for sd,g in(('.L',1),('.R',-1))]
    A_=mh.Human(col,sex='male',skin='middleage_caucasian_male/middleage_caucasian_male',parts=[('clothes/male_elegantsuit01',dict(rough=.8)),('clothes/shoes03',dict(rough=.4)),('hair/short04',dict(hair=True,rough=.5))]+mh.FACE,height=.2,ideal=.3); A_.root.location=(.12,Y+1.05,.02); A_.root.rotation_euler=(0,0,math.pi)
    towel=None
    for o in M1('potted_plant_02'): inst(o,(-1.75,1.6,0),.4,1.3)
    E_=mh.doorman(col); aim((-2.4,-1.8,3),(0,1.5,1),1.4,1.4,(1,.78,.55),120); aim((2.4,-1,3),(0,1.5,1.2),1,1,(.7,.8,1),45); setup(3,40)
    def pose(t):
        u=t-tl.SH['lift'][0]; op=ex(u,.16,.60)
        for s,o in zip((-1,1),D_): o.location.x=s*(.4+.80*op)
        LI.data.energy=46*(1 if op>.02 else .0); setemis(lit,14*(u<.5))
        j=ex(u,.50,.68); A_.stand(arm=lerp(.8,.6,j),elbow=.15,lean=-.02-.10*j,head=.05*j)
        for sd,g in(('.L',1),('.R',-1)): A_.rot('upperarm01'+sd,('Y',-g*.68),('X',.05+.60*j)); A_.rot('lowerarm01'+sd,('X',-.27+2.1*j),('Z',g*.75*j))
        A_.root.location.z=.02+.07*math.sin(math.pi*min(1,max(0,(u-.5)/.25)))
        dz=mh.walk(E_,u*5.6+2,1); E_.root.location=(-1.35+1.0*u,.75,dz); E_.root.rotation_euler=(0,0,-math.pi/2)
        look(Vector((.10,-2.6+.1*u,1.42))+hand(t,.008),(.02,2.2,1.30),27)
elif S_=='vault':
    world('qwantani_night_puresky',.03,1.0,.03); fl=tex('marble_tiles',2.6,(.55,.55,.58),.3,.45); wl=principled('wl',(.33,.35,.38),.38,.75); st=principled('steel',(.66,.67,.69),.24,1); dk=principled('dk',(.12,.13,.14),.35,.9); go=principled('go',(1,.62,.16),.20,1); Y=2.6; R=1.45; Zc=1.55
    box('f',12,12,.1,fl,(0,0,-.05)); bm=bmesh.new(); n=64; ring=[bm.verts.new((R*1.02*math.cos(math.tau*i/n),Y,Zc+R*1.02*math.sin(math.tau*i/n))) for i in range(n)]; oc=[]
    for i in range(n): a=math.tau*i/n; k=min(6/max(1e-6,abs(math.cos(a))),6/max(1e-6,abs(math.sin(a)))); oc.append(bm.verts.new((k*math.cos(a),Y,Zc+k*math.sin(a))))
    bk=[bm.verts.new((v.co.x,Y+.9,v.co.z)) for v in ring]
    for i in range(n): j=(i+1)%n; bm.faces.new((ring[i],ring[j],oc[j],oc[i])); bm.faces.new((ring[j],ring[i],bk[i],bk[j]))
    me=bpy.data.meshes.new('vw'); bm.to_mesh(me); bm.free(); obj('vw',me,wl)
    for i in range(32): a=math.tau*i/32; cyl('rv',.045,.05,st,(1.72*math.cos(a),Y-.02,Zc+1.72*math.sin(a)),None,(math.pi/2,0,0),12)
    for s in (-1,1): box('rib',.12,.08,6,dk,(s*2.6,Y-.02,2))
    VD=empty('vd',None,(-R*1.02,Y+.0,Zc)); cyl('v1',R,.42,st,(R,.05,0),VD,(math.pi/2,0,0),96); cyl('v2',R*.86,.10,dk,(R,-.18,0),VD,(math.pi/2,0,0),96); cyl('v3',R*.55,.12,st,(R,-.26,0),VD,(math.pi/2,0,0),64)
    SP=empty('sp',VD,(R,-.40,0)); cyl('hb',.13,.18,go,(0,0,0),SP,(math.pi/2,0,0))
    for i in range(5): a=math.tau*i/5; c=cyl('sk',.028,.52,st,(.26*math.cos(a),-.03,.26*math.sin(a)),SP,(0,math.pi/2-a,0),14); 
    bm=bmesh.new(); T=[[bm.verts.new(((.52+.03*math.cos(b))*math.cos(a),-.03+.03*math.sin(b),(.52+.03*math.cos(b))*math.sin(a))) for b in (math.tau*k/10 for k in range(10))] for a in (math.tau*i/60 for i in range(60))]
    for i in range(60):
        for k in range(10): bm.faces.new((T[i][k],T[(i+1)%60][k],T[(i+1)%60][(k+1)%10],T[i][(k+1)%10])).smooth=True
    me=bpy.data.meshes.new('wh'); bm.to_mesh(me); bm.free(); obj('wh',me,st,SP)
    for i in range(16): a=math.tau*i/16; cyl('pn',.06,.3,st,(R+R*.93*math.cos(a),.18,R*.93*math.sin(a)),VD,(math.pi/2,0,0),16)
    box('rm',5,.2,5,dk,(0,Y+5,2)); box('rf',5,5,.1,fl,(0,Y+3.2,.05)); [box('rs',.1,5,5,dk,(s*2.2,Y+3.3,2)) for s in (-1,1)]
    def bar(x,y,z,r=0): o=box('gb',.25,.11,.075,go,(x,y,z),None,(0,0,r),.012)
    for cx,cy,L in ((-.95,Y+1.9,15),(.0,Y+2.5,24),(.95,Y+1.9,18),(-.45,Y+3.1,29),(.55,Y+3.1,27)):
        for l in range(L):
            for i in range(3):
                for j in range(4): bar(cx+(i-1)*.265+(rnd.uniform(-.01,.01)),cy+(j-1.5)*.125,.14+l*.08)
    GL=aim((0,Y+2,3.6),(0,Y+2.3,.5),2,1.5,(1,.86,.6),0); GF=aim((0,Y+1.2,2.2),(0,-2,1),1.6,1.2,(1,.75,.35),0)
    al=emis('alm',(1,.03,.02),0); 
    for s in (-1,1): cyl('al',.10,.16,al,(s*2.05,Y-.08,3.35),None,(math.pi/2,0,0),20)
    RL=[spot((s*2.05,Y-.35,3.3),(0,-2,0),1.5,(1,.03,.02),0,.08,.5) for s in (-1,1)]
    K_=[aim((-2.6,-2.6,3.6),(0,1,1.4),1.5,1.5,(.75,.85,1),150),aim((2.8,-1.6,3.4),(0,1,1.4),1,1.4,(1,.8,.6),80)]
    E_=mh.doorman(col); setup(4,40)
    def pose(t):
        u=t-tl.SH['vault'][0]; op=ex(u,.35,1.05); SP.rotation_euler=(0,-5*ex(u,-.1,.45),0); VD.rotation_euler=(0,0,-1.75*op); GL.data.energy=330*op; GF.data.energy=110*op; on=u>1.15; bl=(.5+.5*math.sin((u-1.15)*13)) if on else 0
        setemis(al,30*bl); [setattr(q.data,'energy',900*bl) for q in RL]; [setattr(q.data,'energy',e*(1-.65*on)) for q,e in zip(K_,(150,80))]
        E_.stand(arm=.78,elbow=.2,head=.05); b=ex(u,1.25,1.5); back=ex(u,1.75,3.1)
        dz=mh.walk(E_,-(u-1.75)*7,1,lean=.02) if u>1.75 else 0
        if 1.2<u<=1.75: [E_.rot('upperarm01'+sd,('Y',-g*lerp(.78,-.25,b)),('X',.35*b)) or E_.rot('lowerarm01'+sd,('Y',g*1.1*b),('X',.3)) for sd,g in(('.L',1),('.R',-1))]
        E_.root.location=(-.15+1.9*back,.35-.35*back,dz); E_.root.rotation_euler=(0,0,.05)
        look(Vector((.55-.05*u,-3.1+.12*u,1.35))+hand(t,.008),(.05,2.6,1.62),24)
run(S_,pose)
