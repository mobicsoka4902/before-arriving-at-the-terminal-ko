"""질감 있는 바탕(거친 얼룩 무늬)에서 글자를 지울 때 쓰는 예시 기반 채우기"""
import cv2, numpy as np
def patch_fill(rgb, hole, valid=None, p=4, band=40, seed=0):
    """예시 기반 채우기(Criminisi 단순판): 구멍 가장자리부터, 둘레가 가장 많이 알려진 패치를 골라
    같은 그림 안에서 가장 닮은 패치(세로 ±band 줄 안)를 찾아 구멍 픽셀만 복사. 질감(얼룩 무늬)이 흐려지지 않음."""
    img=rgb.astype(np.float32).copy(); H,W=hole.shape
    hole=(hole>0).astype(np.uint8)
    if valid is None: valid=np.ones_like(hole)
    src_ok=((valid>0)&(hole==0)).astype(np.uint8)
    k=2*p+1
    # 출처 패치 중심 후보: 패치 전체가 src_ok 인 곳
    full=cv2.erode(src_ok,np.ones((k,k),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0)
    conf=(1-hole).astype(np.float32)
    pad=lambda a,v=0: cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT,value=v)
    while hole.any():
        known=(1-hole)
        front=hole&cv2.dilate(known.astype(np.uint8),np.ones((3,3),np.uint8))
        ys,xs=np.nonzero(front)
        if len(ys)==0: break
        C=cv2.boxFilter(conf*known,-1,(k,k),normalize=True,borderType=cv2.BORDER_CONSTANT)
        i=np.argmax(C[ys,xs]); y,x=ys[i],xs[i]
        y0,x0=max(0,y-p),max(0,x-p); y1,x1=min(H,y+p+1),min(W,x+p+1)
        tpl=img[y0:y1,x0:x1]; tm=np.repeat(known[y0:y1,x0:x1,None],3,2).astype(np.float32)
        th,tw=tpl.shape[:2]
        sy0=max(0,y0-band); sy1=min(H,y1+band)
        S=img[sy0:sy1]
        res=cv2.matchTemplate(S,tpl,cv2.TM_SQDIFF,mask=tm)
        # 후보 위치: 출처 패치가 통째로 알려진 곳
        oy=y-y0; ox=x-x0
        cen=full[sy0+oy:sy0+oy+res.shape[0], ox:ox+res.shape[1]]
        okc=cen[:res.shape[0],:res.shape[1]]>0
        if not okc.any():
            okc=src_ok[sy0+oy:sy0+oy+res.shape[0], ox:ox+res.shape[1]]>0
        r=np.where(okc,res,np.inf)
        # 비슷한 후보 중 무작위(반복 무늬 방지)
        best=np.min(r); cand=np.argwhere(r<=best*1.05+1e-3)
        cy,cx=cand[np.random.default_rng(seed+int(y*W+x)).integers(len(cand))]
        src=img[sy0+cy:sy0+cy+th, cx:cx+tw]
        hm=hole[y0:y1,x0:x1]>0
        img[y0:y1,x0:x1][hm]=src[hm]
        conf[y0:y1,x0:x1][hm]=C[y,x]
        hole[y0:y1,x0:x1][hm]=0
    return img.clip(0,255).astype(np.uint8)
