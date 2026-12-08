"""남은 줄 보기: python3 tools/dump.py 1_HighSchool_a [시작 개수]  → 키⇥종류⇥원문 (줄바꿈은 ⏎, 전각 공백은 □)"""
from common import *
scene=sys.argv[1]; lim=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
ko=load_ko(); n=0
for k,kind,s,sc in src():
    if sc!=scene or k in ko: continue
    print(f"{k}\t{kind}\t{s.replace(chr(10),'⏎').replace(chr(0x3000),'□')}"); n+=1
    if n>=lim: break
