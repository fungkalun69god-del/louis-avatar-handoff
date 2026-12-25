import cv2, os, numpy as np
d=r"C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8"; O=r"C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8\sheets"; os.makedirs(O,exist_ok=True)
files=sorted([f for f in os.listdir(d) if f.endswith(".png")])
print(len(files), files[:3], files[-3:])
def lab(im,t):
    im=im.copy(); cv2.putText(im,t,(6,20),cv2.FONT_HERSHEY_SIMPLEX,0.55,(0,0,0),4,cv2.LINE_AA); cv2.putText(im,t,(6,20),cv2.FONT_HERSHEY_SIMPLEX,0.55,(255,255,255),1,cv2.LINE_AA); return im
for si in range(0, len(files), 12):
    chunk=files[si:si+12]; ims=[]
    for f in chunk:
        im=cv2.imread(os.path.join(d,f)); ims.append(lab(cv2.resize(im,(400,440),interpolation=cv2.INTER_AREA), f[:-4]))
    while len(ims)<12: ims.append(np.full((440,400,3),235,np.uint8))
    rows=[np.hstack(ims[i:i+4]) for i in range(0,12,4)]
    p=os.path.join(O,"sheet_%d.jpg" % (si//12+1)); cv2.imwrite(p,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,92]); print(p)
# closeups for key expressions
for f in ["26_laugh","27_surprise","10_smile","13_smirk_L","14_smirk_R","32_mix_wink_smirk","34_mix_smile_open","31_mix_smile_soft","24_snarl","36_3q_laugh","12_smile_R","11_smile_L"]:
    p=os.path.join(d,f+".png"); im=cv2.imread(p)
    if im is None: continue
    H,W=im.shape[:2]; c=im[int(H*0.22):int(H*0.78), int(W*0.15):int(W*0.85)]
    c=cv2.resize(c,(720,int(c.shape[0]*720/c.shape[1])),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(os.path.join(O,"big_"+f+".jpg"),c,[cv2.IMWRITE_JPEG_QUALITY,93])
# look sheet
ld=r"C:\Users\user\AvatarProject\texture_work\face_rig\look_v8"; lf=sorted([f for f in os.listdir(ld) if f.endswith(".png")]); ims=[lab(cv2.resize(cv2.imread(os.path.join(ld,f)),(380,430),interpolation=cv2.INTER_AREA),f[:-4]) for f in lf]
while len(ims)%3: ims.append(np.full((430,380,3),235,np.uint8))
cv2.imwrite(os.path.join(O,"look_sheet.jpg"),np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)]),[cv2.IMWRITE_JPEG_QUALITY,92]); print("look",lf)
