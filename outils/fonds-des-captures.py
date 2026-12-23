import cv2,json,numpy as np
S='/private/tmp/claude-501/s/634620104074/scratchpad/site/';L='public/lancement/'
v=cv2.VideoCapture(S+'dark.mp4');v.set(1,75);F=v.read()[1]
for n,bl in json.load(open('src/data/scenes.json')).items():
    i=cv2.imread(L+n+'.webp');h,w=i.shape[:2];k=w/430;dark=n[:6] in('burger','caesar');o=i.copy();P=lambda *a:tuple(int(x*k) for x in a)
    if dark:
        H,x=(1100,53) if n=='caesar-en' else (1048,37);s=H/1680
        r=cv2.resize(F,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)[1:,x:x+w].astype(float);H=min(len(r),h)
        m=np.zeros((h,w),bool);m[int(130):int(360*k),:130]=1;m[int(270):int(360*k),470:]=1;m[int(40):int(60*k)]=1;m[int(625*k if H<1090 else 660*k):H-60]=1
        out=np.zeros((h,w,3))
        for ch in range(3):
            ys,xs=np.where(m[:H]);X=r[ys,xs,ch];Y=i[ys,xs,ch].astype(float);t=ys/H
            M=np.stack([X,X*t,np.ones_like(X),t,t*t],1);co=np.linalg.lstsq(M,Y,rcond=None)[0]
            yy=(np.arange(H)/H)[:,None];out[:H,:,ch]=r[:H,:,ch]*(co[0]+co[1]*yy)+co[2]+co[3]*yy+co[4]*yy*yy
        out[H:]=out[H-(h-H):H][::-1];out=np.clip(out,0,255)
        d=np.abs(out[:H]-i[:H])[m[:H]].mean();print(n,'écart moyen',round(d,1))
        a=np.zeros((h,w),np.float32);a[int(362*k):]=1;a[int(330*k):int(362*k),int(170*k):int(260*k)]=1
        cx,cy=P(215,223);disk=np.zeros((h,w),np.uint8);cv2.circle(disk,(cx,cy),int(111*k),255,-1);a[disk>0]=0
        a=cv2.GaussianBlur(a,(0,0),2)[...,None];o=(i*(1-a)+out*a).astype(np.uint8)
        b=np.zeros((h,w),np.uint8);cv2.circle(b,P(212,321),int(29*k),255,-1)
        ins=cv2.GaussianBlur(cv2.inpaint(o,cv2.bitwise_and(b,disk),4,cv2.INPAINT_TELEA),(0,0),3);z=(cv2.bitwise_and(b,disk)>0);o[z]=ins[z]
        z=(b>0)&(disk==0);o[z]=out[z].astype(np.uint8)
        cv2.ellipse(o,(cx,cy),(int(107.5*k),)*2,0,70,112,(106,77,255),int(5*k),cv2.LINE_AA)
    else:
        ref=i[int(120*k),2].astype(float) if not n.startswith('chick') else None
        if n.startswith('chick'):
            y0=int(404*k);l=cv2.GaussianBlur(i[:,1:4].mean(1,keepdims=True).astype(np.float32),(1,0+61),0);R=cv2.GaussianBlur(i[:,-4:-1].mean(1,keepdims=True).astype(np.float32),(1,61),0)
            t=np.linspace(0,1,w)[None,:,None];row=l*(1-t)+R*t
            cen=i[int(405*k),:].astype(float);fade=np.exp(-((np.arange(h)-y0)/(40*k)))[:,None,None]
            g=row+(cv2.GaussianBlur(cen[None],(0,0),8)-row[y0:y0+1])*np.clip(fade,0,1);o[y0:]=np.clip(g[y0:],0,255)
            b=np.zeros((h,w),np.uint8);cv2.circle(b,P(215,372),int(34*k),255,-1);b[y0:]=0
            o[b>0]=cv2.GaussianBlur(cv2.inpaint(o,b,5,cv2.INPAINT_TELEA),(0,0),3)[b>0]
            cv2.ellipse(o,P(215,248),(int(123.5*k),)*2,0,70,110,(152,233,120),int(9*k),cv2.LINE_AA)
        else:
            y0={'ventre':126,'menu-e':388,'resto-':166}[n[:6]]
            if n.startswith('resto'):
                o[int(166*k):int(326*k)]=ref;o[int(800*k):]=ref;c=i[int(345*k),int(100*k)];o[int(352*k):int(756*k),int(36*k):int(400*k)]=c
            else:o[int(y0*k):]=ref
    cv2.imwrite(L+n+'-fond.webp',o,[cv2.IMWRITE_WEBP_QUALITY,78])
fs=[cv2.resize(cv2.imread(L+n+'-fond.webp')[:1300],(300,650)) for n in ['burger-en','caesar-en','chickenrice-en','ventre-en','resto-fr','menu-en']]
cv2.imwrite('../fonds.png',np.hstack(fs))
