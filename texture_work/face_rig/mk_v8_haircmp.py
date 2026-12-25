import cv2, numpy as np, os
base=r"C:\Users\user\AvatarProject\texture_work\face_rig"
def load(p,h=520):
    im=cv2.imread(os.path.join(base,p)); s=h/im.shape[0]; return cv2.resize(im,(int(im.shape[1]*s),h),interpolation=cv2.INTER_AREA)
def lab(im,t):
    cv2.rectangle(im,(0,0),(im.shape[1],30),(0,0,0),-1); cv2.putText(im,t,(8,22),cv2.FONT_HERSHEY_SIMPLEX,0.62,(255,255,255),2,cv2.LINE_AA); return im
ref=load(r"nano\headshot_nano.png")
old=load(r"look_v8\face_rig_neutral.png")
raw=load(r"hair_append_test\raw41_eevee.png")
fit=load(r"look_v8_hair\hair_neutral.png")
ims=[lab(ref,"TARGET Louis hair"),lab(old,"OURS old procedural hair"),lab(raw,"Friend groom raw"),lab(fit,"Friend groom fitted")]
out=np.hstack(ims); cv2.imwrite(os.path.join(base,"expr_v8","consult_v8_hair.jpg"),out,[cv2.IMWRITE_JPEG_QUALITY,90]); print(out.shape, os.path.getsize(os.path.join(base,"expr_v8","consult_v8_hair.jpg")))
