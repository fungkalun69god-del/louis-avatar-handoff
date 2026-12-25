p=r"C:\Users\user\AvatarProject\texture_work\face_rig\test_lash3.py"
s=open(p,encoding="utf-8").read()
s=s.replace("h=0.35+0.85*(math.sin(math.pi*u)**0.55)+0.20*u; z0=zc-0.08; z1=zc+h; extra=0.45","h=0.30+0.85*(math.sin(math.pi*u)**0.55)+0.10*u; z0=zc-0.15; z1=zc+h; extra=0.35")
s=s.replace("""        if isup:
            push=0.0
        else:
            closedness=max(0.0,min(1.0,(q.z-locr.z)/1.8))
            push=-1.10+2.00*closedness
        pts.append((q+nn*(off+push))/1000.0)""","""        push=0.0
        if isup:
            closedness=max(0.0,min(1.0,(locr.z-q.z)/5.0))
            push=3.10*closedness
        pts.append((q+nn*(off+push))/1000.0)""")
s=s.replace("for sgn in (1,-1): add_ribbon(sgn,lowE,upper=False)","# lower ribbon disabled")
open(p,"w",encoding="utf-8").write(s)
