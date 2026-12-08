# 타이틀 로고 한글화: 원본 그림에서 일본어 로고 점만 지우고(inpaint), 한글 로고를 점선 스타일로 그려 넣음
# 사용: python3 tools/title.py  → img_ko/<이름>.png 생성 (build.py 가 이걸 텍스처에 넣음)
import cv2, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
W='/home/claude/baatt_ko'
SRC=f'{W}/img'; OUT=f'{W}/img_ko'; os.makedirs(OUT,exist_ok=True)
FONT=f'{W}/fonts/GowunBatang-Regular.ttf'
NAMES=['titlemenu_tiral_01hiru','titlemenu_tiral_02yoru','titlemenu_tiral_03yugata','titlemenu_tiral_04allclear']
L1,L2='비포 어라이빙 앳','더 터미널'
ENG=(238,100,970,134)  # 영어 부제 영역(건드리지 않음)

def jp_mask(rgb):
    g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.int16)
    bg=cv2.medianBlur(g.astype(np.uint8),31).astype(np.int16)
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
    m=((g-bg)>22)&(g>150)&(hsv[...,1]<90)
    reg=np.zeros_like(m)
    reg[0:106,140:1060]=True; reg[128:232,355:875]=True
    x0,y0,x1,y1=ENG; eng=np.zeros_like(m); eng[y0:y1,x0:x1]=True
    m=m&reg
    # 영어 줄 안쪽은 바깥으로 이어지는 덩어리(일본어 획·점)만 지움
    grp=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(grp,connectivity=8)
    keep=np.zeros(n,bool)
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if y<y0 or y+h>y1 or x<x0 or x+w>x1: keep[i]=True
    m=m&(~eng|keep[lab])
    m=cv2.dilate(m.astype(np.uint8)*255,np.ones((5,5),np.uint8))
    return m

def logo_layer(size=(1280,720)):
    core=Image.new('L',size,0); d=ImageDraw.Draw(core)
    f=ImageFont.truetype(FONT,96)
    for txt,cx,top,track in [(L1,598,10,22),(L2,612,138,26)]:
        ws=[d.textbbox((0,0),ch,font=f) for ch in txt]
        adv=[(48 if ch==' ' else f.getlength(ch)+track) for ch in txt]; total=sum(adv)-track
        x=cx-total/2; b=d.textbbox((0,0),txt,font=f)
        for ch,a in zip(txt,adv):
            d.text((x,top-b[1]),ch,font=f,fill=255); x+=a
    c=np.asarray(core)
    solid=(c>128).astype(np.uint8)
    dist=cv2.distanceTransform(1-solid,cv2.DIST_L2,3)
    yy,xx=np.mgrid[0:size[1],0:size[0]]
    fine=((xx%3==0)&(yy%3==0))
    dense=((xx%3!=2)&(yy%3!=2))
    halo=((dist>0)&(dist<=2)&dense)|((dist>2)&(dist<=5)&fine)
    alpha=np.maximum(c.astype(float)/255,halo*0.95)
    return alpha

_REF={}
def ref():
    # 낮 버전: 하늘이 매끈해서 inpaint 로 배경을 얻고, 거기서 로고의 불투명도(alpha)를 역산
    if not _REF:
        I=np.asarray(Image.open(f'{SRC}/{NAMES[0]}.png').convert('RGB')).astype(np.float32)
        m=jp_mask(I.astype(np.uint8))
        B=cv2.inpaint(I.astype(np.uint8),m,5,cv2.INPAINT_TELEA).astype(np.float32)
        a=((I-B)/np.maximum(255-B,8)).max(2).clip(0,1)
        a[m==0]=0; a[a<0.06]=0
        _REF.update(m=m,B=B,a=a)
    return _REF
def make(name):
    rgb=np.asarray(Image.open(f'{SRC}/{name}.png').convert('RGB')).copy()
    r=ref()
    if name==NAMES[0]:
        clean=r['B'].astype(np.uint8); m=r['m']
    elif name!='titlemenu_tiral_04allclear':
        m=jp_mask(rgb); clean=cv2.inpaint(rgb,m,5,cv2.INPAINT_TELEA)
    else:
        # 같은 로고가 같은 자리에 겹쳐 있으므로 alpha 로 되돌리고, 거의 불투명한 획 속만 inpaint
        a=r['a'][...,None]; I=rgb.astype(np.float32)
        B=((I-255*a)/np.maximum(1-a,1e-3)).clip(0,255)
        hole=((r['a']>=0.8)&(r['m']>0)).astype(np.uint8)*255
        hole=cv2.dilate(hole,np.ones((3,3),np.uint8))
        B=np.where(hole[...,None]>0,I,B).astype(np.uint8)
        clean=cv2.inpaint(B,hole,3,cv2.INPAINT_TELEA)
        # 역산 오차로 생긴 튀는 점 정리
        med=cv2.medianBlur(clean,5).astype(np.int16)
        bad=((np.abs(clean.astype(np.int16)-med).max(2)>45)&(r['m']>0)).astype(np.uint8)*255
        bad=cv2.dilate(bad,np.ones((3,3),np.uint8))
        clean=cv2.inpaint(clean,bad,3,cv2.INPAINT_TELEA); m=hole|bad
    a=logo_layer()[...,None]
    out=(clean*(1-a)+255*a).clip(0,255).astype(np.uint8)
    Image.fromarray(out).save(f'{OUT}/{name}.png')
    Image.fromarray(clean).save(f'/tmp/clean_{name}.png')
    return m.sum()//255

if __name__=='__main__':
    for n in (sys.argv[1:] or NAMES): print(n,'masked px',make(n))
