import bpy,bmesh,math,random
def make(col):
    global PK,BOT
    m=bpy.data.materials.new('lab'); m.use_nodes=True; N=m.node_tree; b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED'); i=N.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(__file__.replace('labels_mesh.py','tex_lab.png')); N.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.34; b.inputs['Coat Weight'].default_value=.3
    def pm(n,c,r,me=0,tr=0): q=bpy.data.materials.new(n); q.use_nodes=True; b=next(z for z in q.node_tree.nodes if z.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me; b.inputs['Transmission Weight'].default_value=tr; return q
    tin=pm('tin',(.75,.75,.76),.25,1); R=random.Random(9); PK=[]; BOT=[]
    def cell(k,u,v): return ((k%8+.02+.96*u)/8,1-(k//8+1-.02-.96*v)/4)
    def lathe(k,prof,label,mats,seg=20):   # prof: (r,z) ; label=(z0,z1) band gets the printed front (camera side -Y)
        bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); V=[[bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for a in (math.tau*s/seg-math.pi/2 for s in range(seg))] for r,z in prof]
        for a,b,(r0,z0),(r1,z1) in zip(V,V[1:],prof,prof[1:]):
            for s in range(seg):
                f=bm.faces.new((a[s],a[(s+1)%seg],b[(s+1)%seg],b[s])); f.smooth=True; L=label[0]-1e-4<=z0 and z1<=label[1]+1e-4; f.material_index=0 if L else (2 if z0>=mats[2] else 1)
                if L:
                    for l,(ss,z) in zip(f.loops,((s,z0),(s+1,z0),(s+1,z1),(s,z1))): u=(ss/seg*2+.5)%2; u=u if u<=1 else 2-u; l[uv].uv=cell(k,u,(z-label[0])/(label[1]-label[0]))
        me=bpy.data.meshes.new('pk'); bm.faces.new(V[-1]); bm.to_mesh(me); bm.free(); [me.materials.append(q) for q in (m,mats[0],mats[1])]; return me
    for k in range(32):
        t=k%4
        if t in(0,1):
            w,d,h=(.15,.06,.23) if t else (.19,.07,.29); w*=R.uniform(.85,1.05); h*=R.uniform(.85,1.05); bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,verts=bm.verts,vec=(w,d,h)); bmesh.ops.translate(bm,verts=bm.verts,vec=(0,0,h/2))
            for f in bm.faces:
                n=f.normal
                for l in f.loops: c=l.vert.co; q=(c.x/w+.5) if abs(n.y)>.5 else (.03+.05*(c.y/d+.5)); q=1-q if n.y>.5 else q; l[uv].uv=cell(k,q,c.z/h if abs(n.z)<.5 else .97)
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.0025,segments=1); me=bpy.data.meshes.new('pk'); bm.to_mesh(me); bm.free(); me.materials.append(m); PK.append((me,w,h))
        elif t==2: PK.append((lathe(k,[(.036,0),(.040,.006),(.040,.115),(.037,.121),(.034,.119)],(.006,.115),(tin,tin,9)),.082,.12))
        else:
            c=[(.5,.12,.04),(.05,.30,.12),(.75,.5,.1),(.7,.75,.8)][k//8]; liq=pm(f'lq{k}',c,.08,0,.35); cap=pm(f'cp{k}',[(.8,.05,.04),(.9,.9,.9),(.05,.2,.6),(.05,.05,.06)][k//8],.4)
            e=(lathe(k,[(.034,0),(.040,.008),(.040,.05),(.0405,.051),(.0405,.145),(.040,.146),(.040,.17),(.030,.205),(.015,.235),(.014,.250),(.0165,.251),(.0165,.272),(.012,.274)],(.051,.145),(liq,cap,.2505)),.084,.27); PK.append(e); BOT.append(e)
    return PK
def put(col,p,loc,rz): o=bpy.data.objects.new('pk',p[0]); col.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rz); return o
