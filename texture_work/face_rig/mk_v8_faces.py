import cv2, os
d=r"C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8"
# big smile/laugh closeups for consultation (4 panels): 10_smile, 26_laugh, 34_mix_smile_open, 31_mix_smile_soft + 32 + 27
import numpy as np
names=["01_neutral","10_smile","26_laugh","34_mix_smile_open","31_mix_smile_soft","32_mix_wink_smirk","13_smirk_L","27_surprise"]
ims=[]
for n in names:
    im=cv2.imread(os.path.join(d,n+".png")); H,W=im.shape[:2]
    c=im[int(H*0.03):int(H*0.97), int(W*0.08):int(W*0.92)]
    c=cv2.resize(c,(460,500),interpolation=cv2.INTER_CUBIC)
    cv2.putText(c,n,(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.75,(0,0,0),4,cv2.LINE_AA); cv2.putText(c,n,(8,26),cv2.FONT_HERSHEY_SIMPLEX,0.75,(255,255,255),2,cv2.LINE_AA)
    ims.append(c)
out=np.vstack([np.hstack(ims[0:4]),np.hstack(ims[4:8])])
cv2.imwrite(os.path.join(d,"consult_v8_faces.jpg"),out,[cv2.IMWRITE_JPEG_QUALITY,90]); print(out.shape, os.path.getsize(os.path.join(d,"consult_v8_faces.jpg")))
