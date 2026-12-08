"""진행 표: python3 tools/status.py"""
from common import *
from collections import OrderedDict
ko=load_ko(); t=OrderedDict()
for k,kind,s,scene in src():
    g=k.split('/')[0]; key=(g,scene)
    a=t.setdefault(key,[0,0]); a[1]+=1; a[0]+=k in ko
tot=[0,0]
for (g,sc),(d,n) in t.items(): print(f'{g}\t{sc}\t{d}/{n}'); tot[0]+=d; tot[1]+=n
print('합계',f'{tot[0]}/{tot[1]}')
