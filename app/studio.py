# -*- coding: utf-8 -*-
"""
终末地 排轴器 · 本地网页版
运行： pythonw studio.py   （会自己打开浏览器）
数据： 与悬浮条共用的 axis.txt，保存后悬浮条约 1 秒自动重载
"""
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import endfield_hud as H            # 复用它的解析 / 序列化 / 分享链接

AXIS_PATH = os.path.join(HERE, "axis.txt")
PORT = 47870


def axis_to_studio(axis):
    """HUD 的 axis dict -> 前端用的扁平结构"""
    steps = []
    for ln in axis["lanes"]:
        for t, label, typ in ln["events"]:
            steps.append({"t": t, "op": ln["name"], "label": label, "type": typ})
    steps.sort(key=lambda s: s["t"])
    return {
        "title": axis.get("title") or "",
        "duration": axis.get("duration") or 60,
        "step": axis.get("step") or 0,
        "bpm": axis.get("bpm") or 0,
        "offset": axis.get("offset") or 0,
        "music": axis.get("music") or "",
        "display": axis.get("display") or "glass",
        "focus": axis.get("focus") or 3,
        "view": axis.get("view") or "lanes",
        "keys": axis.get("keys") or ["1", "2", "3", "4"],
        "keyCombo": axis.get("keyCombo") or "E",
        "keyUltMod": axis.get("keyUltMod") or "⇧",
        "phases": [list(p) for p in axis.get("phases") or []],
        "windows": [list(w) for w in axis.get("windows") or []],
        "ops": [{"name": ln["name"], "color": ln["color"], "role": ln.get("role", "")}
                for ln in axis["lanes"]],
        "steps": [{"op": s["op"], "label": s["label"], "type": s["type"]} for s in steps],
    }


def studio_to_axis(data):
    """前端扁平结构 -> 写盘用的 axis dict（按步排序 + 自动算时间）"""
    ops = data.get("ops") or []
    steps = data.get("steps") or []
    bpm = float(data.get("bpm") or 0)
    step_len = float(data.get("step") or 0)
    offset = float(data.get("offset") or 0)
    if not step_len:
        step_len = (60.0 / bpm) if bpm else 0.9
    lanes = {}
    for i, op in enumerate(ops):
        lanes[op["name"]] = {"name": op["name"],
                             "color": op.get("color") or H.PALETTE[i % len(H.PALETTE)],
                             "role": op.get("role", ""), "events": []}
    t = offset
    for s in steps:
        name = s.get("op")
        if name not in lanes:
            lanes[name] = {"name": name, "color": H.PALETTE[len(lanes) % len(H.PALETTE)],
                           "role": "", "events": []}
            ops.append({"name": name, "color": lanes[name]["color"], "role": ""})
        label = s.get("label") or "战技"
        typ = s.get("type") if s.get("type") in H.TYPES else H.infer_type(label)
        lanes[name]["events"].append((round(t, 2), label, typ))
        t += step_len
    axis = {
        "title": data.get("title") or "我的轴",
        "duration": max(float(data.get("duration") or 0), round(t + 1, 1), 10.0),
        "bpm": bpm, "offset": offset, "step": step_len,
        "music": data.get("music") or "",
        "display": data.get("display") or "glass",
        "focus": float(data.get("focus") or 3),
        "view": data.get("view") or "lanes",
        "keys": (data.get("keys") or ["1", "2", "3", "4"])[:4],
        "keyCombo": data.get("keyCombo") or "E",
        "keyUltMod": data.get("keyUltMod") or "⇧",
        "lanes": list(lanes.values()),
        "phases": [tuple(p) for p in (data.get("phases") or [])],
        "windows": [tuple(w) for w in (data.get("windows") or [])],
    }
    return H.normalize(axis)


class Handler(BaseHTTPRequestHandler):
    server_version = "EndfieldStudio/1.0"

    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n).decode("utf-8") if n else ""

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            fp = os.path.join(HERE, "studio.html")
            if not os.path.exists(fp):
                return self._json({"ok": False, "msg": "缺少 studio.html"}, 500)
            data = open(fp, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/api/axis":
            try:
                axis = H.load_axis(AXIS_PATH)
                return self._json({"ok": True, "axis": axis_to_studio(axis)})
            except Exception as e:
                return self._json({"ok": False, "msg": str(e)})
        if path == "/api/link":
            try:
                axis = H.load_axis(AXIS_PATH)
                team = [ln["name"] for ln in axis["lanes"]][:4]
                kind = {"skill": "battle", "chain": "combo", "ult": "ultimate", "atk": "heavy"}
                flat = sorted([(e[0], ln["name"], e[2]) for ln in axis["lanes"] for e in ln["events"]])
                steps = [{"op": n, "kind": kind.get(tp, "battle")} for _, n, tp in flat]
                return self._json({"ok": True, "link": H.build_share(team, steps)})
            except Exception as e:
                return self._json({"ok": False, "msg": str(e)})
        return self._json({"ok": False, "msg": "not found"}, 404)

    def do_POST(self):
        path = self.path.split("?")[0]
        raw = self._read_body()
        try:
            data = json.loads(raw) if raw else {}
        except Exception:
            return self._json({"ok": False, "msg": "请求不是合法 JSON"}, 400)

        if path == "/api/axis":
            try:
                axis = studio_to_axis(data)
                with open(AXIS_PATH, "w", encoding="utf-8") as fh:
                    fh.write(H.dump_text(axis))
                back = axis_to_studio(axis)
                return self._json({"ok": True, "axis": back,
                                   "msg": f"已保存 {len(back['steps'])} 步 → {os.path.basename(AXIS_PATH)}"})
            except H.AxisError as e:
                return self._json({"ok": False, "msg": str(e)})
            except Exception as e:
                return self._json({"ok": False, "msg": f"{type(e).__name__}: {e}"})
        if path == "/api/link":
            text = data.get("text") or ""
            try:
                team, steps = H.parse_share(text)
                interval = float(data.get("step") or 0.9)
                axis = H.share_to_axis(team, steps, interval=interval)
                return self._json({"ok": True, "axis": axis_to_studio(axis)})
            except H.AxisError as e:
                return self._json({"ok": False, "msg": str(e)})
            except Exception as e:
                return self._json({"ok": False, "msg": f"{type(e).__name__}: {e}"})
        return self._json({"ok": False, "msg": "not found"}, 404)


def main():
    port = PORT
    for _ in range(20):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            port += 1
    else:
        print("端口都被占了，先关掉旧的排轴器窗口吧")
        return
    url = f"http://127.0.0.1:{port}/"
    print(f"排轴器: {url}   （关掉这个窗口就停）")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
