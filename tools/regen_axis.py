# -*- coding: utf-8 -*-
"""用默认轴重建一份规范的 axis.txt（含 keys / offset 等设置）"""
import json
import sys

sys.path.insert(0, r"E:\DSH\release\app")
import endfield_hud as H

axis = H.normalize(json.loads(json.dumps(H.DEFAULT_AXIS)))
text = H.dump_text(axis)
for p in (r"E:\DSH\release\app\axis.txt", r"E:\DSH\axis.txt"):
    open(p, "w", encoding="utf-8").write(text)
    print("wrote", p, len(text), "chars")
print(text.splitlines()[11:19])
