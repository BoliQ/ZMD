# -*- coding: utf-8 -*-
"""把所有 .bat 统一成 CRLF（GBK 编码），避免 cmd 把 setlocal 拆坏"""
import os, glob

targets = []
for base in (r"E:\DSH\release", r"E:\DSH\release\app"):
    targets += glob.glob(os.path.join(base, "*.bat"))

for p in targets:
    raw = open(p, "rb").read()
    # 先按 GBK 解码（没有中文的纯 ASCII 也兼容）
    try:
        s = raw.decode("gbk")
    except UnicodeDecodeError:
        s = raw.decode("utf-8")
    s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")
    data = s.encode("gbk")
    open(p, "wb").write(data)
    crlf = s.count("\r\n")
    print(f"{os.path.basename(p):16s} {len(data):6d}B  CRLF={crlf}  first={s.splitlines()[0][:30]!r}")
