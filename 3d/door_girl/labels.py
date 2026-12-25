# labels.py : invented package fronts for the shop shelves -> tex_lab.png (8x4 atlas)
from PIL import Image,ImageDraw,ImageFont; import random,math
import grade as G
R=random.Random(4); W=256; im=Image.new('RGB',(W*8,W*4)); f=lambda s:ImageFont.truetype(G.FD+'Inter-ExtraBold.otf',s)
N='OATLY-O CRUNCHO ZAPP! MOONMILK HERO\'S FIZZ THUNDER CLOUDPOP NIMBUS SUNBITE LAVA AMBRO KRISP TITAN NECTAR HALO BOLT PUFFS OLYMP COCO+ GLOW RIVER SPARK WINGS TEA HONEY MINT CHIPS JAVA PASTA RICE'.split()
P=[((196,28,30),(255,226,120)),((18,70,150),(255,255,255)),((24,120,62),(250,240,190)),((245,240,228),(180,30,40)),((240,170,30),(70,30,10)),((92,34,112),(255,210,80)),((30,30,36),(230,190,90)),((232,96,40),(255,250,235)),((120,190,205),(20,50,80))]
for k in range(32):
    a,b=P[(k*5+k//8)%9]; t=Image.new('RGB',(W,W),a); d=ImageDraw.Draw(t); s=k%4; dk=tuple(int(c*.72) for c in a)
    if s==0: d.ellipse((38,96,218,276),fill=b); d.ellipse((70,128,186,244),fill=dk)
    if s==1: d.polygon([(0,150),(W,96),(W,206),(0,W)],fill=b); [d.ellipse((60+i*50,168-i*14,96+i*50,204-i*14),fill=dk) for i in range(3)]
    if s==2: d.rectangle((0,118,W,214),fill=b); [d.line((i*22,214,i*22+50,118),fill=a,width=5) for i in range(-2,12)]
    if s==3: [d.polygon([(128,190)]+[(128+120*math.cos(q+i*.785),190+120*math.sin(q+i*.785)) for q in (0,.3)],fill=b) for i in range(8)]; d.ellipse((92,154,164,226),fill=dk)
    n=N[k%len(N)]; z=60
    while f(z).getlength(n)>W-28: z-=3
    d.text((W/2,56),n,font=f(z),fill=b,anchor='mm',stroke_width=3,stroke_fill=dk); d.text((W/2,240),R.choice(['NET WT 12 OZ','ORIGINAL','NEW RECIPE','330 ML','FAMILY SIZE']),font=f(17),fill=b if s!=0 else dk,anchor='mm'); im.paste(t,(k%8*W,k//8*W))
im.save('tex_lab.png')
