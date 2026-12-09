# UI 그림(스프라이트 아틀라스·자막 그림) 속 일본어 글자를 지우고 한글을 그려 넣음
# 결과: img_ko/atlas/<assets파일>_<path_id>.png  /  img_ko/<텍스처이름>.png
import cv2, numpy as np, json, os, sys
from PIL import Image, ImageDraw, ImageFont
from config import W
import imgsrc
from fill import patch_fill
os.makedirs(f'{W}/img_ko/atlas',exist_ok=True)
# 글꼴: 윈도우 기본 Noto Sans/Serif KR(가변 글꼴, 굵기 지정) + 저장소의 고운바탕
WF='C:/Windows/Fonts'
GOTHIC=(f'{WF}/NotoSansKR-VF.ttf',700)
GOTHIC_R=(f'{WF}/NotoSansKR-VF.ttf',500)
SANS_R=(f'{WF}/NotoSansKR-VF.ttf',400)
SANS_M=(f'{WF}/NotoSansKR-VF.ttf',500)
SERIF=SERIF_KR=(f'{WF}/NotoSerifKR-VF.ttf',400)
MINCHO=f'{W}/fonts/GowunBatang-Regular.ttf'
MINCHO_B=f'{W}/fonts/GowunBatang-Bold.ttf'

_FC={}
def font(spec,size):
    if (spec,size) not in _FC:
        if isinstance(spec,tuple):
            f=ImageFont.truetype(spec[0],size); f.set_variation_by_axes([spec[1]])
        else: f=ImageFont.truetype(spec,size)
        _FC[spec,size]=f
    return _FC[spec,size]

class _Atlases(dict):
    """R['resources.assets:4'] → {'file': 원본 PIL, 'h':..., 'sprites':[...]} (본편)"""
    def __init__(s,g): super().__init__(); s.g=g
    def __missing__(s,k):
        a=dict(imgsrc.rects(s.g)[k]); a['file']=imgsrc.tex(s.g,k); s[k]=a; return a
R=_Atlases('main')

def text_mask(rgb,box,kind):
    x0,y0,x1,y1=box; c=rgb[y0:y1,x0:x1].astype(np.int16)
    lum=c.mean(2); r,g,b=c[...,0],c[...,1],c[...,2]
    if kind=='white': m=lum>190
    elif kind=='dark': m=(lum<95)|((b-r>18)&(lum<225))
    elif kind=='navy': m=(b-r>30)&(lum<175)
    elif kind=='contrast':
        L=cv2.cvtColor(np.ascontiguousarray(rgb),cv2.COLOR_RGB2GRAY)
        bg=cv2.medianBlur(L,31)[y0:y1,x0:x1].astype(np.int16); m=lum<bg-28
    elif kind=='grunge': m=(lum<70)|((b-r>10)&(lum<235))
    else: raise ValueError(kind)
    k={'grunge':5,'navy':3}.get(kind,7)
    m=cv2.dilate(m.astype(np.uint8)*255,np.ones((k,k),np.uint8))
    full=np.zeros(rgb.shape[:2],np.uint8); full[y0:y1,x0:x1]=m; return full

def fit(draw,txt,fpath,box,maxsize,spacing=0.15):
    x0,y0,x1,y1=box
    for s in range(maxsize,6,-1):
        f=font(fpath,s); b=draw.multiline_textbbox((0,0),txt,font=f,spacing=int(s*spacing))
        if b[2]-b[0]<=x1-x0 and b[3]-b[1]<=y1-y0: return f,b
    return f,b

class Canvas:
    def __init__(s,img): s.im=img.convert('RGBA'); s.H=s.im.size[1]
    def erase(s,box,kind):
        a=np.asarray(s.im).copy(); rgb=np.ascontiguousarray(a[...,:3]); m=text_mask(rgb,box,kind)
        if kind in ('dark','white','contrast'):
            # 매끈한 그라데이션 바탕: 줄마다 글자 아닌 픽셀의 중앙값으로 채움
            x0,y0,x1,y1=box; mm=cv2.dilate(m,np.ones((3,3),np.uint8))
            cols={}
            for yy in range(y0,y1):
                keep=mm[yy,x0:x1]==0
                if keep.sum()>8: cols[yy]=np.median(rgb[yy,x0:x1][keep],axis=0)
            ys=sorted(cols)
            if ys:
                for yy in range(y0,y1):
                    if yy in cols: c=cols[yy]
                    else:
                        lo=[v for v in ys if v<yy]; hi=[v for v in ys if v>yy]
                        if lo and hi: t=(yy-lo[-1])/(hi[0]-lo[-1]); c=cols[lo[-1]]*(1-t)+cols[hi[0]]*t
                        else: c=cols[(lo or hi)[-1 if lo else 0]]
                    sel=m[yy,x0:x1]>0; rgb[yy,x0:x1][sel]=c
            a[...,:3]=rgb
        else:
            a[...,:3]=cv2.inpaint(rgb,m,4,cv2.INPAINT_TELEA)
        x0,y0,x1,y1=box
        if (a[y0:y1,x0:x1,3]<250).any():   # 반투명 바탕(사이드 설정창 등): 글자 자리의 불투명도도 주변 값으로
            a[...,3]=cv2.inpaint(np.ascontiguousarray(a[...,3]),m,4,cv2.INPAINT_TELEA)
        s.im=Image.fromarray(a)
    def erase_tex(s,area,boxes,kind='grunge',src=None):
        """거친 질감 바탕: area(스프라이트 x0,y0,x1,y1) 안에서 boxes 의 글자를 지우고 같은 그림의 무늬로 채움"""
        a=np.asarray(s.im).copy(); X0,Y0,X1,Y1=area
        rgb=np.ascontiguousarray(a[Y0:Y1,X0:X1,:3]); A=a[Y0:Y1,X0:X1,3]
        m=np.zeros(rgb.shape[:2],np.uint8)
        for b in boxes:
            bb=(b[0]-X0,b[1]-Y0,b[2]-X0,b[3]-Y0); m|=text_mask(rgb,bb,kind)
        c=rgb.astype(np.int16)
        colorful=((c[...,2]-c[...,0]>10)|(c.max(2)-c.min(2)>25)).astype(np.uint8)
        colorful=cv2.dilate(colorful,np.ones((7,7),np.uint8))
        valid=cv2.erode((A>250).astype(np.uint8),np.ones((9,9),np.uint8))&(1-colorful)&(m==0)
        if src:   # 무늬를 가져올 곳 제한 (아이콘 등 제외)
            lim=np.zeros_like(valid); lim[src[1]-Y0:src[3]-Y0,src[0]-X0:src[2]-X0]=1; valid&=lim
        a[Y0:Y1,X0:X1,:3]=patch_fill(rgb,m,valid)
        s.im=Image.fromarray(a)
    def text(s,box,txt,fpath,color,maxsize,align='left',valign='top',spacing=0.15):
        d=ImageDraw.Draw(s.im); f,b=fit(d,txt,fpath,box,maxsize,spacing)
        x0,y0,x1,y1=box; w,h=b[2]-b[0],b[3]-b[1]
        x={'left':x0,'center':(x0+x1-w)/2,'right':x1-w}[align]-b[0]
        y={'top':y0,'center':(y0+y1-h)/2}[valign]-b[1]
        d.multiline_text((x,y),txt,font=f,fill=color,spacing=int(f.size*spacing),align=align)

def sprite_box(atl,name,idx=0):
    ss=[s for s in atl['sprites'] if s[0]==name]; n,x,y,w,h=ss[idx]
    return x,atl['h']-y-h,w,h   # PIL 좌표(왼쪽 위)

def rel(sb,box): X,Y,_,_=sb; return (X+box[0],Y+box[1],X+box[2],Y+box[3])

# ---------- 번역 표 ----------
CH={0:('제1화','아이를 봤다'),1:('제2화','곧 못 오게 돼'),2:('제3화','필드워크\n(1/3)'),3:('제4화','폐병원 2층')}
FINAL=('최종화','종착역에\n닿을 때까지')
BLACK=(25,25,25,255); NAVY=(28,30,140,255)

def atlas_main_ui():
    key='resources.assets:4'; atl=R[key]; C=Canvas(atl['file'])
    def card(name,head,sub,idx=0):
        sb=sprite_box(atl,name,idx)
        boxes=[rel(sb,(11,8,178,44)),rel(sb,(11,44,178,124)),rel(sb,(11,124,108,150))]
        if 'over' in name: C.erase_tex(rel(sb,(0,0,sb[2],sb[3])),boxes)
        else:
            for b in boxes: C.erase(b,'dark')
        C.text(rel(sb,(12,10,120,40)),head,GOTHIC,BLACK,24)
        C.text(rel(sb,(12,52,176,120)),sub,MINCHO_B,NAVY,26,spacing=0.25)
    for i,(h,sub) in CH.items():
        for pre in ['ChapterButton_','ChapterButtonHover_','ChapterButtonFinished_','ChapterButtonHoverFinished_']:
            card(f'{pre}{i}',h,sub)
    for n in ['最終話ボタン','最終話ボタン_hover','最終話ボタン_checked','最終話ボタン_checked_hover']:
        card(n,*FINAL)
    # 아이콘 달린 234x68 버튼
    for n,t in [('タイトルに戻るボタン','타이틀로'),('タイトルに戻るボタンHover','타이틀로'),
                ('ウィンドウ非表示ボタン','창 숨기기'),('ウィンドウ非表示ボタンHover','창 숨기기')]:
        sb=sprite_box(atl,n)
        if 'Hover' in n: C.erase_tex(rel(sb,(0,0,sb[2],sb[3])),[rel(sb,(62,10,228,58))],src=rel(sb,(60,0,sb[2],sb[3])))
        else: C.erase(rel(sb,(56,10,228,58)),'contrast')
        C.text(rel(sb,(62,14,224,54)),t,GOTHIC,(70,70,70,255),24,'center','center')
    # 글자만 있는 버튼
    for n,t,box,ms in [('戻るボタン','돌아가기',(8,10,142,58),24),('戻るボタンHover','돌아가기',(8,10,142,58),24),
                        ('CancelButton','돌아가기',(8,10,142,58),24),('CancelButtonHover','돌아가기',(8,10,142,58),24),
                        ('SaveButton','저장 후 돌아가기',(8,10,180,58),22),('SaveButtonHover','저장 후 돌아가기',(8,10,180,58),22),
                        ('以後表示するボタン','닫기',(6,8,114,70),30),('UpdateLaterButton','나중에',(8,10,131,66),24)]:
        for idx in range(sum(1 for s in atl['sprites'] if s[0]==n)):
            sb=sprite_box(atl,n,idx); C.erase(rel(sb,box),'dark')
            C.text(rel(sb,(box[0]+4,box[1]+4,box[2]-4,box[3]-4)),t,GOTHIC,BLACK,ms,'center','center')
    sb=sprite_box(atl,'以後表示しないボタン'); C.erase(rel(sb,(6,4,201,74)),'dark')
    C.text(rel(sb,(10,8,197,70)),'닫기\n다시 보지 않기',GOTHIC,BLACK,24,'center','center',spacing=0.05)
    sb=sprite_box(atl,'OpenSiteButton'); C.erase(rel(sb,(25,48,186,72)),'dark')
    C.text(rel(sb,(30,50,181,74)),'공식 사이트로',GOTHIC,BLACK,18,'center','center')
    for n in ['DefaultButton','DefaultButtonHover']:
        sb=sprite_box(atl,n); C.erase(rel(sb,(8,10,180,58)),'white')
        C.text(rel(sb,(12,14,176,54)),'기본값',GOTHIC,(255,255,255,255),26,'center','center')
    C.im.save(f'{W}/img_ko/atlas/resources.assets_4.png')
    return C

if __name__=='__main__':
    atlas_main_ui(); print('ok')

# ---------- 대화 상자(리셋 확인·조작 안내) ----------
def atlas_dialogs():
    atl=R['resources.assets:5']; C=Canvas(atl['file'])
    sb=sprite_box(atl,'Reset確認ウィンドウ'); C.erase(rel(sb,(10,10,425,135)),'dark')
    C.text(rel(sb,(18,14,417,132)),'읽은 기록을 초기화하고\n처음부터 게임을 플레이할까요?\n(세이브 데이터와 도전 과제는 지워지지 않습니다)',SANS_R,(20,20,20,255),20,'center','center',spacing=0.55)
    sb=sprite_box(atl,'2点タップ説明ウィンドウ'); C.erase(rel(sb,(10,8,425,92)),'dark')
    C.text(rel(sb,(20,10,415,46)),'조작 안내',GOTHIC,(15,15,15,255),26,'center','center')
    C.text(rel(sb,(16,56,419,90)),'두 손가락으로 탭하면 메뉴가 표시됩니다',SANS_R,(20,20,20,255),22,'center','center')
    C.im.save(f'{W}/img_ko/atlas/resources.assets_5.png')

# ---------- 키 조작 목록 (메뉴 배경) ----------
def atlas_keys():
    atl=R['sharedassets2.assets:2']; C=Canvas(atl['file'])
    K=(25,25,25,255)
    C.erase((845,705,963,731),'dark'); C.text((845,706,963,730),'키 조작 목록',GOTHIC,K,19,'center','center')
    for box,t,al in [((769,765,900,791),'메뉴 열기','left'),((764,819,826,845),'세이브','left'),((927,819,990,845),'로드','left'),
                     ((766,873,812,900),'로그','left'),((766,929,830,955),'오토','left'),((930,929,1010,957),'스킵','left'),
                     ((766,983,862,1011),'설정','left'),((815,1037,1056,1065),'텍스트 창 숨기기','left')]:
        C.erase(box,'dark'); C.text((box[0]+2,box[1]+2,box[2]+30,box[3]-2),t,SANS_R,K,18,al,'center')
    C.im.save(f'{W}/img_ko/atlas/sharedassets2.assets_2.png')

# ---------- 환경 설정 창 ----------
def atlas_config():
    atl=R['resources.assets:2']; C=Canvas(atl['file'])
    NV=(32,44,112,255)
    items=[((247,975,313,1008),'일반',GOTHIC,26,'left'),((398,977,453,1005),'글자',SANS_R,21,'right'),
           ((455,1005,495,1027),'느림',GOTHIC,14,'center'),((817,1005,858,1027),'빠름',GOTHIC,14,'center'),
           ((247,1075,341,1108),'오토',GOTHIC,26,'left'),((398,1077,453,1105),'글자',SANS_R,21,'right'),
           ((455,1109,495,1133),'느림',GOTHIC,14,'center'),((817,1109,858,1133),'빠름',GOTHIC,14,'center'),
           ((356,1137,453,1165),'대기',SANS_R,21,'right'),((247,1225,371,1258),'스킵',GOTHIC,26,'left'),
           ((390,1269,488,1299),'읽은 것만',SANS_R,21,'center'),((616,1269,669,1299),'전부',SANS_R,21,'center')]
    for box,t,f,sz,al in items:
        C.erase(box,'navy')
        C.text((box[0]+2,box[1]+1,box[2]-2,box[3]-1),t,f,NV,sz,al,'center')
    C.im.save(f'{W}/img_ko/atlas/resources.assets_2.png')

# ---------- 마지막 장 부제 그림 ----------
SUBS={'final_subtitle_01':[((320,193,1003,247),'1. 필드워크(2/3)'),((505,372,825,417),'대학 1학년　늦여름')],
      'final_subtitle_02':[((335,308,935,363),'2. 오픈 캠퍼스'),((483,573,800,618),'대학 2학년　초가을')],
      'final_subtitle_03':[((452,472,828,525),'3. 긴 밤의 이야기'),((502,650,775,692),'대학 3학년　겨울')],
      'final_subtitle_04':[((175,65,862,121),'4. 필드워크(3/3)'),((365,245,682,290),'대학 5학년　3월')]}
def subtitles():
    for name,parts in SUBS.items():
        rgb=np.asarray(imgsrc.tex('main',imgsrc.by_name('main',name)[0]).convert('RGB')).copy()
        L=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.int16); bg=cv2.medianBlur(L.astype(np.uint8),31).astype(np.int16)
        S=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)[...,1].astype(np.int16)
        mask=np.zeros(L.shape,np.uint8)
        for (x0,y0,x1,y1),_ in parts:
            P=6; m=((L-bg)>22)&(L>185)&(S<70)
            mask[y0-P:y1+P,x0-P:x1+P]|=(m[y0-P:y1+P,x0-P:x1+P]*255).astype(np.uint8)
        mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
        clean=cv2.inpaint(rgb,mask,5,cv2.INPAINT_TELEA)
        im=Image.fromarray(clean).convert('RGBA')
        for (x0,y0,x1,y1),txt in parts:
            d=ImageDraw.Draw(im); h=y1-y0; w=x1-x0
            for sz in range(int(h*1.4),8,-1):
                f=font(SERIF_KR,sz); b=d.textbbox((0,0),txt,font=f)
                if b[3]-b[1]<=h and b[2]-b[0]<=w*1.02: break
            bw,bh=b[2]-b[0],b[3]-b[1]
            tr=min(max(0,(w-bw)/max(1,len(txt)-1)),sz*0.12)
            total=bw+tr*(len(txt)-1); x=(x0+x1-total)/2-b[0]; y=(y0+y1-bh)/2-b[1]
            sh=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh); dt=ImageDraw.Draw(im)
            fg=Image.new('RGBA',im.size,(0,0,0,0)); df=ImageDraw.Draw(fg)
            for ch in txt:
                ds.text((x+1,y+1),ch,font=f,fill=(0,0,0,80)); df.text((x,y),ch,font=f,fill=(255,255,255,255))
                x+=f.getlength(ch)+tr
            im=Image.alpha_composite(Image.alpha_composite(im,sh),fg)
        im.convert('RGB').save(f'{W}/img_ko/{name}.png')

if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='all':
    atlas_dialogs(); atlas_keys(); atlas_config(); subtitles(); print('all ok')
