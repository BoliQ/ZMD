# -*- coding: utf-8 -*-
"""排轴器 API 往返测试（UTF-8 JSON）"""
import json
import os
import subprocess
import sys
import time
import urllib.request

PY = sys.executable
APP = r"E:\DSH\release\app"
AXIS = os.path.join(APP, "axis.txt")
BASE = "http://127.0.0.1:47870"


def req(path, data=None):
    url = BASE + path
    if data is None:
        with urllib.request.urlopen(url, timeout=8) as r:
            return json.loads(r.read().decode("utf-8"))
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    rq = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(rq, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    backup = open(AXIS, "rb").read() if os.path.exists(AXIS) else None
    proc = subprocess.Popen([PY, os.path.join(APP, "studio.py")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(2.0)
        before = req("/api/axis")
        print("初始:", before["axis"]["title"], "ops=", len(before["axis"]["ops"]),
              "steps=", len(before["axis"]["steps"]))

        payload = {
            "title": "往返测试轴", "duration": 40, "step": 0.75, "bpm": 0, "offset": 0.2,
            "music": "", "display": "focus", "focus": 2.5,
            "keys": ["Q", "W", "E", "R"], "keyCombo": "F", "keyUltMod": "⇧",
            "ops": [{"name": "甲", "color": "#5e92d6", "role": "测试"},
                    {"name": "乙", "color": "#d98ce0", "role": "测试2"}],
            "steps": [{"op": "甲", "label": "战技", "type": "skill"},
                      {"op": "乙", "label": "连携技", "type": "chain"},
                      {"op": "甲", "label": "终结技", "type": "ult"}],
            "phases": [], "windows": [],
        }
        res = req("/api/axis", payload)
        print("保存:", res["ok"], res["msg"])

        after = req("/api/axis")["axis"]
        print("回读: title=", after["title"], "ops=", [o["name"] for o in after["ops"]],
              "steps=", [(s["op"], s["label"]) for s in after["steps"]])
        print("      keys=", after["keys"], "display=", after["display"], "focus=", after["focus"],
              "step=", after["step"], "offset=", after["offset"])

        # 时间戳应该是 0.2 / 0.95 / 1.70
        txt = open(AXIS, encoding="utf-8").read()
        times = [l.split()[0] for l in txt.splitlines()
                 if l and l[0].isdigit()]
        print("写盘时间点:", times)

        link = req("/api/link")["link"]
        print("分享链接:", link)
        back = req("/api/link", {"text": link, "step": 0.75})
        print("链接回读:", back["ok"], [(s["op"], s["label"]) for s in back["axis"]["steps"]]
              if back["ok"] else back["msg"])
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()
        if backup is not None:
            open(AXIS, "wb").write(backup)
            print("已还原原轴文件")


if __name__ == "__main__":
    main()
