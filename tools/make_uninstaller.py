# -*- coding: utf-8 -*-
"""把 uninstall_src.bat(UTF-8) 转成 GBK + CRLF 放到 app 目录，并做基本校验"""
src = r"E:\DSH\tools\uninstall_src.bat"
dst = r"E:\DSH\release\app\卸载.bat"
s = open(src, "r", encoding="utf-8").read()
s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")

checks = [
    ('if /i "%~2"=="--real" goto real', True),
    ('start "" "%TEMP%\\efh_uninstall.bat" "%DEST%" --real %~3', True),
    ('if /i not "%~3"=="--silent" pause', True),
    ("%~3 %~3", False),
]
for pat, should in checks:
    ok = (pat in s) == should
    print(("OK  " if ok else "FAIL"), repr(pat), "present=", pat in s)

open(dst, "wb").write(s.encode("gbk"))
print("wrote", dst, len(s))
