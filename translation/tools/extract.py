"""원문 추출: src/<game>.json = [[키, 종류, 원문, 장면이름], ...]
키 = '<game>/<path_id>/<명령 번호>', 종류 = text | name(화자 이름칸) | title(장 제목)"""
import sys,json,re,UnityPy
sys.path.insert(0,'/home/claude/baatt_ko/tools')
from config import *; from parse import parse
for g,p in GAMES.items():
    env=UnityPy.load(p['bundle']); rows=[]
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<1000 or not re.search('[\u3040-\u30ff]',raw.decode('utf-8','ignore')): continue
        try: name,cmds,tail=parse(raw)
        except Exception: continue
        if tail: continue
        for i,(t,a) in enumerate(cmds):
            keys=a[0::2]
            if t in(0,8) and keys==['text']: rows.append([f'{g}/{o.path_id}/{i}','text',a[1],name])
            elif t==15 and keys==['value'] and a[1]!='false': rows.append([f'{g}/{o.path_id}/{i}','name',a[1],name])
            elif t==16: rows.append([f'{g}/{o.path_id}/{i}','title',a[a.index('name')+1],name])
    json.dump(rows,open(f'{W}/src/{g}.json','w'),ensure_ascii=False,indent=0)
    print(g,len(rows),'text',sum(r[1]=='text' for r in rows))
