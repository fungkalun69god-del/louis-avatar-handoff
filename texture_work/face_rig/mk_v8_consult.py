import cv2, os, numpy as np
D=r"C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8"
O=r"C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8\sheets"
ref=cv2.imread(r"C:\Users\user\AvatarProject\texture_work\face_rig\nano\expr_ref\louis_signature_expressions.png")
def lab(im,t,fs=0.62,th=2):
    im=im.copy(); cv2.putText(im,t,(6,22),cv2.FONT_HERSHEY_SIMPLEX,fs,(0,0,0),th+2,cv2.LINE_AA); cv2.putText(im,t,(6,22),cv2.FONT_HERSHEY_SIMPLEX,fs,(255,255,255),th,cv2.LINE_AA); return im
# reference panel crops: 3 cols x 2 rows
xs=[2,421,840,1254]; ys=[68,420,772]
panels={}
names=["neutral","smile","laugh","surprise","pout","angry"]
k=0
for r in range(2):
    for c in range(3):
        crop=ref[ys[r]:ys[r+1], xs[c]:xs[c+1]]
        panels[names[k]]=crop; k+=1
# pairs: top ref, bottom ours
our={"neutral":"01_neutral","smile":"10_smile","laugh":"26_laugh","surprise":"27_surprise","pout":"17_pucker","angry":"28_angry"}
cells=[]
W=340
for n in names:
    rc=cv2.resize(panels[n],(W,int(panels[n].shape[0]*W/panels[n].shape[1])))
    im=cv2.imread(os.path.join(D,our[n]+".png")); H,Wd=im.shape[:2]; im=im[int(H*0.05):int(H*0.98), int(Wd*0.06):int(Wd*0.94)]
    oc=cv2.resize(im,(W,int(im.shape[0]*W/im.shape[1])))
    gap=np.full((8,W,3),255,np.uint8)
    col=np.vstack([lab(rc,"REF "+n), gap, lab(oc,"OURS v7 "+n)])
    cells.append(col)
h=max(c.shape[0] for c in cells)
cells=[np.vstack([c,np.full((h-c.shape[0],c.shape[1],3),245,np.uint8)]) for c in cells]
sheet=np.hstack(cells)
p1=os.path.join(D,"consult_v7_pairs.jpg"); cv2.imwrite(p1,sheet,[cv2.IMWRITE_JPEG_QUALITY,90]); print(p1,sheet.shape,os.path.getsize(p1))
# 2) oral closeups: reference laugh, ours laugh, smile open, surprise, smile soft, wink smirk, 34, 13 smirk L, 26 3q laugh
def cropface(f, x0=0.22,x1=0.78,y0=0.25,y1=0.80):
    im=cv2.imread(os.path.join(D,f+".png")); H,W=im.shape[:2]; return im[int(H*y0):int(H*y1), int(W*x0):int(W*x1)]
def cropmouth(f):
    im=cv2.imread(os.path.join(D,f+".png")); H,W=im.shape[:2]; return im[int(H*0.45):int(H*0.90), int(W*0.18):int(W*0.82)]
def panelsize(im,size=520):
    c=cv2.resize(im,(size,int(im.shape[0]*size/im.shape[1])),interpolation=cv2.INTER_CUBIC)
    return lab(c,"",0.5)
# ref laugh panel crop, mouth zoom
rl=panels["laugh"]; rlm=rl[int(rl.shape[0]*0.42):int(rl.shape[0]*0.86), int(rl.shape[1]*0.20):int(rl.shape[1]*0.82)]
items=[("REF laugh",rlm),("OURS laugh",cropmouth("26_laugh")),("OURS surprise",cropmouth("27_surprise")),("OURS 34 smile open",cropmouth("34_mix_smile_open")),("OURS 31 smile soft",cropmouth("31_mix_smile_soft")),("OURS 32 wink+smirk",cropmouth("32_mix_wink_smirk")),("OURS 13 smirk L",cropmouth("13_smirk_L")),("OURS 36 3q laugh",cropmouth("36_3q_laugh")),("OURS 20 jawOpen",cropmouth("20_jawOpen"))]
S=460; cells=[lab(cv2.resize(im,(S,int(im.shape[0]*S/im.shape[1])),interpolation=cv2.INTER_CUBIC),lab_) for lab_,im in items]
h=max(c.shape[0] for c in cells); cells=[np.vstack([c,np.full((h-c.shape[0],S,3),245,np.uint8)]) for c in cells]
rows=[np.hstack(cells[i:i+3]) for i in range(0,9,3)]
sh=np.vstack(rows); p2=os.path.join(D,"consult_v7_mouth.jpg"); cv2.imwrite(p2,sh,[cv2.IMWRITE_JPEG_QUALITY,90]); print(p2,sh.shape,os.path.getsize(p2))
# 3) eye closeups: ref neutral/smile/laugh/surprise, ours neutral/laugh/surprise/blink/32
def cropeyes(f):
    im=cv2.imread(os.path.join(D,f+".png")); H,W=im.shape[:2]; return im[int(H*0.16):int(H*0.58), int(W*0.10):int(W*0.90)]
def refeyes(n):
    r=panels[n]; return r[int(r.shape[0]*0.16):int(r.shape[0]*0.52), int(r.shape[1]*0.10):int(r.shape[1]*0.90)]
items=[("REF neutral eyes",refeyes("neutral")),("REF smile eyes",refeyes("smile")),("REF laugh eyes",refeyes("laugh")),("REF surprise eyes",refeyes("surprise")),("OURS neutral eyes",cropeyes("01_neutral")),("OURS laugh eyes",cropeyes("26_laugh")),("OURS surprise eyes",cropeyes("27_surprise")),("OURS blink R eyes",cropeyes("03_blink_R")),("OURS 32 wink+smirk eyes",cropeyes("32_mix_wink_smirk")),("OURS 31 smile soft eyes",cropeyes("31_mix_smile_soft")),("OURS 09 browDown eyes",cropeyes("09_browDown")),("OURS 06 browRaise eyes",cropeyes("06_browRaise"))]
S=420; cells=[lab(cv2.resize(im,(S,int(im.shape[0]*S/im.shape[1])),interpolation=cv2.INTER_CUBIC),lab_) for lab_,im in items]
h=max(c.shape[0] for c in cells); cells=[np.vstack([c,np.full((h-c.shape[0],S,3),245,np.uint8)]) for c in cells]
rows=[np.hstack(cells[i:i+4]) for i in range(0,12,4)]
sh=np.vstack(rows); p3=os.path.join(D,"consult_v7_eyes.jpg"); cv2.imwrite(p3,sh,[cv2.IMWRITE_JPEG_QUALITY,90]); print(p3,sh.shape,os.path.getsize(p3))
