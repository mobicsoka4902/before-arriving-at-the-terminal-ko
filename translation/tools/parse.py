import UnityPy,sys,struct,json,collections
def rs(raw,off):
    n=struct.unpack_from('<i',raw,off)[0]; s=raw[off+4:off+4+n].decode('utf-8'); return s,(off+4+n+3)&~3
def parse(raw):
    off=28; name,off=rs(raw,off)
    cnt=struct.unpack_from('<i',raw,off)[0]; off+=4; cmds=[]
    for _ in range(cnt):
        t,n=struct.unpack_from('<ii',raw,off); off+=8; args=[]
        for _ in range(n): s,off=rs(raw,off); args.append(s)
        cmds.append([t,args])
    return name,cmds,raw[off:]
if __name__=='__main__':
    env=UnityPy.load(sys.argv[1]); out={}
    tc=collections.Counter()
    for o in env.objects:
        if o.type.name=='MonoBehaviour' and o.path_id in range(913,925):
            name,cmds,tail=parse(o.get_raw_data())
            out[o.path_id]={'name':name,'cmds':cmds,'tail':len(tail)}
            for t,a in cmds: tc[(t,tuple(a[0::2]))]+=1
    json.dump(out,open('/home/claude/baatt/scripts_main.json','w'),ensure_ascii=False)
    for k,v in out.items():
        texts=[a[a.index('text')+1] for t,a in v['cmds'] if 'text' in a[0::2]]
        print(k,v['name'],len(v['cmds']),'tail',v['tail'],'text cmds',len(texts),'chars',sum(map(len,texts)))
    for k,c in tc.most_common(40): print(c,k)
    print(collections.Counter(o.type.name for o in env.objects if 'Font' in o.type.name))
