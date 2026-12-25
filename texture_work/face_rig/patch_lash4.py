p=r"C:\Users\user\AvatarProject\texture_work\face_rig\test_lash4.py"
s=open(p,encoding="utf-8").read()
old="""            ytop=hit_y(zrim+h); ybase=hit_y(zrim+0.05)
            if ybase is None or ybase>yrim+1.2: ybase=ytop
            if ytop is None: ytop=yrim
            if ybase is None: ybase=yrim
            # if top hit jumped way behind (missed skin), fallback
            if ytop>yrim+6.0: ytop=yrim
            pts.append((x,ybase-GAP,zrim+0.05)); pts.append((x,ytop-GAP,zrim+h))"""
new="""            ytop=hit_y(zrim+h); ybase=hit_y(zrim+0.05)
            if ytop is None or ytop>yrim+4.0: ytop=yrim
            if ybase is None or ybase>yrim+1.0 or ybase>ytop+2.0: ybase=ytop
            pts.append((x,ybase-GAP,zrim+0.05)); pts.append((x,ytop-GAP,zrim+h))"""
s=s.replace(old,new)
open(p,"w",encoding="utf-8").write(s)
