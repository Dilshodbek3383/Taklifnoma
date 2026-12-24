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
pane(-3.5,2.2,Y); pane(3.5,2.2,Y); pane(-1.2-gap,2.0*.6,Y+.08); pane(1.2+gap,2.0*.6,Y+.08)
box('sens',.35,.12,.10,M['black'],(0,Y-.12,2.88),bev=.02); box('led',.05,.02,.03,emis('gr',(.1,1,.3),30),(0,Y-.19,2.88))
# interior
wh=principled('wh',(.8,.8,.8),.5); box('fl',9.2,9,.1,tex('marble_tiles',2.4,(1,1,1),.1,.5),(0,Y+4.6,-.02)); box('bk',9.2,.2,3.2,wh,(0,Y+9,1.6)); box('ce',9.2,9,.1,wh,(0,Y+4.6,3.05))
for s in (-1,1): box('sd',.2,9,3.2,wh,(s*W2,Y+4.6,1.6))
for x in (-2.6,0,2.6):
    for y in (1.5,4,6.5): box('lt',1.3,.3,.03,emis('lt',(.95,1,.98),9),(x,Y+y,2.97))
aim((0,Y+4,2.9),(0,Y+4,0),7,7,(.93,1,.97),190)
pr=[principled(f'pr{i}',c,.35,0,.4) for i,c in enumerate([(.8,.05,.04),(.9,.55,.03),(.04,.35,.75),(.1,.55,.15),(.85,.85,.8),(.6,.1,.45),(.95,.75,.1),(.05,.05,.07)])]
for x in (-3.3,-1.75,1.75,3.3):
    for z in (.12,.55,.98,1.41): box('sh',.7,5,.03,wh,(x,Y+4.6,z))
    box('sp',.05,5,1.7,wh,(x,Y+4.6,.85))
    for z in (.14,.57,1.0,1.43):
        for i in range(24):
            m=pr[(i//3+int(z*9)+int(x*3))%8]
            for s in (-1,1): h=.24+.05*((i//3)%3); (box if (i//3+int(z*7))%2 else lambda n,a,b,c,m,l:cyl(n,a/2,c,m,l,seg=14))('p',.13,.16,h,m,(x+s*.24,Y+2.25+i*.2,z+h/2+.02))
for i in range(5):   # fridges
    x=-3.4+i*1.7; box('fg',1.6,.6,2.3,principled('fk',(.1,.1,.11),.4),(x,Y+8.6,1.15)); box('fi',1.4,.02,2.0,emis('fe',(.8,.95,1),1.5),(x,Y+8.29,1.2))
    for z in (.35,.8,1.25,1.7):
        for j in range(9): cyl('bt',.055,.28,pr[(i*2+int(z*4))%8],(x-.6+j*.15,Y+8.2,z+.14),seg=12)
box('cn',1.6,.7,1.0,principled('cn',(.05,.22,.18),.4),(-.0,Y+7.2,.5),bev=.03)
# street props
T=model('metal_trash_can'); tb=next(iter(model('trashbag').values()))
for n,o in T.items():
    if 'rust' not in n: q=inst(o,(o.location.x+3.9-.5,2.35+o.location.y,o.location.z)); 
inst(tb,(4.7,2.2,0),.6,1.1); inst(tb,(4.35,1.75,0),2.2,.9); SL=next(iter(model('street_lamp_01').values())); inst(SL,(-4.6,-.9,0),math.pi/2,1.25)
spot((-4.2,-.9,4.6),(-3.6,-.6,0),2.2,(1,.62,.28),420)
import mh
E_=mh.elara(col); E_.stand(arm=.72,elbow=.25,head=-.03); E_.root.location=(-.38,-1.0,0); E_.root.rotation_euler=(0,0,.06)
aim((-2.6,-4.2,3.2),(-.4,-1,1.2),.8,1.4,(1,.62,.32),60)
aim((0,Y+.6,2.4),(0,-3,0),3.5,2.2,(.9,1,.96),260)
look((.62,-5.6,1.30),(.02,3.0,1.80),31,0,2.8,4.7)
setup(4,60); shoot('store')
