"""Poly Haven (CC0) yuklovchi: python3 ph.py PAPKA hdri:nom[:2k] tex:nom[:2k] model:nom[:1k] ..."""
import json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
o=urllib.request.build_opener(); o.addheaders=[('User-Agent','video-assets/1.0')]; urllib.request.install_opener(o)
R=sys.argv[1]
def get(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for i in range(3):
        try: urllib.request.urlretrieve(u,p+'.part'); os.replace(p+'.part',p); return
        except Exception as e: err=e
    print('xato',u,err)
def one(a):
    k,n,*r=a.split(':'); f=json.load(urllib.request.urlopen('https://api.polyhaven.com/files/'+n))
    if k=='hdri': get(f['hdri'][r[0] if r else '2k']['hdr']['url'],f'{R}/hdri/{n}.hdr')
    elif k=='tex':
        for m in ('Diffuse','nor_gl','Rough','Displacement'):
            if m in f: get(f[m][r[0] if r else '2k']['jpg']['url'],f'{R}/tex/{n}/{m}.jpg')
    else:
        g=f['gltf'][r[0] if r else '1k']['gltf']; get(g['url'],f'{R}/model/{n}/{n}.gltf')
        for rel,x in g['include'].items():
            p=os.path.normpath(f'{R}/model/{n}/{rel}'); assert p.startswith(os.path.normpath(f'{R}/model/{n}')); get(x['url'],p)
    return a
with ThreadPoolExecutor(8) as e:
    for a in e.map(one,sys.argv[2:]): print('ok',a)
