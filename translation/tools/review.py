"""검수 보조: 용어집 대조, 서술부 존댓말, 자주 틀리는 맞춤법, 공백. check.py 와 달리 '의심'만 보여 줌 (원문에 맞춘 의도된 경우가 많음)"""
from common import *
import collections
S={r[0]:r for r in src()}; ko=load_ko()
# (원문, 번역에 들어 있어야 할 말) — BUILD_NOTES 4번 용어집 기준
G=[('根津','네즈'),('友人','친구'),('ヒメ','히메'),('魚住','우오즈미'),('綾子','아야코'),('アヤ子','아야코'),('サト兄','사토'),('岸くん','기시'),
   ('公務員宿舎','공무원 숙소'),('神隠し','가미카쿠시'),('心霊スポット','심령 스폿'),('ペデストリアンデッキ','보행자 데크'),('合宿所','합숙소'),
   ('大学会館','대학회관'),('おいてけの森','오이테케'),('本宅','본댁'),('大ばあちゃん','왕할머니'),('運転手','운전기사'),('春日','가스가'),
   ('天久保','아마쿠보'),('土浦','쓰치우라'),('つくば','쓰쿠바'),('鳥居','도리이')]
SP=['수있','수없','것같','되요','몇일','왠만','어떻해','금새','희안','웬지','댓가','바램','설겆이','않되','됬','할께','오랫만','뵈요','역활','어의없','왠일']
out=collections.defaultdict(list)
for k,v in ko.items():
    s=S[k][2]; ty=S[k][1]
    for j,kk in G:
        if j in s and kk not in v: out[f'용어 {j}→{kk}'].append(k)
    for w in SP:
        if w in v: out['맞춤법 '+w].append(k)
    nar=re.sub(r'"[^"]*"|\'[^\']*\'','',v).strip()
    if ty=='text' and '"' not in v and re.search(r'(요|니다)[.!?…]*$',nar): out['서술부 존댓말(원문 확인)'].append(k)
    if '...' in v: out['... (……로)'].append(k)
    if '  ' in v.replace('　',''): out['공백 2칸'].append(k)
    if re.search(r' [,.!?]',v): out['문장부호 앞 공백'].append(k)
for t,ks in sorted(out.items()): print(len(ks),t,' '.join(ks[:30]))
print('검수 항목',len(out))
