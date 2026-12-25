from kit import *
fset(M['coat'],Base_Color=(.20,.045,.03,1),Roughness=.75,Coat_Weight=0)
world('qwantani_night_puresky',.10,1.0,.10,(.6,.75,1.2))
road=tex('asphalt_02',3.2,(.55,.57,.62),.7,.55,dist=.01); pav=tex('concrete_pavers',2.2,(.6,.6,.62),.8,.7); brick=tex('castle_brick_02_red',2.4,(.6,.55,.55),.9); plas=tex('grey_plaster_02',2.5,(.9,.9,.95),.4)
box('rd',60,20,.2,road,(0,-11.6,-.25)); box('pv',60,5,.2,pav,(0,.9,-.1),bev=.02); box('cb',60,.25,.24,plas,(0,-1.62,-.12),bev=.02)
Y=3.2; W2=4.6
for s in (-1,1): box('w',10,.5,12,brick,(s*(W2+5),Y+.2,6))
box('w',W2*2,.5,8.2,brick,(0,Y+.2,7.7)); box('fas',W2*2+.3,.5,.95,principled('fas',(.02,.13,.10),.35,0,.6),(0,Y-.15,3.45),bev=.03)
sg=emis('sg',(1,.93,.8),9); text('DIVINE MART',.50,sg,(-.45,Y-.43,3.45),(math.pi/2,0,0)); text('24/7',.40,emis('sg2',(1,.18,.10),14),(2.35,Y-.43,3.45),(math.pi/2,0,0))
box('strip',W2*2+.3,.05,.05,emis('stp',(.2,1,.75),9),(0,Y-.42,2.95))
frm=principled('frm',(.55,.56,.58),.3,1); gl=principled('gl',(.9,1,.97),.0); fset(gl,Transmission_Weight=1.0,IOR=1.05); 
def pane(x,w,y): 
    box('gl',w,.015,2.7,gl,(x,y,1.4)); 
    for q in (-1,1): box('fr',.06,.07,2.8,frm,(x+q*w/2,y,1.4))
    box('fr',w,.07,.09,frm,(x,y,2.78)); box('fr',w,.07,.14,frm,(x,y,.07))
gap=.95
pane(-3.5,2.2,Y); pane(3.5,2.2,Y); 
_o=set(bpy.data.objects); pane(-.6,1.2,Y+.08); DL=[(o,o.location.x) for o in set(bpy.data.objects)-_o]; _o=set(bpy.data.objects); pane(.6,1.2,Y+.08); DR=[(o,o.location.x) for o in set(bpy.data.objects)-_o]
box('sens',.35,.12,.10,M['black'],(0,Y-.12,2.88),bev=.02); box('led',.05,.02,.03,emis('gr',(.1,1,.3),30),(0,Y-.19,2.88))
# interior
wh=principled('wh',(.8,.8,.8),.5); box('fl',9.2,9,.1,tex('marble_tiles',2.4,(1,1,1),.1,.5),(0,Y+4.6,-.02)); box('bk',9.2,.2,3.2,wh,(0,Y+9,1.6)); box('ce',9.2,9,.1,wh,(0,Y+4.6,3.05))
for s in (-1,1): box('sd',.2,9,3.2,wh,(s*W2,Y+4.6,1.6))
for x in (-2.6,0,2.6):
    for y in (1.5,4,6.5): box('lt',1.3,.3,.03,emis('lt',(.95,1,.98),9),(x,Y+y,2.97))
aim((0,Y+4,2.9),(0,Y+4,0),7,7,(.93,1,.97),190)
pr=[principled(f'pr{i}',c,.35,0,.4) for i,c in enumerate([(.8,.05,.04),(.9,.55,.03),(.04,.35,.75),(.1,.55,.15),(.85,.85,.8),(.6,.1,.45),(.95,.75,.1),(.05,.05,.07)])]
import labels_mesh as LM
PK=LM.make(col); q_=random.Random(3)
for x in (-3.3,-1.75,1.75,3.3):
    for z in (.12,.55,.98,1.41): box('sh',.74,5,.03,wh,(x,Y+4.6,z)); [box('tag',.012,5,.045,principled('tag',(.92,.9,.82),.5),(x+s*.374,Y+4.6,z+.005)) for s in (-1,1)]
    box('sp',.05,5,1.7,wh,(x,Y+4.6,.85))
    for z in (.135,.565,.995,1.425):
        for s in (-1,1):
            y=Y+2.17; 
            while y<Y+7.0:   # facings of one product, then the next one
                p=PK[q_.randrange(len(PK))]; n=q_.randint(2,5)
                for i in range(n):
                    if q_.random()<.93: LM.put(col,p,(x+s*(.35-p[1]/2-.01+q_.uniform(-.012,.006)),y+p[1]/2,z),math.pi/2*s+q_.uniform(-.07,.07))
                    y+=p[1]+.012
            for i in range(3): p=PK[q_.randrange(len(PK))]; LM.put(col,p,(x+s*(.08+.105*i),Y+2.17,z),q_.uniform(-.08,.08))   # end cap faces the door
for i in range(5):   # fridges
    x=-3.4+i*1.7; box('fg',1.6,.6,2.3,principled('fk',(.1,.1,.11),.4),(x,Y+8.6,1.15)); box('fi',1.4,.02,2.0,emis('fe',(.8,.95,1),1.5),(x,Y+8.29,1.2))
    for z in (.35,.8,1.25,1.7):
        for j in range(9): LM.put(col,LM.BOT[(i*2+int(z*4)+j//3)%len(LM.BOT)],(x-.6+j*.15,Y+8.12,z),0)
box('cn',1.6,.7,1.0,principled('cn',(.05,.22,.18),.4),(-.0,Y+7.2,.5),bev=.03)
# street props
T=model('metal_trash_can'); tb=next(iter(model('trashbag').values()))
for n,o in T.items():
    if 'rust' not in n: q=inst(o,(o.location.x+3.9-.5,2.35+o.location.y,o.location.z)); 
inst(tb,(4.7,2.2,0),.6,1.1); inst(tb,(4.35,1.75,0),2.2,.9); SL=next(iter(model('street_lamp_01').values())); inst(SL,(-4.6,-.9,0),math.pi/2,1.25)
spot((-4.2,-.9,4.6),(-3.6,-.6,0),2.2,(1,.62,.28),420)
import mh
E_=mh.doorman(col); K_=aim((-2.6,-4.2,3.2),(-.4,-1,1.2),.8,1.4,(1,.62,.32),60); AF=aim((0,Y+.6,2.4),(0,-3,0),3.5,2.2,(.9,1,.96),260)
IL=[m for m in bpy.data.materials if m.name.split('.')[0] in ('lt','fe','fe2')]; I0=[bs(m).inputs['Emission Strength'].default_value for m in IL]; AR=[o for o in bpy.data.objects if o.name.startswith('a') and o.type=='LIGHT' and o.data.type=='AREA' and abs(o.location.z-2.9)<.01][0]; led=bpy.data.materials['gr']
setup(4,60)
def pose(t):
    u=t-tl.SH['store'][0]; op=ex(u,.95,1.55)
    for o,x in DL: o.location.x=x-1.0*op
    for o,x in DR: o.location.x=x+1.0*op
    setemis(led,30 if u>.8 else .5)
    # walks in from the left, stops when the doors open, slowly turns to them, looks at his hands
    w=min(u,.95); x=-1.75+1.35*w+.12*ex(u,.95,1.25); yaw=lerp(-math.pi/2,0,ex(u,1.25,2.0)); a=1-ex(u,.9,1.2)
    dz=mh.walk(E_,u*5.2,a,lean=.10-.06*ex(u,1.2,1.6),head=-.28*(1-ex(u,1.0,1.4))+.25*ex(u,2.9,3.2)*(-1)*(1-ex(u,4.4,4.7)))
    h=ex(u,2.7,3.1)*(1-ex(u,4.7,5.1))
    if h>0:
        for sd,g in(('.L',1),('.R',-1)): E_.rot('upperarm01'+sd,('Y',-g*.75),('X',.35*h)); E_.rot('lowerarm01'+sd,('X',.25+1.2*h),('Z',-g*.25*h))
    E_.root.location=(x,-1.0,dz); E_.root.rotation_euler=(0,0,yaw)
    look(Vector((.62-.12*u*.3,-5.6+.10*u,1.30))+hand(t,.008),(.02,3.0,1.72),31,0,2.8,4.7)

if os.environ.get('SHOT','store')=='face':
    # the street behind him, out of focus
    bw=[emis(f'bw{i}',c,e) for i,(c,e) in enumerate((((1,.55,.20),1.5),((1,.68,.36),.9),((.45,.65,1),.5)))]
    box('bb',60,.6,16,brick,(0,-17.5,8)); box('bp',60,5,.2,pav,(0,-15,-.1))
    for i in range(-9,10):
        for j in range(4):
            box('bwf',1.0,.1,1.5,plas,(i*2.1,-17.18,2.2+j*3.2)); box('bwn',.8,.12,1.25,bw[rnd.randrange(3)] if rnd.random()<.42 else M['black'],(i*2.1,-17.15,2.2+j*3.2))
    for x in (-6.5,-1.2,4.4): cyl('lp',.06,5,M['black'],(x,-13.2,2.5)); cyl('lb',.20,.34,emis('lb',(1,.66,.32),42),(x,-13.2,5.1))
    aim((.9,1.6,2.3),(0,-1,1.6),1.2,1.0,(.86,1,.96),24); aim((-1.8,-2.6,2.6),(0,-1,1.6),.7,1.3,(1,.55,.25),60); aim((2.0,-2.2,2.2),(0,-1,1.6),.5,1.2,(.45,.62,1),34); AF.data.energy=26; FK=E_.rig.pose.bones
    def pose(t):
        u=t-tl.SH['face'][0]; br=.006*math.sin(t*2.2); sh=ex(u,1.32,1.6)*(1-ex(u,2.35,2.6)); lk=ex(u,2.45,2.62)
        E_.stand(arm=.78-.05*sh,elbow=.2,lean=br,head=.06-.10*ex(u,.55,.8)*(1-ex(u,1.2,1.4))+.04*sh,turn=-.10*ex(u,.1,.4)*(1-lk)+.05*math.sin(t*.9)*.3)
        mh.face(E_,blink=max(math.exp(-((u-.62)/.055)**2),math.exp(-((u-1.28)/.05)**2),math.exp(-((u-2.40)/.05)**2)),brow=.9*sh+.35*ex(u,.7,.9),look=(-.30*(1-lk)+.02,.02),mouth=.0)
        E_.root.location=(0,-1,0); E_.root.rotation_euler=(0,0,0); setemis(led,30)
        look(Vector((.30-.03*u,.62-.10*u,1.64))+hand(t,.004),(.0,-1,1.60),78,0,3.6,1.55-.10*u)
run(os.environ.get('SHOT','store'),pose)
