"""원본 번들에서 그림(텍스처)과 스프라이트 좌표를 뽑아 CACHE 에 둠.
tex(g,'resources.assets:4') → PIL 이미지,  rects(g)['resources.assets:4'] → {'w','h','name','sprites':[[이름,x,y,w,h],...]}
스프라이트 좌표는 유니티 기준(왼쪽 아래 원점)."""
import os,json
from config import *
from PIL import Image
def _dir(g): d=f'{CACHE}/img/{g}'; os.makedirs(d,exist_ok=True); return d
def _extract(g):
    import UnityPy
    env=UnityPy.load(GAMES[g]['bundle']); R={}
    for o in env.objects:
        if o.type.name=='Texture2D':
            t=o.read(); k=f'{o.assets_file.name}:{o.path_id}'
            if t.m_Width==0: continue
            R.setdefault(k,{'sprites':[]}).update(w=t.m_Width,h=t.m_Height,name=t.m_Name,fmt=int(t.m_TextureFormat))
            t.image.save(f'{_dir(g)}/{k.replace(":","_")}.png')
    for o in env.objects:
        if o.type.name=='Sprite':
            s=o.read(); rd=s.m_RD; t=rd.texture
            try: tf=t.deref().assets_file.name
            except Exception: tf=o.assets_file.name
            r=rd.textureRect; k=f'{tf}:{t.m_PathID}'
            if k in R: R[k]['sprites'].append([s.m_Name,round(r.x),round(r.y),round(r.width),round(r.height)])
    json.dump(R,open(f'{_dir(g)}/rects.json','w',encoding='utf-8'),ensure_ascii=False)
_R={}
def rects(g):
    if g not in _R:
        p=f'{_dir(g)}/rects.json'
        if not os.path.exists(p): _extract(g)
        _R[g]=json.load(open(p,encoding='utf-8'))
    return _R[g]
def tex(g,key):
    rects(g); return Image.open(f'{_dir(g)}/{key.replace(":","_")}.png')
def by_name(g,name):
    """텍스처 이름으로 키 찾기 (단독 텍스처용)"""
    return [k for k,v in rects(g).items() if v['name']==name]
def sprite(g,key,name,idx=0):
    """PIL 좌표(왼쪽 위) x,y,w,h"""
    a=rects(g)[key]; ss=[s for s in a['sprites'] if s[0]==name]; n,x,y,w,h=ss[idx]
    return x,a['h']-y-h,w,h
def find_sprite(g,name):
    return [(k,s) for k,v in rects(g).items() for s in v['sprites'] if s[0]==name]
