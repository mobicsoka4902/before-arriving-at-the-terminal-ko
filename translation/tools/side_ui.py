# 사이드 스토리 그림(스프라이트 아틀라스) 속 일본어를 한글로 바꿈
# 결과: img_ko/side/atlas/<assets파일>_<path_id>.png  (build.py 가 사이드 번들에 넣음)
# 사용: python tools/side_ui.py
import cv2, numpy as np, os, sys
from PIL import Image
from config import W
import imgsrc
import ui
from ui import Canvas, rel, GOTHIC, SANS_R, MINCHO_B, BLACK, NAVY
from title import logo_layer
G='side'; OUT=f'{W}/img_ko/side/atlas'; os.makedirs(OUT,exist_ok=True)
_C={}
def canvas(key):
    if key not in _C: _C[key]=Canvas(imgsrc.tex(G,key))
    return _C[key]
def sb(key,name,idx=0): return imgsrc.sprite(G,key,name,idx)
def save_all():
    for key,C in _C.items(): C.im.save(f'{OUT}/{key.replace(":","_")}.png')

# ---------- 타이틀 로고 ----------
# 로고 있는 그림(sharedassets3:3 Background/SecondBackground)과 로고 없는 같은 그림(titlemenu_ss_*)이 둘 다 있으므로
# 로고 없는 그림을 바탕으로 쓰고, 영어 부제·SideStory 딱지만 원래 그림에서 가져온 뒤 한글 로고를 얹음
ENG_BAND=(240,105,968,135); ENG_TOP=118; ENG_BASE=128; G_DESC=(570,600); TICK=(453,121,463,128)
def title():
    key='sharedassets3.assets:3'; C=canvas(key); a=np.asarray(C.im).copy()
    for spr,clean in [('Background','titlemenu_ss_01hiru'),('SecondBackground','titlemenu_ss_02yuki')]:
        x,y,w,h=sb(key,spr); I=a[y:y+h,x:x+w,:3].copy()
        ck,_=imgsrc.find_sprite(G,clean)[0]; cx,cy,cw,ch=sb(ck,clean)
        B=np.asarray(imgsrc.tex(G,ck).convert('RGB'))[cy:cy+ch,cx:cx+cw]
        D=(np.abs(I.astype(int)-B.astype(int)).max(2)>10).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(D,np.ones((3,3),np.uint8)),connectivity=8)
        hsv=cv2.cvtColor(I,cv2.COLOR_RGB2HSV)
        keep=np.zeros(n,bool)
        for i in range(1,n):
            X,Y,Wd,Hd,A=st[i]; sel=lab==i
            if A>300 and hsv[...,1][sel&(D>0)].mean()>90: keep[i]=True        # 분홍 SideStory 딱지
        K=keep[lab]&(lab>0)
        # 영어 부제: 영어 줄 띠 안에서, 글자 높이까지 올라오는 조각만 살림 (일본어 획과 붙은 글자도 살아남음)
        band=np.zeros_like(K); band[ENG_BAND[1]:ENG_BAND[3],ENG_BAND[0]:ENG_BAND[2]]=True
        band[ENG_BASE-1:,:]=False; band[ENG_BASE-1:ENG_BAND[3],G_DESC[0]:G_DESC[1]]=True   # 기준선 아래는 g 꼬리만
        band[TICK[1]:TICK[3],TICK[0]:TICK[2]]=False   # 두 번째 r 옆 'ザ' 획 끝
        Kb=(band&(D>0)&(~keep[lab])&(lab>0)).astype(np.uint8)
        nb,lb,sb_,_=cv2.connectedComponentsWithStats(Kb,connectivity=4)
        for i in range(1,nb):
            if sb_[i][1]<=ENG_TOP or sb_[i][1]+sb_[i][3]<=ENG_BASE: K|=lb==i     # 글자 높이까지 올라오는 조각만 (밑에서 들어온 일본어 획 끝은 버림)
        al=logo_layer((w,h))[...,None]
        out=(B*(1-al)+255*al)
        out=np.where(K[...,None],I,out).clip(0,255).astype(np.uint8)
        a[y:y+h,x:x+w,:3]=out
    C.im=Image.fromarray(a)

# ---------- 에피소드 카드 (세로쓰기) ----------
from PIL import ImageDraw
from ui import font
def vtext(C,cx,y0,txt,fspec,size,color,pitch,gap=0.5):
    """세로쓰기: 글자를 가운데 맞춰 위에서부터 pitch 간격으로. 띄어쓰기는 gap*pitch"""
    d=ImageDraw.Draw(C.im); f=font(fspec,size); y=y0
    for ch in txt:
        if ch==' ': y+=pitch*gap; continue
        b=d.textbbox((0,0),ch,font=f); d.text((cx-(b[0]+b[2])/2,y-b[1]),ch,font=f,fill=color); y+=pitch
SS={'SS1':'전화박스','SS2':'면허를 땄다'}
def cards():
    key='sharedassets3.assets:4'; C=canvas(key)
    for n in ['SS1Button','SS1ButtonHover','SS1ButtonFinished','SS1ButtonHoverFinished','SS2Button','SS2ButtonHover','SS2ButtonFinished','SS2ButtonHoverFinished']:
        x,y,w,h=sb(key,n); box=(x+74,y+6,x+114,y+181)
        if 'Hover' in n: C.erase_tex((x,y,x+w,y+h),[box])
        else: C.erase(box,'dark')
        vtext(C,x+94,y+14,SS[n[:3]],MINCHO_B,27,NAVY,30)

# ---------- 버튼 ----------
def button(key,name,box,txt,size,kind='dark',color=BLACK,fspec=GOTHIC,pad=4,src=None):
    """box: 스프라이트 안 좌표. Hover(거친 무늬) 버튼은 무늬를 복사해 채움"""
    for idx in range(sum(1 for q in imgsrc.rects(G)[key]['sprites'] if q[0]==name)):
        C=canvas(key); s_=sb(key,name,idx); B=rel(s_,box)
        if kind=='tex': C.erase_tex(rel(s_,(0,0,s_[2],s_[3])),[B],src=rel(s_,src) if src else None)
        else: C.erase(B,kind)
        C.text((B[0]+pad,B[1]+pad,B[2]-pad,B[3]-pad),txt,fspec,color,size,'center','center',spacing=0.05)
def buttons():
    T='sharedassets3.assets:2'
    button(T,'UpdateLaterButton',(8,10,131,66),'나중에',24)
    s_=sb(T,'OpenSiteButton'); C=canvas(T); C.erase(rel(s_,(25,48,186,72)),'dark')
    C.text(rel(s_,(30,50,181,74)),'공식 사이트로',GOTHIC,BLACK,18,'center','center')
    M='sharedassets2.assets:5'
    button(M,'以後表示するボタン',(6,8,114,70),'닫기',30)
    button(M,'以後表示しないボタン',(6,4,201,74),'닫기\n다시 보지 않기',24)
    button(M,'戻るボタン',(8,10,142,58),'돌아가기',24)
    button(M,'戻るボタンHover',(8,10,142,58),'돌아가기',24,'tex')
    for n,t in [('タイトルに戻るボタン','타이틀로'),('ウィンドウ非表示ボタン','창 숨기기')]:
        button(M,n,(62,10,228,58),t,24,'contrast',(70,70,70,255),pad=0)
        button(M,n+'Hover',(62,10,228,58),t,24,'tex',(70,70,70,255),pad=0,src=(60,0,234,68))
    L='sharedassets2.assets:4'
    button(L,'戻るボタン',(8,10,142,58),'돌아가기',24)
    button(L,'戻るボタンHover',(8,10,142,58),'돌아가기',24,'tex')
    S='resources.assets:8'
    button(S,'CancelButton',(8,10,142,58),'돌아가기',24)
    button(S,'CancelButtonHover',(8,10,142,58),'돌아가기',24,'tex')
    K='resources.assets:2'
    button(K,'DefaultButton',(8,10,180,58),'기본값',26,'white',(255,255,255,255))
    button(K,'DefaultButtonHover',(8,10,180,58),'기본값',26,'white',(255,255,255,255))
    button(K,'SaveButton',(8,10,180,58),'저장 후 돌아가기',22)
    button(K,'SaveButtonHover',(8,10,180,58),'저장 후 돌아가기',22,'tex')

# ---------- 설정 창 ----------
def config():
    K='resources.assets:2'; C=canvas(K); s_=sb(K,'Window'); NV=(32,44,112,255)
    for box,t,f,sz,al in [((93,368,155,400),'일반',GOTHIC,26,'left'),((200,370,252,400),'글자',SANS_R,21,'left'),
            ((298,400,338,422),'느림',GOTHIC,14,'center'),((660,400,700,422),'빠름',GOTHIC,14,'center'),
            ((93,468,185,502),'오토',GOTHIC,26,'left'),((200,472,252,502),'글자',SANS_R,21,'left'),
            ((298,505,338,527),'느림',GOTHIC,14,'center'),((660,505,700,527),'빠름',GOTHIC,14,'center'),
            ((200,528,296,562),'대기',SANS_R,21,'left'),((93,616,215,652),'스킵',GOTHIC,26,'left'),
            ((235,664,330,696),'읽은 것만',SANS_R,21,'center'),((460,664,512,696),'전부',SANS_R,21,'center')]:
        B=rel(s_,box); C.erase(B,'navy'); C.text((B[0]+2,B[1]+1,B[2]-2,B[3]-1),t,f,NV,sz,al,'center')

# ---------- 키 조작 목록 ----------
def keys():
    M='sharedassets2.assets:5'; C=canvas(M); s_=sb(M,'KeyAssign'); KC=(25,25,25,255)
    B=rel(s_,(240,8,410,44)); C.erase(B,'dark'); C.text(B,'키 조작 목록',GOTHIC,KC,20,'center','center')
    for box,t in [((88,74,236,104),'메뉴 열기'),((80,128,150,158),'세이브'),((281,128,350,158),'로드'),((478,128,525,158),'로그'),
                  ((84,183,150,212),'오토'),((280,183,365,214),'스킵'),((480,183,585,214),'설정'),((138,238,405,268),'텍스트 창 숨기기')]:
        B=rel(s_,box); C.erase(B,'dark'); C.text((B[0]+2,B[1]+2,B[2]+30,B[3]-2),t,SANS_R,KC,18,'left','center')

# ---------- 조작 안내창 ----------
def guide():
    D='sharedassets2.assets:2'; C=canvas(D); s_=sb(D,'2点タップ説明ウィンドウ')
    C.erase(rel(s_,(10,8,425,92)),'dark')
    C.text(rel(s_,(20,10,415,46)),'조작 안내',GOTHIC,(15,15,15,255),26,'center','center')
    C.text(rel(s_,(16,56,419,90)),'두 손가락으로 탭하면 메뉴가 표시됩니다',SANS_R,(20,20,20,255),22,'center','center')

if __name__=='__main__':
    title(); cards(); buttons(); config(); keys(); guide(); save_all(); print('ok')
