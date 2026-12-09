# 엔딩 크레딧 그림: 역할 이름·안내 문장만 한국어로 (사람 이름·곡명·참고문헌·로고는 원문 그대로)
# 본편: endcredit_v09_* (흰 바탕, 흰 글자 + 회색 그림자) → img_ko/<이름>.png
# 사이드: endcredit_ss_* (배경 아틀라스 안, 검은 바탕, 흰 글자 + 빛 번짐) → img_ko/side/atlas/<assets>_<id>.png
# 사용: python tools/credits.py
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from config import W
import imgsrc
from ui import font, WF
from fill import patch_fill

LIGHT=(f'{WF}/NotoSansKR-VF.ttf',350)
REG=(f'{WF}/NotoSansKR-VF.ttf',400)
BOLD=(f'{WF}/NotoSansKR-VF.ttf',700)

def lum(a): return a[...,:3].astype(np.int16).mean(2)

def glyph_info(a,box,mode,pad=22):
    """box 안 원래 글자의 지울 자리(mask)와 글자 테두리(bbox)"""
    x0,y0,x1,y1=box; L=lum(a); H,Wd=L.shape
    m=np.zeros((H,Wd),np.uint8); sub=L[y0:y1,x0:x1]
    if mode=='W':      # 흰 바탕: 그림자(어두운 곳)를 덩어리로 묶으면 글자 자리
        s=(sub<246).astype(np.uint8)
        s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
        ys,xs=np.nonzero(s); bb=(x0+xs.min()+9,y0+ys.min()+9,x0+xs.max()-9,y0+ys.max()-13)
        m[y0:y1,x0:x1]=cv2.dilate(s,np.ones((5,5),np.uint8))
    elif mode=='B':    # 검은 바탕: 밝은 획 + 번짐
        g=(sub>190).astype(np.uint8); ys,xs=np.nonzero(g)
        bb=(x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max())
        # 번짐은 상자 밖으로도 퍼져 있음: 이 글자 획에 더 가까운 픽셀만 지움 (옆 글자 번짐은 남김)
        t=np.zeros((H,Wd),np.uint8); t[y0:y1,x0:x1]=g
        o=((L>190)&(t==0)).astype(np.uint8)
        dt=cv2.distanceTransform(1-t,cv2.DIST_L2,5); do=cv2.distanceTransform(1-o,cv2.DIST_L2,5)
        m=((dt<=pad)&(dt<do)).astype(np.uint8)
        x0=max(0,x0-pad); y0=max(0,y0-pad); x1+=pad; y1+=pad
    else:              # 사진 위('P'): 흰 획만
        c=a[y0:y1,x0:x1,:3].astype(np.int16); sat=c.max(2)-c.min(2)
        g=((sub>215)&(sat<45)).astype(np.uint8); ys,xs=np.nonzero(g)
        bb=(x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max())
        m[y0:y1,x0:x1]=cv2.dilate(g,np.ones((5,5),np.uint8))
    m[:y0]=0; m[y1:]=0; m[:,:x0]=0; m[:,x1:]=0
    return m,bb

def erase(a,m,mode,area=None,gc=None):
    rgb=np.ascontiguousarray(a[...,:3])
    if mode=='P':
        X0,Y0,X1,Y1=area; sub=rgb[Y0:Y1,X0:X1]; mm=m[Y0:Y1,X0:X1]
        valid=(1-cv2.dilate(mm,np.ones((3,3),np.uint8)))
        rgb[Y0:Y1,X0:X1]=patch_fill(sub,mm,valid,p=3,band=30)
    elif mode=='B':    # 검은 바탕: 지울 자리를 바탕색으로 부드럽게 덮음 (옆 글자 번짐은 그대로)
        ys,xs=np.nonzero(m); Y0,Y1,X0,X1=max(0,ys.min()-40),ys.max()+40,max(0,xs.min()-40),xs.max()+40
        reg=rgb[Y0:Y1,X0:X1].reshape(-1,3).astype(np.float32); L_=reg.mean(1); bg=reg[L_<=np.percentile(L_,10)].mean(0)
        soft=np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),3)*1.6,0,1)[...,None]
        new=rgb*(1-soft)+bg*soft
        # 지운 자리에 걸친 옆 글자 번짐은 다시 만들어 채움
        o=(lum(np.dstack([new,new[...,:1]]))>190).astype(np.float32)
        G=cv2.GaussianBlur(cv2.dilate(o,np.ones((3,3),np.uint8)),(0,0),5.5); al=np.clip(G*1.7,0,0.62)[...,None]
        c=np.array(gc if gc is not None else (250,250,250),np.float32)
        syn=bg*(1-al)+c*al
        rgb=np.where(soft>0,np.maximum(new,syn*(soft>0)),new).astype(np.uint8)
    else:
        rgb=cv2.inpaint(rgb,m*255,5,cv2.INPAINT_TELEA)
    a[...,:3]=rgb

def runs_bbox(d,runs,size):
    x=0; top=1e9; bot=-1e9
    for t,fs in runs:
        f=font(fs,size); b=d.textbbox((x,0),t,font=f); top=min(top,b[1]); bot=max(bot,b[3]); x+=f.getlength(t)
    return x,top,bot

def draw(a,bb,runs,mode,align='center',scale=1.0,glow=None,maxw=None,fitw=False):
    """bb(원래 글자 테두리)에 맞춰 runs=[(글자,글꼴)...]를 그림. 글자 크기는 '한' 높이를 원래 글자 높이에 맞춤"""
    H,Wd=a.shape[:2]; im=Image.new('L',(Wd,H),0); d=ImageDraw.Draw(im)
    h=(bb[3]-bb[1]+1)*scale
    size=8
    for s in range(8,120):
        b=d.textbbox((0,0),'한',font=font(runs[0][1],s))
        if b[3]-b[1]>h: break
        size=s
    if maxw:
        while size>8 and runs_bbox(d,runs,size)[0]>maxw: size-=1
    w,top,bot=runs_bbox(d,runs,size)
    track=0
    if fitw:   # 글자 사이를 벌려 원래 줄 너비에 맞춤 (원래 그림자가 새 글자 그림자에 덮이게)
        n=sum(len(t) for t,_ in runs)-1; track=min(size*0.18,max(0,((bb[2]-bb[0])-w)/max(1,n))); w+=track*n
    cx=(bb[0]+bb[2])/2; cy=(bb[1]+bb[3])/2
    x={'center':cx-w/2,'left':bb[0],'right':bb[2]-w}[align]
    y=cy-(top+bot)/2
    for t,fs in runs:
        f=font(fs,size)
        if track:
            for ch in t: d.text((x,y),ch,font=f,fill=255); x+=f.getlength(ch)+track
        else: d.text((x,y),t,font=f,fill=255); x+=f.getlength(t)
    M=np.asarray(im).astype(np.float32)/255
    out=a[...,:3].astype(np.float32)
    if mode=='W' or mode=='P':
        sh=np.roll(np.roll(M,3,0),1,1)
        G=cv2.GaussianBlur(sh,(0,0),4.5); al=np.clip(G*2.0,0,0.6)[...,None]
        out=out*(1-al)
    else:
        c=np.array(glow,np.float32)
        G=cv2.GaussianBlur(cv2.dilate(M,np.ones((3,3),np.uint8)),(0,0),5.5); al=np.clip(G*1.7,0,0.62)[...,None]
        out=out*(1-al)+c*al
    out=out*(1-M[...,None])+252*M[...,None]
    a[...,:3]=out.clip(0,255).astype(np.uint8)

def glow_color(a,m,bb):
    """원래 빛 번짐 색: 글자 바로 바깥 픽셀의 평균 색을 밝기 255로 맞춤"""
    x0,y0,x1,y1=bb; L=lum(a)
    ring=np.zeros(L.shape,bool); ring[y0-6:y1+7,x0-6:x1+7]=True; ring[y0:y1+1,x0:x1+1]=False
    sel=ring&(L>30)&(L<170)
    c=a[...,:3][sel].astype(np.float32).mean(0); return tuple(c/c.max()*250)

def apply(a,items,area=None):
    # 먼저 모두 지우고(서로의 번짐이 섞이지 않게) 나중에 그림
    infos=[]
    for it in items:
        box,runs,mode=it[0],it[1],it[2]; opt=it[3] if len(it)>3 else {}
        m,bb=glyph_info(a,box,mode,opt.get('pad',22))
        gc=glow_color(a,m,bb) if mode=='B' else None
        infos.append((m,bb,runs,mode,opt,gc))
    for m,bb,runs,mode,opt,gc in infos:
        erase(a,m,mode,opt.get('area',area),gc)
        for x0,x1,y0,y1,src in opt.get('copyrow',[]):   # 사진 밖 여백의 옛 그림자: 같은 열의 다른 줄 값으로 덮음
            a[y0:y1,x0:x1]=a[src,x0:x1][None]
    for m,bb,runs,mode,opt,gc in infos:
        draw(a,bb,runs,mode,opt.get('align','center'),opt.get('scale',0.92),gc,opt.get('maxw'),opt.get('fitw',False))

R_=lambda t,f=REG:[(t,f)]
MAIN={
 'endcredit_v09_01project':[((815,305,915,352),R_('기획'),'W')],
 'endcredit_v09_02scenario':[((795,305,935,352),R_('시나리오'),'W')],
 'endcredit_v09_03photo':[((745,305,995,352),R_('배경 사진 촬영/가공'),'W')],
 'endcredit_v09_04graphic':[((724,305,1020,350),R_('캐릭터 그래픽'),'W')],
 'endcredit_v09_05program':[((785,305,945,352),R_('프로그램'),'W')],
 'endcredit_v09_06music':[((570,133,715,182),R_('악곡 제공'),'W')],
 'endcredit_v09_07music_tracklist1':[((570,133,715,182),R_('악곡 제공'),'W')],
 'endcredit_v09_08music_tracklist2':[((570,133,715,182),R_('악곡 제공'),'W'),
    ((530,455,750,490),R_('엔딩 테마',LIGHT),'P',{'area':(365,275,915,685),'scale':0.85}),
    ((500,563,780,598),[('앨범 『',REG),('Digitalism',BOLD),('』 수록',REG)],'P',{'area':(365,275,915,685)})],
 'endcredit_v09_09material':[((785,60,980,110),R_('이미지 소재 제공'),'W')],
 'endcredit_v09_10se':[((775,190,990,240),R_('효과음 소재 제공'),'W')],
 'endcredit_v09_11references':[((175,28,320,78),R_('참고문헌'),'W')],
 'endcredit_v09_12jncklg':[((832,310,890,342),R_('제작'),'P',{'area':(760,250,960,370)})],
 'endcredit_v09_13caution':[((330,135,950,178),R_('일부 실제 지명 등이 나오지만',LIGHT),'P',{'scale':0.95,'copyrow':[(300,396,95,265,300),(885,980,95,265,300)],'area':(320,40,960,260),'fitw':True}),
    ((385,193,895,232),R_('이 이야기는 픽션입니다',LIGHT),'P',{'scale':0.95,'area':(320,40,960,260),'fitw':True})],
}
SIDE={
 'endcredit_ss_01staff':[((685,175,885,225),R_('기획·시나리오',LIGHT),'B'),((695,355,865,405),R_('그래픽',LIGHT),'B'),
                         ((715,530,860,575),R_('프로그램',LIGHT),'B')],
 'endcredit_ss_02music':[((670,110,795,160),R_('악곡 제공',LIGHT),'B')]+
    [((x0,y0,x1,y1),R_('수록',BOLD),'B',{'align':'left','scale':1.3}) for x0,y0,x1,y1 in
     [(958,208,1000,238),(1083,300,1125,331),(962,427,1005,458),(968,552,1010,583)]],
 'endcredit_ss_03images':[((668,105,840,152),R_('배경 사진 촬영',LIGHT),'B',{'align':'right'}),
    ((690,235,830,272),R_('일부 이미지 제공',LIGHT),'B',{'align':'right'}),
    ((710,615,830,655),R_('효과음 제공',LIGHT),'B',{'align':'right'})]+
    [((892,y0,1000,y1),R_(t,REG),'B',{'align':'left','scale':1.2}) for y0,y1,t in
     [(266,288,'고교 교실'),(327,349,'대학 연구실'),(387,409,'버스 안'),(484,506,'아이콘'),(556,578,'텍스처'),(646,668,'전화 벨소리')]],
 'endcredit_ss_04jnclogo':[((805,285,955,330),R_('제작·저작',LIGHT),'B')],
}

def main_credits():
    for name,items in MAIN.items():
        k=imgsrc.by_name('main',name)[0]; a=np.asarray(imgsrc.tex('main',k).convert('RGBA')).copy()
        apply(a,items); Image.fromarray(a).convert('RGB').save(f'{W}/img_ko/{name}.png')

def side_credits():
    out=f'{W}/img_ko/side/atlas'; os.makedirs(out,exist_ok=True); done={}
    for name,items in SIDE.items():
        k,_=imgsrc.find_sprite('side',name)[0]
        p=f'{out}/{k.replace(":","_")}.png'
        if k not in done: done[k]=np.asarray(imgsrc.tex('side',k).convert('RGBA')).copy()
        A=done[k]; x,y,w,h=imgsrc.sprite('side',k,name)
        sub=A[y:y+h,x:x+w].copy(); apply(sub,items); A[y:y+h,x:x+w]=sub
    for k,A in done.items(): Image.fromarray(A).save(f'{out}/{k.replace(":","_")}.png')

if __name__=='__main__':
    main_credits(); side_credits(); print('ok')
