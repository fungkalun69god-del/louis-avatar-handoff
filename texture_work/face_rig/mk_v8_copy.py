import re
for fn in ("mk_v7_sheets.py","mk_v7_consult.py"):
    s=open(fn,encoding="utf-8").read()
    s=s.replace("expr_v7","expr_v8").replace("look_v7","look_v8")
    open(fn.replace("mk_v7_","mk_v8_"),"w",encoding="utf-8").write(s)
print("ok")
