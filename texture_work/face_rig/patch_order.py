p=r"C:\Users\user\AvatarProject\v7_face_rig2.py"
s=open(p,encoding="utf-8").read()
a=s.index("# Sculpted laugh correction: crescent eyes")
b=s.index("_laugh_fix()\n",a)+len("_laugh_fix()\n")
block=s[a:b]
s=s[:a]+s[b:]
marker="# =====================================================================================\n# 7b. FaceLashes"
assert marker in s
s=s.replace(marker, block+"\n"+marker,1)
# update header comment
s=s.replace(" * MouthInterior dark material on the hidden lip-pocket walls,"," * MouthInterior dark material on hidden lip-pocket walls (pocket gap verts shifted +45 mm back,\n   no transparent MouthGap curtain), FaceLashes upper-lid ribbon object (43 F_* keys + drivers),")
open(p,"w",encoding="utf-8").write(s)
print("moved laugh fix; position", s.index("_laugh_fix()\n"), "7b at", s.index(marker))
