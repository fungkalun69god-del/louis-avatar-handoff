import cv2, numpy as np, os
D=r"C:\Users\user\AvatarProject\texture_work\face_rig\expr_v8"
names=["26_laugh","27_surprise","34_mix_smile_open","10_smile","36_3q_laugh","37_3q_surprise"]
ims=[]
for n in names:
    im=cv2.imread(os.path.join(D,n+".png")); H,W=im.shape[:2]
    c=im[int(H*0.44):int(H*0.76), int(W*0.26):int(W*0.74)]
    c=cv2.resize(c,(560,410),interpolation=cv2.INTER_CUBIC)
    cv2.putText(c,n,(8,24),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2,cv2.LINE_AA)
    ims.append(c)
out=np.vstack([np.hstack(ims[0:2]),np.hstack(ims[2:4]),np.hstack(ims[4:6])])
cv2.imwrite(os.path.join(D,"sheets","mouth_zoom_v8.jpg"),out,[cv2.IMWRITE_JPEG_QUALITY,93]); print(out.shape)
