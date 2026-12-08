"""검사: 모르는 키, 남은 일본어, 후리가나 표시, 앞머리(줄바꿈·전각 공백) 불일치. 마지막 줄 'bad 0' 이어야 빌드"""
from common import *
S={r[0]:r for r in src()}; ko=load_ko(); bad=0
for k,v in ko.items():
    if k not in S: print('모르는 키',k); bad+=1; continue
    s=S[k][2]
    if JP.search(v): print('일본어 남음',k,repr(v)); bad+=1
    if re.search(r'\{[^{}]*:[^{}]*\}',v): print('후리가나 표시',k,repr(v)); bad+=1
    if S[k][1]=='text' and PREFIX.match(s).group()!=PREFIX.match(v).group(): print('앞머리 다름',k,repr(s[:6]),repr(v[:6])); bad+=1
    if '​' in v: print('보이지 않는 글자 직접 넣음',k); bad+=1
print('lines',len(ko),'bad',bad)
