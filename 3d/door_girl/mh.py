"""Realistic people from MakeHuman data (base body, targets, skins, clothes, hair, rig). Faces +Y, metres, feet at z=0."""
import numpy as np, json, os, bpy, math
from mathutils import Vector, Matrix
D=os.environ.get('MH_DATA','/tmp/claude-0/s/988046823781/scratchpad/mh/deb/x/usr/share/makehuman/data'); TG=os.environ.get('MH_TARGETS','/tmp/claude-0/s/988046823781/scratchpad/mh/mh/makehuman/data/targets/macrodetails')
_b=np.load(f'{D}/3dobjs/base.npz'); _rig=json.load(open(f'{D}/rigs/default.mhskel')); _w=json.load(open(f'{D}/rigs/default_weights.mhw'))['weights']
BN=list(_w); BI={b:i for i,b in enumerate(BN)}; NV=len(_b['coord'])
WM=np.zeros((NV,len(BN)),np.float32)
for b,l in _w.items():
    if l: a=np.array(l); WM[a[:,0].astype(int),BI[b]]=a[:,1]
def _names(z): return b''.join(z['fgstr'].tolist()) if z['fgstr'].dtype.kind=='S' else b''
_raw=np.asarray(_b['fgstr']); _s=b''.join(c if c else b'\0' for c in _raw.tolist()); _i=list(_b['fgidx'])+[len(_s)]; GN=[_s[_i[k]:_i[k+1]].strip(b'\0').decode() for k in range(len(_i)-1)]
def target(co,n,k=1):
    a=[l.split() for l in open(f'{TG}/{n}.target') if l[0]!='#' and l.strip()]
    if not a: return
    i=np.array([int(q[0]) for q in a]); co[i]+=k*np.array([[float(x) for x in q[1:4]] for q in a])
def conv(c,z0): return np.stack([-c[:,0],c[:,2],c[:,1]-z0],-1)/10
def _mesh(name,co,fv,uv,fuv,keep=None):
    fv=fv.astype(int); fuv=fuv.astype(int)
    if keep is not None: ok=keep[fv].all(1); fv=fv[ok]; fuv=fuv[ok]
    used=np.unique(fv); re=-np.ones(len(co),int); re[used]=np.arange(len(used)); F=[]; U=[]
    for f,u in zip(re[fv],fuv):
        f=list(f); u=list(u)
        if f[3]==f[0] or f[3]==f[2]: f=f[:3]; u=u[:3]
        F.append(f[::-1]); U+=u[::-1]
    me=bpy.data.meshes.new(name); me.from_pydata(co[used].tolist(),[],F); l=me.uv_layers.new(name='UV'); l.data.foreach_set('uv',uv[U].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); 
    me.validate(); return me,used
def _mat(folder,mh,tint=(1,1,1),rough=.7,hair=False,sat=1,skin=False,val=1,flat=None):
    p={}
    for l in open(f'{folder}/{mh}'):
        q=l.split()
        if len(q)>1: p.setdefault(q[0],q[1])
    m=bpy.data.materials.new(mh); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough
    def T(k,data=False):
        t=N.new('ShaderNodeTexImage'); f=os.path.normpath(f'{folder}/{os.path.dirname(mh)}/{p[k]}'); t.image=bpy.data.images.load(f,check_existing=True)
        if data: t.image.colorspace_settings.name='Non-Color'
        return t
    if 'diffuseTexture' in p:
        t=T('diffuseTexture'); h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L.new(t.outputs[0],h.inputs['Color']); v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; v.inputs[1].default_value=tint; L.new(h.outputs[0],v.inputs[0]); L.new(v.outputs[0],b.inputs['Base Color'])
        if flat:
            x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[0].default_value=.72; L.new(v.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*flat,1); L.new(x.outputs[2],b.inputs['Base Color'])
        if p.get('transparent')=='True' or hair: L.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if 'normalmapTexture' in p:
        t=T('normalmapTexture',True); n=N.new('ShaderNodeNormalMap'); L.new(t.outputs[0],n.inputs['Color']); L.new(n.outputs[0],b.inputs['Normal'])
    if skin: b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.012,.004,.002); b.inputs['Subsurface Scale'].default_value=1; b.inputs['Roughness'].default_value=.48
    if hair: b.inputs['Specular IOR Level'].default_value=.4
    return m
class Human:
    """parts: list of (folder relative to data, dict of material options)"""
    def __init__(s,col,sex='female',race='caucasian',age='young',skin='young_caucasian_female/young_caucasian_female',parts=(),height=0,ideal=.6,muscle='average',weight='average',sub=1):
        co=_b['coord'].astype(np.float64).copy(); target(co,f'{race}-{sex}-{age}'); target(co,f'universal-{sex}-{age}-{muscle}muscle-{weight}weight')
        if ideal: target(co,f'proportions/{sex}-{age}-{muscle}muscle-{weight}weight-idealproportions',ideal)
        if height: target(co,f"height/{sex}-{age}-{muscle}muscle-{weight}weight-{'max' if height>0 else 'min'}height",abs(height))
        body=np.zeros(NV,bool); g=[i for i,n in enumerate(GN) if n=='body']; bf=np.isin(_b['group'],g); body[np.unique(_b['fvert'][bf])]=True; s.z0=co[body][:,1].min()
        keep=body.copy(); s.root=bpy.data.objects.new('human',None); col.objects.link(s.root); s.col=col; s.objs=[]
        fit=[]; shoe=0
        for folder,opt in parts:
            fd=f'{D}/{folder}'; nm=os.path.basename(folder); fit.append((fd,nm,opt,*s._fit(fd,nm,co)))
            for a in fit[-1][-1]: keep[a]=False
        for f in fit:
            if 'shoes' in f[1]: s.z0=min(s.z0,f[3][:,1].min())
        # armature
        J={k:co[v].mean(0) for k,v in _rig['joints'].items()}; ar=bpy.data.armatures.new('rig'); s.rig=bpy.data.objects.new('rig',ar); col.objects.link(s.rig); s.rig.parent=s.root; bpy.context.view_layer.objects.active=s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for b,q in _rig['bones'].items():
            e=ar.edit_bones.new(b); e.head=conv(J[q['head']][None],s.z0)[0]; e.tail=conv(J[q['tail']][None],s.z0)[0]
            if (e.tail-e.head).length<1e-4: e.tail=e.head+Vector((0,0,.01))
        for b,q in _rig['bones'].items():
            if q['parent']: ar.edit_bones[b].parent=ar.edit_bones[q['parent']]
        bpy.ops.object.mode_set(mode='OBJECT'); s.rig.hide_render=True
        for p in s.rig.pose.bones: p.rotation_mode='QUATERNION'
        me,used=_mesh('body',conv(co,s.z0),_b['fvert'][bf],_b['texco'],_b['fuvs'][bf],keep); me.materials.append(_mat(f'{D}/skins/{os.path.dirname(skin)}',os.path.basename(skin)+'.mhmat',skin=True)); s._bind('body',me,WM[used],1)
        for fd,nm,opt,c2,w2,_ in fit:
            z=np.load(f'{fd}/{nm}.npz'); me,used=_mesh(nm,conv(c2,s.z0),z['fvert'],z['texco'],z['fuvs']); mo=dict(opt); lo=mo.pop('legs',None); mt0=mo.get('mat',nm); me.materials.append(_mat(fd,mo.pop('mat',nm)+'.mhmat',**mo))
            if lo is not None: me.materials.append(_mat(fd,mt0+'.mhmat',**lo)); s._legs(me)
            s._bind(nm,me,w2[used],0 if 'hair' in fd else sub)
    def _legs(s,me):
        "connected parts whose top is near the waist and that reach the ankles get material 1"
        n=len(me.vertices); p=list(range(n))
        def f(a):
            while p[a]!=a: p[a]=p[p[a]]; a=p[a]
            return a
        for e in me.edges: p[f(e.vertices[0])]=f(e.vertices[1])
        z={}
        for v in me.vertices: r=f(v.index); q=z.setdefault(r,[9,-9]); q[0]=min(q[0],v.co.z); q[1]=max(q[1],v.co.z)
        for g in me.polygons:
            if z[f(g.vertices[0])][0]<.4: g.material_index=1
    def _fit(s,fd,nm,co):
        sc=[1,1,1]; R=[]; dv=[]; md=None
        for l in open(f'{fd}/{nm}.mhclo'):
            if l[0]=='#' or not l.strip(): continue
            q=l.split()
            if q[0] in('x_scale','y_scale','z_scale'): i='xyz'.index(q[0][0]); sc[i]=abs(co[int(q[1])][i]-co[int(q[2])][i])/float(q[3])
            elif q[0]=='verts': md='v'
            elif q[0]=='delete_verts': md='d'
            elif md=='v' and (q[0].isdigit()): R.append(q)
            elif md=='d':
                if not (q[0].isdigit()): md=None; continue
                k=0
                while k<len(q):
                    if k+2<len(q) and q[k+1]=='-': dv+=range(int(q[k]),int(q[k+2])+1); k+=3
                    else: dv.append(int(q[k])); k+=1
        n=len(R); I=np.zeros((n,3),int); w=np.zeros((n,3)); d=np.zeros((n,3))
        for k,q in enumerate(R):
            if len(q)==1: I[k]=int(q[0]); w[k]=(1,0,0)
            else: I[k]=[int(x) for x in q[:3]]; w[k]=[float(x) for x in q[3:6]]; d[k]=[float(x) for x in q[6:9]]
        return (co[I]*w[...,None]).sum(1)+d*np.array(sc), (WM[I]*w[...,None]).sum(1), dv
    def _bind(s,nm,me,W,sub):
        o=bpy.data.objects.new(nm,me); s.col.objects.link(o); o.parent=s.root; W=np.clip(W,0,None); W=W/np.maximum(W.sum(1,keepdims=True),1e-6)
        for j in np.nonzero(W.max(0)>.01)[0]:
            g=o.vertex_groups.new(name=BN[j]); i=np.nonzero(W[:,j]>.01)[0]; q=np.round(W[i,j],2)
            for v in np.unique(q): g.add(i[q==v].tolist(),float(v),'REPLACE')
        a=o.modifiers.new('a','ARMATURE'); a.object=s.rig
        if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
        s.objs.append(o)
    def rot(s,b,*r):
        """rotate bone b by (axis,'xyz' or vector, angle) in the figure's own axes (x=its right->left?, y=front, z=up)"""
        p=s.rig.pose.bones[b]; B=p.bone.matrix_local.to_3x3(); R=Matrix.Identity(3)
        for ax,an in r: R=Matrix.Rotation(an,3,ax)@R
        p.rotation_quaternion=(B.inverted()@R@B).to_quaternion()
    def pose(s,**k):
        """each value: list of (axis,angle)"""
        for b,r in k.items(): s.rot(b.replace('_','.') if b[-2:] in('_L','_R') else b,*r)
    def stand(s,arm=.80,elbow=.10,legs=.06,lean=0,head=0,turn=0):
        for sd,q in(('.L',1),('.R',-1)):
            s.rot('upperarm01'+sd,('Y',-q*arm),('X',.05)); s.rot('lowerarm01'+sd,('X',elbow-.42)); s.rot('upperleg01'+sd,('Y',-q*legs*.9),('Z',q*.0)); s.rot('foot'+sd,('Y',q*legs*.7)); 
            for f in range(2,6):
                for j in(1,2,3): s.rot(f'finger{f}-{j}{sd}',('Y',q*-.22))
        s.rot('spine03',('X',-lean)); s.rot('neck02',('X',-head),('Z',turn))
def walk(H,ph,amp=1,arm=.8,lean=.03,head=0):
    H.stand(arm=arm,elbow=.22,lean=lean,head=head,legs=.045)
    for sd,g,o in(('.L',1,0),('.R',-1,math.pi)):
        q=ph+o; H.rot('upperleg01'+sd,('X',.40*amp*math.sin(q)+.04),('Y',-g*.04)); H.rot('lowerleg01'+sd,('X',-amp*(.10+.85*max(0,math.cos(q))**2))); H.rot('foot'+sd,('X',amp*.18*math.sin(q)))
        H.rot('upperarm01'+sd,('Y',-g*arm),('X',-.32*amp*math.sin(q)+.03)); H.rot('lowerarm01'+sd,('X',-.16+.22*amp*max(0,-math.sin(q))))
    H.rot('spine05',('Z',.05*amp*math.sin(ph)))
    return .022*amp*math.cos(2*ph)-.02*amp
P_='clothes/'; HR='hair/'
FACE=[('eyes/low-poly',dict(mat='../materials/brown',rough=.1)),('eyebrows/eyebrow001',dict(hair=True)),('eyelashes/eyelashes01',dict(hair=True))]
def elara(col,**k):
    jk=dict(tint=(2.6,.30,.20),rough=.8,sat=.25); jn=dict(rough=.85,val=.55,sat=.8)
    return Human(col,parts=[(P_+'male_casualsuit05',dict(jk,legs=jn)),(P_+'shoes05',dict(rough=.5)),(HR+'long01',dict(hair=True,rough=.38,tint=(1.6,1.1,.9),flat=(.115,.045,.020)))]+FACE,height=.25,ideal=1,**k)
def doorman(col,**k):
    jk=dict(tint=(9.5,5.6,.62),rough=.78,sat=.12); jn=dict(rough=.85,val=.5,sat=.7)
    H=Human(col,sex='male',skin='young_caucasian_male/young_caucasian_male',parts=[(P_+'male_casualsuit05',dict(jk,legs=jn)),(P_+'shoes05',dict(rough=.5)),(HR+'short02',dict(hair=True,rough=.5,tint=(.9,.68,.5)))]+[('eyes/low-poly',dict(mat='../materials/brownlight',rough=.1))]+FACE[1:],height=.15,ideal=.7,**k)
    H.fwd=1; strands(H); return H
SK={'f':['young_caucasian_female/young_caucasian_female','young_african_female/young_african_female','young_asian_female/young_asian_female','middleage_caucasian_female/middleage_caucasian_female'],'m':['young_caucasian_male/young_caucasian_male','young_african_male/young_african_male','young_asian_male/young_asian_male','middleage_caucasian_male/middleage_caucasian_male']}
TI=[(1,1,1),(.5,.6,1.3),(1.7,.9,.5),(.45,.45,.5),(1.3,1.2,1.0),(.6,1.1,.7),(1.8,.5,.5),(1.1,1.1,1.5)]
def extra(col,i,poser=None):
    """one varied bystander, posed and frozen to a single mesh for instancing"""
    import random; q=random.Random(i*7+1); f=i%2==0; r=['caucasian','african','asian','caucasian'][(i//2)%4]; sk=SK['f' if f else 'm'][(i//2)%4]
    cl=q.choice(['female_elegantsuit01','male_casualsuit03','male_casualsuit05'] if f else ['male_casualsuit01','male_casualsuit03','male_casualsuit05','male_casualsuit06','male_worksuit01','male_elegantsuit01']); h=q.choice(['bob01','bob02','braid01','ponytail01','long01'] if f else ['short01','short02','short04','short03','afro01'] if r!='african' else ['afro01','short04'])
    H=Human(col,sex='female' if f else 'male',race=r,skin=sk,parts=[(P_+cl,dict(tint=TI[i%8],rough=.85,sat=.7,legs=dict(rough=.85,val=q.uniform(.4,.9),sat=.6))),(P_+q.choice(['shoes01','shoes03','shoes05','shoes06']),dict(rough=.5)),(HR+h,dict(hair=True,rough=.5))]+FACE,height=q.uniform(-.3,.5),ideal=.6,sub=0)
    H.stand(arm=q.uniform(.7,.85),elbow=q.uniform(.1,.35),lean=q.uniform(-.03,.05),turn=q.uniform(-.25,.25))
    if poser: poser(H,q,i)
    return freeze(H)
def freeze(H):
    import bmesh
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); obs=[]
    for o in H.objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new('fz',me); H.col.objects.link(q); obs.append(q)
    for o in H.objs+[H.rig,H.root]: bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=obs[0],object=obs[0],selected_editable_objects=obs,selected_objects=obs): bpy.ops.object.join()
    o=obs[0]; H.col.objects.unlink(o); return o
def cheer(H,q,i):
    a=i%4
    if a==0:      # phone held up
        H.rot('upperarm01.L',('X',1.15),('Y',-.35)); H.rot('lowerarm01.L',('X',1.0))
    elif a==1:    # both arms up
        for sd,g in(('.L',1),('.R',-1)): H.rot('upperarm01'+sd,('Y',g*1.0)); H.rot('lowerarm01'+sd,('Y',g*.5))
    elif a==2:    # hands to the mouth
        for sd,g in(('.L',1),('.R',-1)): H.rot('upperarm01'+sd,('Y',-g*.7),('X',.75)); H.rot('lowerarm01'+sd,('X',1.7),('Z',g*.6))
def face(H,blink=0,brow=0,look=(0,0),mouth=0,lid=float(os.environ.get('LID','.5'))):
    for sd in('.L','.R'):
        H.rot('orbicularis03'+sd,('X',-lid*blink)); H.rot('orbicularis04'+sd,('X',.12*blink)); H.rot('eye'+sd,('X',look[1]),('Z',look[0])); H.rot('oculi01'+sd,('X',-.35*brow)); H.rot('oculi02'+sd,('X',-.25*brow))
    H.rot('jaw',('X',-.2*mouth))
def strands(H,n=42000,seed=5):
    "real hair strands grown over the hair cap mesh, bound to the head bone"
    cap=next(o for o in H.objs if 'short' in o.name or 'long' in o.name); me=cap.data; r=np.random.default_rng(seed)
    co=np.array([v.co for v in me.vertices]); me.calc_loop_triangles(); T=np.array([t.vertices for t in me.loop_triangles]); A,B,C_=co[T[:,0]],co[T[:,1]],co[T[:,2]]; cr=np.cross(B-A,C_-A); ar=np.linalg.norm(cr,axis=1); N=cr/np.maximum(ar,1e-9)[:,None]
    c=(co.max(0)+co.min(0))/2; h=co[:,2].max()-co[:,2].min(); out=((A+B+C_)/3-c); N*=np.sign((N*out).sum(1))[:,None]; M_=(A+B+C_)/3; fy=(M_[:,1]-c[1])*(1 if H.fwd>0 else -1)/(co[:,1].max()-c[1]); w=ar*(M_[:,2]>co[:,2].min()+.10*h)*(1+1.6*np.clip(fy,0,1))
    t=r.choice(len(T),n,p=w/w.sum()); u=np.sqrt(r.random(n)); v=r.random(n); P=A[t]*(1-u)[:,None]+B[t]*(u*(1-v))[:,None]+C_[t]*(u*v)[:,None]; nn=N[t]
    fr=np.array([0,1.,0]) if H.fwd>0 else np.array([0,-1.,0]); crown=np.array([c[0]+.012,c[1]-fr[1]*.035,co[:,2].max()]); d=P-crown; d-=nn*(d*nn).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    top=np.clip((P[:,2]-c[2])/(co[:,2].max()-c[2]),0,1); side=np.array([1.,0,0]); d=d+.55*top[:,None]*side+.25*fr*top[:,None]
    cl=r.standard_normal((260,3)); k=np.argmin(((P[:,None,::1]-P[r.integers(0,n,260)][None])**2).sum(2),1) if n<=60000 else r.integers(0,260,n); jit=cl[k]*.30+r.standard_normal((n,3))*.16; d=d+jit+(.95*np.clip(fy[t],0,1)*(1-.5*top))[:,None]*side; d-=nn*np.minimum(0,(d*nn).sum(1))[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]
    fq=np.clip(fy[t],0,1); L=(.018+.030*top)*(1-.40*fq*np.clip(1.25-top,0,1))*r.uniform(.6,1.2,n); K=6; X=np.zeros((n,K,3))
    lift=.30+.55*top*r.uniform(.5,1.2,n)
    for j in range(K): s=j/(K-1); X[:,j]=P-nn*.007+(d*(L*s)[:,None])+nn*(L*lift*(s-.75*s*s)+.004*s)[:,None]; X[:,j,2]-=.35*L*s*s
    hc=bpy.data.hair_curves.new('hair'); hc.add_curves([K]*n); hc.points.foreach_set('position',X.ravel().astype('f4')); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(1,.25,K),n).astype('f4')*.00011)
    o=bpy.data.objects.new('hair',hc); H.col.objects.link(o); m=bpy.data.materials.new('hairm'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.parametrization='MELANIN'
    for kx,vx in (('Melanin',.80),('Melanin Redness',.55),('Roughness',.32),('Radial Roughness',.42),('Random Color',.25),('Random Roughness',.2)):
        if kx in b.inputs: b.inputs[kx].default_value=vx
    nt.links.new(b.outputs[0],next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL').inputs[0]); hc.materials.append(m)
    pb=H.rig.data.bones['head']; o.parent=H.rig; o.parent_type='BONE'; o.parent_bone='head'; o.matrix_parent_inverse=(Matrix.Translation((0,pb.length,0))).inverted()@pb.matrix_local.inverted()   # rest pose = mesh space
    for v in me.vertices: v.co=Vector(np.array(v.co)-.0065*np.array(v.co-Vector(c))/np.linalg.norm(np.array(v.co)-c))
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); s_=1 if H.fwd>0 else -1; zf=[v.co.z for v in bm.verts if (v.co.y-c[1])*s_>.55*(co[:,1].max()-c[1])]; lim=min(zf)+.022 if zf else -9; bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.calc_center_median().y-c[1])*s_>.30*(co[:,1].max()-c[1]) and f.calc_center_median().z<lim],context='FACES'); bm.to_mesh(me); bm.free()
    for mt in me.materials:
        b=next((q for q in mt.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None)
        if b:
            for l in list(b.inputs['Base Color'].links): mt.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value=(.018,.010,.006,1); b.inputs['Roughness'].default_value=.8
    H.hair=o; return o
