p=r"C:\Users\user\AvatarProject\v7_face_rig2.py"
s=open(p,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global s
    assert old in s, old[:60]
    s=s.replace(old,new,cnt)
rep("def walk_teeth(arch, tmax, widths, gaps=0.25):","def walk_teeth(arch, tmax, widths, gaps=0.12):")
rep("        wf = (0.80 + 0.20 * float(ss(v, 0.0, 0.30))) * (1.0 - 0.085 * float(ss(v, 0.62, 1.0)))",
    "        wf = (0.94 + 0.06 * float(ss(v, 0.0, 0.18))) * (1.0 - 0.13 * float(ss(v, 0.30, 1.0)))   # v8: wide at the incisal contact, narrower at the cervix (no picket-fence gaps)")
rep("CU_UP = [0.0, 0.15, 0.90, 0.35, 0.35, 0.25, 0.25]","CU_UP = [0.45, 0.40, 0.95, 0.45, 0.45, 0.35, 0.35]")
rep("CU_LO = [0.0, 0.2, 0.55, 0.25, 0.25, 0.3, 0.3]","CU_LO = [0.35, 0.35, 0.60, 0.35, 0.35, 0.40, 0.40]")
rep("""            marg = zc + 0.35 * math.cos(math.pi * max(-1.0, min(1.0, uc))) + 0.10
            if best is None: marg = zc - 0.45
            top = marg + (4.1 - 1.15 * min(1.0, at / tmaxg))        # crest above margin; tapers to canines/premolars""",
    """            # v8: margin overlaps the cervical neck at mid-tooth (zc-0.35) and dips incisally into the
            # embrasures as interdental papillae (zc-1.45) -> no dark slit between tooth tops and gum
            marg = zc - 0.90 + 0.55 * math.cos(math.pi * max(-1.0, min(1.0, uc)))
            if best is None: marg = zc - 1.20
            top = marg + (4.7 - 1.25 * min(1.0, at / tmaxg))        # crest above margin; tapers to canines/premolars""")
rep("""            marg = zc + 0.30 * math.cos(math.pi * max(-1.0, min(1.0, uc))) - 0.10
            if best is None: marg = zc + 0.35
            top = marg - (2.7 - 0.65 * min(1.0, at / tmaxg))""",
    """            # v8: lower gum rises over the neck at mid-tooth (zc+0.30) and higher at the papillae (zc+1.30)
            marg = zc + 0.80 - 0.50 * math.cos(math.pi * max(-1.0, min(1.0, uc)))
            if best is None: marg = zc + 1.10
            top = marg - (3.2 - 0.75 * min(1.0, at / tmaxg))""")
rep("ZE_LO = [z - 3.2 for z in ZE_LO]   # lower edges: extreme laugh shows only 2-3 mm of the incisal edges",
    "ZE_LO = [z - 5.6 for z in ZE_LO]   # lower edges: mostly tucked below the lower lip; surprise shows dark cavity, not a 2nd row")
open(p,"w",encoding="utf-8").write(s)
print("patched teeth/gums")
