"""빌드: python3 tools/build.py [main|side ...] → out/<game>/data.unity3d, global-metadata.dat"""
from common import *
import struct,UnityPy
from parse import parse
def ws(s):
    b=s.encode('utf-8'); o=struct.pack('<i',len(b))+b; return o+b'\0'*((-len(o))%4)
def ser(head,name,cmds):
    o=bytearray(head)+ws(name)+struct.pack('<i',len(cmds))
    for t,a in cmds:
        o+=struct.pack('<ii',t,len(a))
        for s in a: o+=ws(s)
    return bytes(o)
def patch_meta(srcp,dstp):
    b=bytearray(open(srcp,'rb').read()); slo,slc,sdo,sdc=struct.unpack_from('<4i',b,8); hit=None
    for i in range(slc//8):
        L,idx=struct.unpack_from('<Ii',b,slo+i*8)
        if b[sdo+idx:sdo+idx+L].startswith(',)]｝、。'.encode()): hit=(i,L,idx); break
    assert hit,'줄바꿈 글자 목록을 못 찾음'
    i,L,idx=hit; old=bytes(b[sdo+idx:sdo+idx+L]).decode()
    extra='"\'…~♪'+''.join(map(chr,range(0xAC00,0xD7A4)))+''.join(map(chr,range(0x3131,0x318F)))
    new=(old+extra).encode()
    while len(b)%4: b.append(0)
    ni=len(b)-sdo; b+=new; struct.pack_into('<Ii',b,slo+i*8,len(new),ni)
    open(dstp,'wb').write(b)
def build(g,ko):
    p=GAMES[g]; os.makedirs(f'{W}/out/{g}',exist_ok=True)
    env=UnityPy.load(p['bundle']); n=0
    mine={}
    for k,v in ko.items():
        gg,pid,i=k.split('/')
        if gg==g: mine.setdefault(int(pid),{})[int(i)]=v
    for o in env.objects:
        if o.type.name=='MonoBehaviour' and o.path_id in mine:
            raw=o.get_raw_data(); name,cmds,tail=parse(raw); assert not tail
            assert ser(raw[:28],name,cmds)==raw
            for i,v in mine[o.path_id].items():
                t,a=cmds[i]; key={16:'name',15:'value'}.get(t,'text'); j=a.index(key)
                if key=='text': v=v.replace(' ',' ​')
                a[j+1]=v; n+=1
            o.set_raw_data(ser(raw[:28],name,cmds))
        if o.type.name=='Texture2D' and g=='main':
            t=o.read()
            from PIL import Image
            from UnityPy.enums import TextureFormat
            ak=f'{W}/img_ko/atlas/{o.assets_file.name}_{o.path_id}.png'
            if t.m_Name.startswith('SpriteAtlas') and os.path.exists(ak):
                fmt=int(t.m_TextureFormat)
                if fmt==12: t.set_image(Image.open(ak).convert('RGBA'),target_format=TextureFormat.DXT5)
                else: t.set_image(Image.open(ak).convert('RGB'),target_format=TextureFormat.DXT1)
                t.save(); globals().setdefault('N_IMG',[]).append(f'{o.assets_file.name}:{o.path_id}')
            elif os.path.exists(f'{W}/img_ko/{t.m_Name}.png'):
                t.set_image(Image.open(f'{W}/img_ko/{t.m_Name}.png').convert('RGB'),target_format=TextureFormat.DXT1)
                t.save(); globals().setdefault('N_IMG',[]).append(t.m_Name)
        if o.type.name=='Font':
            f=o.read(); f.m_FontData=open(FONT,'rb').read(); f.save()
    open(f'{W}/out/{g}/data.unity3d','wb').write(env.file.save(packer='lz4'))
    patch_meta(p['meta'],f'{W}/out/{g}/global-metadata.dat')
    print(g,'replaced',n,'images',globals().get('N_IMG',[]))
if __name__=='__main__':
    ko=load_ko()
    for g in (sys.argv[1:] or ['main','side']): build(g,ko)
