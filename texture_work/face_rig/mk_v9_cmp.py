import cv2, numpy as np, os
base=r"C:\Users\user\AvatarProject\texture_work\face_rig"
def fit(p,h=560):
    im=cv2.imread(os.path.join(base,p)); s=h/im.shape[0]; return cv2.resize(im,(int(im.shape[1]*s),h),interpolation=cv2.INTER_AREA)
def lab(im,t):
    cv2.rectangle(im,(0,0),(im.shape[1],30),(0,0,0),-1); cv2.putText(im,t,(8,22),cv2.FONT_HERSHEY_SIMPLEX,0.62,(255,255,255),2,cv2.LINE_AA); return im
ref=cv2.imread(os.path.join(base,r"nano\expr_ref\louis_signature_expressions.png"))
# top-middle and top-right panels
def panel(im,x0,x1,y0,y1,h=560):
    c=im[y0:y1,x0:x1]; s=h/c.shape[0]; return cv2.resize(c,(int(c.shape[1]*s),h),interpolation=cv2.INTER_AREA)
smile=panel(ref,420,836,60,410); laugh=panel(ref,838,1258,60,410)
ours=fit(r"expr_v8\10_smile.png"); nano=fit(r"expr_v8\nano_smile_target.png")
ims=[lab(smile,"TARGET smile"),lab(nano,"NANO BANANA edit"),lab(ours,"OURS v9 10_smile")]
# pad heights
h=max(i.shape[0] for i in ims); ims=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,0,cv2.BORDER_CONSTANT,value=(200,200,200)) for i in ims]
out=np.hstack(ims); cv2.imwrite(os.path.join(base,r"expr_v8\consult_v9_smile.jpg"),out,[cv2.IMWRITE_JPEG_QUALITY,92]); print(out.shape, os.path.getsize(os.path.join(base,r"expr_v8\consult_v9_smile.jpg")))
