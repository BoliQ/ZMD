# -*- coding: utf-8 -*-
"""
明日方舟：终末地 —— 技能轴悬浮条（可导入轴 / 键位提示 / 音游模式）

运行： pythonw endfield_hud.py
轴文件：同目录 axis.txt（或 axis.json），改完自动重载

热键（全局，游戏里也生效）：
  F1  音乐播放 / 停止（音游模式）
  F2  切换视图：车道 / 卡片
  F3  从剪贴板导入 endfield-axis: 分享链接
  F4  立即重载轴        F5  显示模式（暗板/半透/纯透明）  F6  切换同目录轴文件
  F7  换位置            F8  点击穿透        F9  暂停/继续
  F10 回到 0s 对齐      F11 打开轴文件      F12 退出
"""
import os
import sys
import json
import math
import time
import base64
import ctypes
import tkinter as tk
import tkinter.font as tkfont

HERE = os.path.dirname(os.path.abspath(__file__))
OPS_NAMES = {}
try:
    with open(os.path.join(HERE, "ops_names.json"), "r", encoding="utf-8") as _f:
        OPS_NAMES = {int(k): v for k, v in json.load(_f).items()}
except Exception:
    OPS_NAMES = {}

# ======================= 默认轴 =======================
DEFAULT_AXIS = {
    "title": "提弗洛斯 / 小刻 / 诀 / 梨诺 · 60s",
    "duration": 60.0, "bpm": 0, "offset": 0.0, "step": 0.0, "music": "",
    "view": "lanes", "display": "glass", "focus": 3.0,
    "keys": ["1", "2", "3", "4"], "keyCombo": "E", "keyUltMod": "⇧",
    "lanes": [
        {"name": "提弗洛斯", "role": "物理 · 印记破甲", "color": "#5e92d6", "events": [
            (2.0, "战技", "skill"), (4.2, "印记爆发", "mark"),
            (17.0, "战技", "skill"), (19.2, "印记爆发", "mark"),
            (22.0, "终结技", "ult"), (32.0, "战技", "skill"),
            (34.2, "印记爆发", "mark"), (47.0, "战技", "skill"),
            (49.2, "印记爆发", "mark")]},
        {"name": "诀", "role": "自然 · 聚怪减速", "color": "#4fd18b", "events": [
            (0.4, "战技·聚怪", "skill"), (6.5, "连携技", "chain"), (10.0, "战技", "skill"),
            (19.0, "连携技", "chain"), (23.0, "终结技", "ult"), (28.0, "战技", "skill"),
            (37.0, "连携技", "chain"), (44.0, "战技", "skill"), (55.0, "战技", "skill")]},
        {"name": "小刻", "role": "主控 · 自然爆发", "color": "#f0a75a", "events": [
            (0.5, "普攻", "atk"), (3.6, "战技·燃烧", "skill"), (5.0, "连携技", "chain"),
            (9.0, "普攻", "atk"), (13.0, "战技", "skill"), (15.0, "连携技", "chain"),
            (18.5, "极限闪避", "dodge"), (24.0, "终结技", "ult"), (26.5, "战技", "skill"),
            (30.0, "连携技", "chain"), (35.0, "处决", "exec"), (40.0, "战技", "skill"),
            (46.0, "连携技", "chain"), (51.0, "普攻", "atk"), (56.0, "战技", "skill")]},
        {"name": "梨诺", "role": "增益奶 · 双脆弱", "color": "#d98ce0", "events": [
            (0.0, "战技·姿态", "buff"), (12.0, "连携技", "chain"), (20.0, "终结技", "ult"),
            (33.0, "连携技", "chain"), (45.0, "连携技", "chain"), (57.0, "战技·续姿态", "buff")]},
    ],
    "phases": [(0, 8, "#2fb3a3", "01 起手 · 铺附着"),
               (8, 20, "#5684be", "02 叠层 · 挂 debuff"),
               (20, 34, "#e8a33d", "03 双脆弱爆发窗"),
               (34, 44, "#e0533d", "04 失衡 · 处决"),
               (44, 60, "#9b7bff", "05 收尾 · 续姿态")],
    "windows": [(20, 34, "#e8a33d"), (34, 43, "#e0533d")],
}

PALETTE = ["#5e92d6", "#4fd18b", "#f0a75a", "#d98ce0", "#3fd6c4", "#e8894a"]
TYPES = ("atk", "skill", "chain", "ult", "dodge", "exec", "mark", "buff")

NOTE = {
    "atk":   ("#222a36", "#46587a", "#c9d3e1"),
    "skill": ("#12403c", "#3fd6c4", "#8fe8db"),
    "chain": ("#4d360e", "#e8a33d", "#ffd79a"),
    "ult":   ("#2b2050", "#9b7bff", "#c3b2ff"),
    "dodge": ("#1a3226", "#4fd18b", "#9fe8bf"),
    "exec":  ("#3f1717", "#e0533d", "#ff9e90"),
    "mark":  ("#4a2115", "#ff8a60", "#ffbe9e"),
    "buff":  ("#3f1b45", "#d98ce0", "#f0bef5"),
}

KEYWORDS = [("连携", "chain"), ("终结", "ult"), ("战技", "skill"), ("技能", "skill"),
            ("印记", "mark"), ("爆发", "mark"), ("处决", "exec"), ("闪避", "dodge"),
            ("姿态", "buff"), ("普攻", "atk"), ("重击", "atk"), ("重", "atk")]


def infer_type(label):
    for kw, tp in KEYWORDS:
        if kw in label:
            return tp
    return "skill"


class AxisError(Exception):
    pass


# ======================= 分享链接（与排轴器同格式） =======================
AXL_ALPHA = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
AXIS_PREFIX = "endfield-axis:"
KIND2C = {"battle": "b", "combo": "c", "ultimate": "u", "heavy": "h"}
C2KIND = {v: k for k, v in KIND2C.items()}


def _enc(n):
    return AXL_ALPHA[n] if 0 <= n < len(AXL_ALPHA) else "_%d_" % n


def _dec(s, pos):
    if pos >= len(s):
        return None
    if s[pos] == "_":
        end = s.find("_", pos + 1)
        if end < 0:
            return None
        try:
            return int(s[pos + 1:end]), end + 1
        except ValueError:
            return None
    i = AXL_ALPHA.find(s[pos])
    return None if i < 0 else (i, pos + 1)


def parse_share(text):
    """解析 endfield-axis:v2.<base64url>，返回 team(名字) 与 steps。"""
    s = str(text or "").strip()
    at = s.find(AXIS_PREFIX)
    if at < 0:
        raise AxisError("不是轴分享链接（应以 endfield-axis: 开头）")
    s = s[at + len(AXIS_PREFIX):].replace("\n", "").replace("\r", "")
    s = "".join(ch for ch in s if not ch.isspace())
    m = s.split(".")
    if len(m) < 2 or not m[0].startswith("v"):
        raise AxisError("链接格式不对（应形如 endfield-axis:v2.xxxx）")
    if m[0] == "v1":
        raise AxisError("这是旧版 v1 链接，新版排轴器已不再支持")
    body = ".".join(m[1:])
    body = body.replace("-", "+").replace("_", "/")
    body += "=" * (-len(body) % 4)
    try:
        raw = base64.b64decode(body).decode("utf-8")
    except Exception:
        raise AxisError("链接内容损坏，可能没复制完整")
    cur = _dec(raw, 0)
    if not cur:
        raise AxisError("链接内容不完整")
    n_team, pos = cur
    if not (1 <= n_team <= 4):
        raise AxisError(f"队伍人数异常（{n_team}）")
    team = []
    for _ in range(n_team):
        d = _dec(raw, pos)
        if not d:
            raise AxisError("链接内容损坏（队伍）")
        num, pos = d
        team.append(OPS_NAMES.get(num, f"干员{num}"))
    steps = []
    while pos < len(raw):
        d = _dec(raw, pos)
        if not d:
            break
        num, pos = d
        if pos >= len(raw):
            break
        kind = C2KIND.get(raw[pos])
        pos += 1
        if not kind:
            continue
        who = "" if kind == "heavy" else OPS_NAMES.get(num, f"干员{num}")
        steps.append({"op": who, "kind": kind})
    if not steps:
        raise AxisError("链接里没有可用的步骤")
    return team, steps


def build_share(team_names, steps):
    """反方向：把轴导出成同样的分享链接（只支持官方干员名）。"""
    name2num = {v: k for k, v in OPS_NAMES.items()}
    unknown = []
    for n in list(team_names) + [st["op"] for st in steps if st.get("op")]:
        if n and n not in name2num and n not in unknown:
            unknown.append(n)
    if unknown:
        raise AxisError("分享链接只认官方干员名，这些名字认不出：" + "、".join(unknown[:4]))
    raw = _enc(len(team_names))
    for n in team_names:
        raw += _enc(name2num.get(n, 0))
    for st in steps:
        raw += _enc(name2num.get(st["op"], 0)) + KIND2C.get(st["kind"], "b")
    return AXIS_PREFIX + "v2." + base64.b64encode(raw.encode("utf-8")).decode() \
        .replace("+", "-").replace("/", "_").rstrip("=")


def share_to_axis(team, steps, interval=0.9, title="导入的轴"):
    lanes = []
    for i, name in enumerate(team):
        lanes.append({"name": name, "role": "", "color": PALETTE[i % len(PALETTE)],
                      "events": []})
    idx = {ln["name"]: ln for ln in lanes}
    t = 0.0
    for st in steps:
        label = {"battle": "战技", "combo": "连携技", "ultimate": "终结技", "heavy": "重击"}[st["kind"]]
        typ = {"battle": "skill", "combo": "chain", "ultimate": "ult", "heavy": "atk"}[st["kind"]]
        target = idx.get(st["op"]) or lanes[0]
        target["events"].append((round(t, 2), label, typ))
        t += interval
    return {"title": title, "duration": round(t + 1, 1), "bpm": 0, "offset": 0.0,
            "step": interval, "music": "", "view": "cards",
            "keys": list(DEFAULT_AXIS["keys"]), "keyCombo": "E", "keyUltMod": "⇧",
            "lanes": lanes, "phases": [], "windows": []}


# ======================= 解析轴文件 =======================
def _blank_axis():
    return {"title": "", "duration": None, "bpm": 0, "offset": 0.0, "step": 0.0,
            "music": "", "view": "lanes", "display": "glass", "focus": 3.0,
            "keys": list(DEFAULT_AXIS["keys"]), "keyCombo": "E", "keyUltMod": "⇧",
            "lanes": [], "phases": [], "windows": []}


def parse_text(src):
    axis = _blank_axis()
    cur = None
    seq_t = 0.0
    for ln, raw in enumerate(src.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        parts = line.replace("\t", " ").split()
        head = parts[0].lower()
        try:
            if head == "title":
                axis["title"] = line.split(None, 1)[1].strip()
            elif head in ("duration", "len"):
                axis["duration"] = float(parts[1])
            elif head == "bpm":
                axis["bpm"] = float(parts[1])
            elif head == "offset":
                axis["offset"] = float(parts[1])
            elif head == "step":
                if len(parts) >= 2 and _isnum(parts[1]):
                    axis["step"] = float(parts[1])
                    seq_t = axis["offset"]
                else:
                    # step 小刻 战技   或   step 3.0 小刻 战技
                    rest = parts[1:]
                    t = None
                    if rest and _isnum(rest[0]):
                        t = float(rest[0])
                        rest = rest[1:]
                    if not rest:
                        raise AxisError("step 后面要写干员和技能")
                    who = rest[0]
                    label = rest[1] if len(rest) > 1 else "战技"
                    typ = rest[2] if len(rest) > 2 else infer_type(label)
                    lane = next((x for x in axis["lanes"] if x["name"] == who), None)
                    if lane is None:
                        lane = {"name": who, "role": "",
                                "color": PALETTE[len(axis["lanes"]) % len(PALETTE)],
                                "events": []}
                        axis["lanes"].append(lane)
                    if t is None:
                        t = seq_t
                    lane["events"].append((round(t, 2), label,
                                           typ if typ in TYPES else infer_type(label)))
                    seq_t = t + (axis["step"] or
                                 (60.0 / axis["bpm"] if axis["bpm"] else 0.9))
            elif head == "music":
                axis["music"] = line.split(None, 1)[1].strip().strip('"')
            elif head == "view":
                axis["view"] = parts[1].lower()
            elif head in ("display", "mode"):
                axis["display"] = parts[1].lower()
            elif head == "focus":
                axis["focus"] = float(parts[1])
            elif head == "keys":
                axis["keys"] = parts[1:5]
            elif head.lower() == "keycombo":
                axis["keyCombo"] = parts[1]
            elif head.lower() == "keyultmod":
                axis["keyUltMod"] = parts[1]
            elif head == "team":
                for i, name in enumerate(parts[1:5]):
                    cur = {"name": name, "role": "", "events": [],
                           "color": PALETTE[i % len(PALETTE)]}
                    axis["lanes"].append(cur)
            elif head == "lane":
                color, role, name = None, [], parts[1]
                for tok in parts[2:]:
                    if tok.startswith("#") and len(tok) in (4, 7):
                        color = tok
                    else:
                        role.append(tok)
                cur = {"name": name, "role": " ".join(role), "events": [],
                       "color": color or PALETTE[len(axis["lanes"]) % len(PALETTE)]}
                axis["lanes"].append(cur)
            elif head == "phase":
                a, b = float(parts[1]), float(parts[2])
                col, rest = "#5684be", parts[3:]
                if rest and rest[0].startswith("#"):
                    col, rest = rest[0], rest[1:]
                axis["phases"].append((a, b, col, " ".join(rest) or f"{a:g}–{b:g}s"))
            elif head == "window":
                a, b = float(parts[1]), float(parts[2])
                col = parts[3] if len(parts) > 3 else "#e8a33d"
                axis["windows"].append((a, b, col))

            else:
                if cur is None:
                    raise AxisError("先写 lane 或 team 指定干员，再写技能")
                t = float(parts[0])
                label = parts[1] if len(parts) > 1 else "战技"
                typ = parts[2] if len(parts) > 2 else infer_type(label)
                cur["events"].append((t, label, typ if typ in TYPES else infer_type(label)))
        except AxisError:
            raise
        except (IndexError, ValueError):
            raise AxisError(f"第 {ln} 行看不懂：{line}")
    if not axis["lanes"]:
        raise AxisError("没有干员 / 没有步骤")
    return axis


def _isnum(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def parse_json(src):
    try:
        d = json.loads(src)
    except json.JSONDecodeError as e:
        raise AxisError(f"JSON 第 {e.lineno} 行：{e.msg}")
    axis = _blank_axis()
    for k in ("title", "bpm", "offset", "step", "music", "view", "display", "focus", "keyCombo", "keyUltMod"):
        if k in d:
            axis[k] = d[k]
    axis["duration"] = d.get("duration")
    if "keys" in d:
        axis["keys"] = d["keys"]
    for i, ln in enumerate(d.get("lanes", [])):
        if isinstance(ln, str):
            ln = {"name": ln, "events": []}
        evs = []
        for ev in ln.get("events", []):
            if isinstance(ev, dict):
                lab = str(ev.get("label", "战技"))
                evs.append((float(ev["t"]), lab, str(ev.get("type", infer_type(lab)))))
            else:
                t, lab = float(ev[0]), str(ev[1])
                typ = str(ev[2]) if len(ev) > 2 else infer_type(lab)
                evs.append((t, lab, typ))
        axis["lanes"].append({"name": ln.get("name", f"干员{i+1}"),
                              "role": ln.get("role", ""),
                              "color": ln.get("color") or PALETTE[i % len(PALETTE)],
                              "events": evs})
    axis["phases"] = [tuple(p) for p in d.get("phases", [])]
    axis["windows"] = [tuple(w) for w in d.get("windows", [])]
    if not axis["lanes"]:
        raise AxisError("JSON 里没有 lanes")
    return axis


def normalize(axis):
    evs = [e[0] for ln in axis["lanes"] for e in ln["events"]]
    if not axis["duration"]:
        axis["duration"] = max(10.0, math.ceil((max(evs) + 2) / 10) * 10) if evs else 60.0
    axis["duration"] = float(axis["duration"])
    for ln in axis["lanes"]:
        ln["events"] = sorted([(e[0], e[1], e[2] if e[2] in TYPES else "skill")
                               for e in ln["events"]], key=lambda e: e[0])
        for e in ln["events"]:
            if not (0 <= e[0] <= axis["duration"] + 0.001):
                raise AxisError(f'{ln["name"]} 的 {e[0]:g}s 超出 0–{axis["duration"]:g}s')
    axis["lanes"] = axis["lanes"][:6]
    axis["keys"] = (axis["keys"] + ["-"] * 4)[:4]
    return axis


def load_axis(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        src = fh.read()
    axis = parse_json(src) if path.lower().endswith(".json") else parse_text(src)
    return normalize(axis)


def dump_text(axis):
    L = ["# ===== 终末地 技能轴 =====", "# 两种写法，任选：",
         "#  ① 时间轴：lane 干员 #颜色 说明  下面写  秒数 技能名 类型",
         "#  ② 步序（像排轴器那样）：team 干员1 干员2 干员3 干员4",
         "#     然后  step 干员 技能名      （不写秒数就按 step/bpm 自动排）",
         "# 类型：skill 战技 / chain 连携 / ult 终结 / atk 普攻 / dodge 闪避 /",
         "#       exec 处决 / mark 印记爆发 / buff 姿态（省略则按关键字猜）",
         "# 可选：bpm 128 / offset 0.4 / step 0.9 / music D:\\x.mp3 / view cards",
         "#   phase 0 8 #2fb3a3 起手     window 20 34 #e8a33d",
         "", f'title {axis["title"] or "我的轴"}', f'duration {axis["duration"]:g}']
    if axis.get("bpm"):
        L.append(f'bpm {axis["bpm"]:g}')
    if axis.get("step"):
        L.append(f'step {axis["step"]:g}')
    if axis.get("offset"):
        L.append(f'offset {axis["offset"]:g}')
    if axis.get("music"):
        L.append(f'music {axis["music"]}')
    if axis.get("view") and axis["view"] != "lanes":
        L.append(f'view {axis["view"]}')
    if axis.get("display") and axis["display"] != "panel":
        L.append(f'display {axis["display"]}')
    if axis.get("focus"):
        L.append(f'focus {axis["focus"]:g}')
    if axis.get("keys"):
        L.append("keys " + " ".join(axis["keys"][:4]))
    if axis.get("keyCombo"):
        L.append(f'keyCombo {axis["keyCombo"]}')
    if axis.get("keyUltMod"):
        L.append(f'keyUltMod {axis["keyUltMod"]}')
    L.append("")
    for ln in axis["lanes"]:
        L.append(f'lane {ln["name"]} {ln["color"]} {ln["role"]}'.rstrip())
        for t, label, typ in ln["events"]:
            L.append(f"{t:<6g} {label} {typ}")
        L.append("")
    for a, b, c, n in axis["phases"]:
        L.append(f"phase {a:g} {b:g} {c} {n}")
    for a, b, c in axis["windows"]:
        L.append(f"window {a:g} {b:g} {c}")
    return "\n".join(L) + "\n"


def ensure_axis_file():
    for name in ("axis.json", "axis.txt"):
        p = os.path.join(HERE, name)
        if os.path.exists(p):
            return p
    p = os.path.join(HERE, "axis.txt")
    try:
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(dump_text(normalize(json.loads(json.dumps(DEFAULT_AXIS)))))
    except Exception:
        pass
    return p


# ======================= 音乐（MCI） =======================
class Music:
    def __init__(self):
        self.mci = None
        try:
            self.mci = ctypes.windll.winmm.mciSendStringW
        except Exception:
            self.mci = None
        self.opened = ""
        self.playing = False

    def _send(self, cmd):
        buf = ctypes.create_unicode_buffer(256)
        r = self.mci(cmd, buf, 256, 0)
        return r, buf.value

    def open(self, path):
        if not self.mci or not path or not os.path.exists(path):
            return False
        if self.opened == path:
            return True
        self.close()
        r, _ = self._send(f'open "{path}" type mpegvideo alias axm')
        if r != 0:
            r, _ = self._send(f'open "{path}" alias axm')
        if r != 0:
            return False
        self.opened = path
        return True

    def play(self):
        if not self.opened:
            return False
        self._send("seek axm to 0")
        r, _ = self._send("play axm")
        self.playing = (r == 0)
        return self.playing

    def stop(self):
        if self.opened:
            self._send("stop axm")
        self.playing = False

    def close(self):
        if self.opened:
            self._send("close axm")
        self.opened = ""
        self.playing = False

    def pos(self):
        if not self.opened:
            return None
        r, v = self._send("status axm position")
        try:
            return int(v) / 1000.0 if r == 0 else None
        except ValueError:
            return None

    def length(self):
        if not self.opened:
            return None
        r, v = self._send("status axm length")
        try:
            return int(v) / 1000.0 if r == 0 else None
        except ValueError:
            return None


# ======================= 界面 =======================
W = 1040
PAD = 12
LANE_L, LANE_R = 118, W - 12
HEAD_PLAY = 330
PPS = 66.0
LANE_TOP, LANE_H, LANE_GAP = 62, 36, 10

FONT = "Microsoft YaHei UI"
F_LANE = (FONT, 12, "bold")
F_ROLE = (FONT, 8)
F_NOTE = (FONT, 10, "bold")
F_BIG = (FONT, 16, "bold")
F_SM = (FONT, 10)
F_XS = (FONT, 8)

GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
u32 = ctypes.windll.user32
VK = dict(f1=0x70, f2=0x71, f3=0x72, f4=0x73, f5=0x74, f6=0x75, f7=0x76,
          f8=0x77, f9=0x78, f10=0x79, f11=0x7A, f12=0x7B)


class Hud:
    def __init__(self, selftest=False, at=None, path=None, view=None):
        self.selftest = selftest
        self.path = path or ensure_axis_file()
        self.axis = DEFAULT_AXIS
        self.notes = []
        self.err = ""
        self.toast = ""
        self.toast_until = 0.0
        self.H = 300
        self.music = Music()
        self.view = view
        self.load_ok(initial=True)
        if view:
            self.axis["view"] = view

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 1.0 if selftest else 0.94)
        self.root.configure(bg="#0a0d12")
        self.pos_idx = 1
        self.positions = self._positions()
        x, y = self.positions[self.pos_idx]
        self.root.geometry(f"{W}x{self.H}+{x}+{y}")
        self.cv = tk.Canvas(self.root, width=W, height=self.H, bg="#0a0d12",
                            highlightthickness=0, bd=0)
        self.cv.pack()

        self.t = 0.0 if at is None else at
        self.paused = False
        self.countdown = 0.0 if selftest else 3.2
        self.sound = False
        self.click_through = not selftest
        self.last = time.perf_counter()
        self.held = {k: False for k in VK}
        self._fonts = {}
        self._img_cache = {}
        self._mtime = self._stat()
        self._next_watch = 0.0
        self.beat = 0

        self.root.bind_all("<space>", lambda e: self.toggle_pause())
        self.root.bind_all("<Escape>", lambda e: self.quit_app())
        self.root.bind("<Button-1>", lambda e: self.toggle_pause())

        self._apply_display()
        self.draw()
        self._apply_style()
        self._write_pid()
        if not selftest:
            self.root.after(30, self.tick)

    # ---------- 轴 ----------
    def _stat(self):
        try:
            return os.path.getmtime(self.path)
        except OSError:
            return 0.0

    def load_ok(self, initial=False):
        try:
            axis = load_axis(self.path)
        except AxisError as e:
            self.err = str(e)
            if initial:
                axis = normalize(json.loads(json.dumps(DEFAULT_AXIS)))
            else:
                return False
        except Exception as e:
            self.err = f"{type(e).__name__}: {e}"
            if initial:
                axis = normalize(json.loads(json.dumps(DEFAULT_AXIS)))
            else:
                return False
        self.axis = axis
        self.err = ""
        self.notes = []
        for li, ln in enumerate(axis["lanes"]):
            for t, label, typ in ln["events"]:
                self.notes.append(dict(t=t, lane=li, label=label, typ=typ,
                                       op=ln["name"], color=ln["color"],
                                       badge=self._badge(li, typ, axis)))
        self.notes.sort(key=lambda n: n["t"])
        if self.view:
            self.axis["view"] = self.view
        self.focus_win = float(self.axis.get("focus") or 3.0)
        self.H = self._calc_h()
        if getattr(self, "music", None) and self.axis.get("music"):
            self.music.open(self.axis["music"])
            ln = self.music.length()
            if ln and ln > self.axis["duration"]:
                self.axis["duration"] = ln
        return True

    def _badge(self, li, typ, axis):
        keys = axis.get("keys") or ["1", "2", "3", "4"]
        k = keys[li] if li < len(keys) else str(li + 1)
        if typ == "skill":
            return k
        if typ == "combo":
            return axis.get("keyCombo", "E")
        if typ == "ult":
            return axis.get("keyUltMod", "⇧") + k
        if typ == "dodge":
            return "Spc"
        if typ == "exec":
            return "处"
        if typ == "atk":
            return "重"
        return ""

    def _calc_h(self):
        if self._view() == "cards":
            return 268
        return LANE_TOP + len(self.axis["lanes"]) * (LANE_H + LANE_GAP) + 54

    def _view(self):
        return (self.axis.get("view") or "lanes").lower()

    def reload_axis(self, quiet=False):
        if self.load_ok():
            self.t = min(self.t, self.axis["duration"])
            self._mtime = self._stat()
            self._resize()
            if not quiet:
                self.show_toast(f"已载入 {os.path.basename(self.path)}")
        else:
            self.show_toast("轴文件有错：" + self.err, 6)
            self._mtime = self._stat()

    def rescan(self):
        m = self._stat()
        if m and m != self._mtime:
            self._mtime = m
            self.reload_axis(quiet=True)
            self.show_toast("检测到修改，已重载")

    def cycle_axis_file(self):
        files = sorted(f for f in os.listdir(HERE)
                       if f.lower().startswith("axis") and f.lower().endswith((".txt", ".json")))
        if len(files) < 2:
            self.show_toast("同目录只有这一个轴文件")
            return
        cur = os.path.basename(self.path)
        i = files.index(cur) if cur in files else -1
        self.path = os.path.join(HERE, files[(i + 1) % len(files)])
        self.reload_axis()

    def toggle_view(self):
        self.axis["view"] = "cards" if self._view() == "lanes" else "lanes"
        self.H = self._calc_h()
        self._resize()
        self.show_toast("视图：" + ("卡片" if self._view() == "cards" else "车道"))

    def import_clipboard(self):
        try:
            txt = self.root.clipboard_get()
        except Exception:
            self.show_toast("剪贴板是空的")
            return
        try:
            team, steps = parse_share(txt)
        except AxisError as e:
            self.show_toast(str(e), 5)
            return
        axis = share_to_axis(team, steps, interval=self.axis.get("step") or 0.9)
        out = os.path.join(HERE, "axis_imported.txt")
        try:
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(dump_text(normalize(axis)))
        except Exception as e:
            self.show_toast(f"写文件失败：{e}", 5)
            return
        self.path = out
        self.view = "cards"
        self.reload_axis()
        self.show_toast(f"已导入 {len(steps)} 步（{len(team)} 人）", 4)

    def open_in_editor(self):
        try:
            os.startfile(self.path)
        except Exception:
            self.show_toast("打不开：" + self.path)

    def show_toast(self, msg, secs=2.6):
        self.toast = msg
        self.toast_until = time.perf_counter() + secs

    # ---------- 显示模式 ----------
    KEY_COLOR = "#010203"

    def _apply_display(self):
        m = (self.axis.get("display") or "panel").lower()
        if m not in ("panel", "glass", "clear", "focus"):
            m = "glass"
        self.mode = m
        try:
            if m == "panel":
                self.root.attributes("-alpha", 0.94)
                self.root.attributes("-transparentcolor", "#ff00fe")
            elif m == "glass":
                self.root.attributes("-alpha", 0.72)
                self.root.attributes("-transparentcolor", self.KEY_COLOR)
            else:
                self.root.attributes("-alpha", 1.0)
                self.root.attributes("-transparentcolor", self.KEY_COLOR)
        except tk.TclError:
            pass
        bg = "#0a0d12" if m == "panel" else self.KEY_COLOR
        try:
            self.root.configure(bg=bg)
            self.cv.configure(bg=bg)
        except Exception:
            pass
        self.sh = "" if m == "panel" else "#000000"

    def cycle_display(self):
        order = ["panel", "glass", "clear", "focus"]
        cur = order.index(self.mode) if self.mode in order else 1
        self.axis["display"] = order[(cur + 1) % len(order)]
        self._apply_display()
        self.draw()
        self.show_toast({"panel": "显示：暗板（不透明）",
                         "glass": "显示：半透（只留内容）",
                         "clear": "显示：纯透明（背景完全透出）",
                         "focus": "显示：焦点（只显示 NOW ±%gs）" % self.focus_win}.get(self.mode, self.mode), 3)

    # ---------- 窗口 ----------
    def _positions(self):
        sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
        return [(10, 10), ((sw - W) // 2, 12),
                (sw - W - 10, sh - self.H - 70), (10, sh - self.H - 70)]

    def _resize(self):
        self.positions = self._positions()
        x, y = self.positions[self.pos_idx]
        self.root.geometry(f"{W}x{self.H}+{x}+{y}")
        self.cv.config(width=W, height=self.H)

    def _hwnd(self):
        return u32.GetParent(self.root.winfo_id()) or self.root.winfo_id()

    def _apply_style(self):
        hwnd = self._hwnd()
        ex = u32.GetWindowLongW(hwnd, GWL_EXSTYLE) | WS_EX_TOOLWINDOW
        ex = (ex | WS_EX_TRANSPARENT) if self.click_through else (ex & ~WS_EX_TRANSPARENT)
        u32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex)
        u32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)

    def toggle_click(self):
        self.click_through = not self.click_through
        self._apply_style()

    def cycle_pos(self):
        self.pos_idx = (self.pos_idx + 1) % len(self.positions)
        x, y = self.positions[self.pos_idx]
        self.root.geometry(f"{W}x{self.H}+{x}+{y}")

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.music.stop()
        self.last = time.perf_counter()

    def restart(self):
        self.t = 0.0
        self.paused = False
        if self.axis.get("music"):
            self.music.stop()
        self.last = time.perf_counter()

    def toggle_music(self):
        if not self.axis.get("music"):
            self.show_toast("轴里没写 music，先 F11 加一行", 4)
            return
        if not self.music.open(self.axis["music"]):
            self.show_toast("音乐打不开（格式不支持？）", 4)
            return
        if self.music.playing:
            self.music.stop()
            self.show_toast("音乐已停止")
        else:
            self.paused = False
            self.music.play()
            self.show_toast("音乐开始 · 轴跟着走")

    def _write_pid(self):
        try:
            with open(os.path.join(HERE, "hud.pid"), "w") as fh:
                fh.write(str(os.getpid()))
        except Exception:
            pass

    def _clear_pid(self):
        try:
            p = os.path.join(HERE, "hud.pid")
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass

    def quit_app(self):
        self.music.close()
        self._clear_pid()
        self.root.destroy()
        raise SystemExit

    def poll_hotkeys(self):
        acts = {"f1": self.toggle_music, "f2": self.toggle_view,
                "f3": self.import_clipboard, "f4": lambda: self.reload_axis(),
                "f5": self.cycle_display,
                "f6": self.cycle_axis_file, "f7": self.cycle_pos,
                "f8": self.toggle_click, "f9": self.toggle_pause,
                "f10": self.restart, "f11": self.open_in_editor,
                "f12": self.quit_app}
        for name, vk in VK.items():
            down = bool(u32.GetAsyncKeyState(vk) & 0x8000)
            if down and not self.held[name]:
                self.held[name] = True
                acts[name]()
            elif not down:
                self.held[name] = False

    # ---------- 绘图工具 ----------
    def f(self, spec):
        key = tuple(spec)
        if key not in self._fonts:
            self._fonts[key] = tkfont.Font(family=spec[0], size=spec[1],
                                           weight=spec[2] if len(spec) > 2 else "normal")
        return self._fonts[key]

    def tw(self, text, spec):
        return self.f(spec).measure(text)

    def rrect(self, x0, y0, x1, y1, r, fill, outline="", width=1):
        x1 = x0 + max(3, x1 - x0)
        y1 = y0 + max(3, y1 - y0)
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
               x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
               x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.cv.create_polygon(pts, smooth=True, splinesteps=6,
                                      fill=fill, outline=outline, width=width)

    @staticmethod
    def blend(hexcolor, alpha, base=(10, 13, 18)):
        h = hexcolor.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = alpha / 255.0
        return "#%02x%02x%02x" % (int(r * a + base[0] * (1 - a)),
                                  int(g * a + base[1] * (1 - a)),
                                  int(b * a + base[2] * (1 - a)))

    def txt(self, x, y, **kw):
        """统一文字出口：非暗板模式下加一层黑描边，压在游戏画面上也能看清。"""
        if getattr(self, "sh", ""):
            kw2 = dict(kw)
            kw2["fill"] = self.sh
            self.cv.create_text(x + 1, y + 1, **kw2)
        return self.cv.create_text(x, y, **kw)

    # ---------- 图标包（icons 文件夹） ----------
    def _icon_paths(self, typ, op):
        base = os.path.join(HERE, "icons")
        out = []
        if op:
            out.append(os.path.join(base, op + "_" + typ + ".png"))
            out.append(os.path.join(base, op + ".png"))
        out.append(os.path.join(base, typ + ".png"))
        return out

    def pic(self, cx, cy, typ, color, size=14, op=None):
        """icons 里有图就用图，没有就退回矢量图标。"""
        for path in self._icon_paths(typ, op):
            if not os.path.exists(path):
                continue
            key = (path, size)
            if key not in self._img_cache:
                try:
                    raw = tk.PhotoImage(file=path)
                    k = max(1, int(round(max(1, raw.width()) / size)))
                    self._img_cache[key] = raw.subsample(k) if k > 1 else raw
                except Exception:
                    self._img_cache[key] = False
            img = self._img_cache[key]
            if img:
                self.cv.create_image(cx, cy, image=img)
                return True
        self.icon(cx, cy, typ, color, max(4.0, size / 2.6))
        return False

    def icon(self, cx, cy, typ, color, r=5.4):
        cv = self.cv
        if typ == "skill":
            pts = [(cx + r * math.cos(a), cy + r * math.sin(a))
                   for a in [i * math.pi / 3 for i in range(6)]]
            cv.create_polygon(pts, fill="", outline=color, width=1.2)
            cv.create_oval(cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4, fill=color, outline="")
        elif typ == "chain":
            cv.create_oval(cx - r, cy - r * 0.62, cx + r * 0.2, cy + r * 0.62,
                           outline=color, width=1.2)
            cv.create_oval(cx - r * 0.2, cy - r * 0.62, cx + r, cy + r * 0.62,
                           outline=color, width=1.2)
        elif typ == "ult":
            s = r * 0.34
            cv.create_polygon([cx, cy - r, cx + s, cy - s, cx + r, cy, cx + s, cy + s,
                               cx, cy + r, cx - s, cy + s, cx - r, cy, cx - s, cy - s],
                              fill=color, outline="")
        elif typ == "mark":
            for i in range(8):
                a = i * math.pi / 4
                cv.create_line(cx + math.cos(a) * 1.6, cy + math.sin(a) * 1.6,
                               cx + math.cos(a) * r, cy + math.sin(a) * r,
                               fill=color, width=1.3)
            cv.create_oval(cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3, fill=color, outline="")
        elif typ == "exec":
            cv.create_oval(cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72,
                           outline=color, width=1.2)
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                cv.create_line(cx + dx * r * 0.72, cy + dy * r * 0.72,
                               cx + dx * r * 1.05, cy + dy * r * 1.05, fill=color, width=1.3)
        elif typ == "dodge":
            for ox in (-2.6, 1.4):
                cv.create_line(cx + ox, cy - r * 0.8, cx + ox + r * 0.8, cy,
                               cx + ox, cy + r * 0.8, fill=color, width=1.3)
        elif typ == "buff":
            cv.create_arc(cx - r, cy - r, cx + r, cy + r, start=40, extent=280,
                          style="arc", outline=color, width=1.4)
            cv.create_oval(cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5, fill=color, outline="")
        else:
            for ox in (-2.4, 2.4):
                cv.create_line(cx + ox - 1.2, cy + r * 0.8, cx + ox + 1.2, cy - r * 0.8,
                               fill=color, width=1.3)

    def badge(self, cx, cy, text, color, r=10):
        if not text:
            return
        cv = self.cv
        cv.create_oval(cx - r, cy - r, cx + r, cy + r,
                       fill=self.blend(color, 60), outline=color, width=1.3)
        self.txt(cx, cy, text=text, fill="#ffffff",
                       font=(FONT, 9 if len(text) <= 2 else 7, "bold"))

    # ---------- 顶栏 ----------
    def draw_header(self, lanes_bot):
        cv, t, axis = self.cv, self.t, self.axis
        dur = axis["duration"]
        phase = next(((a, b, c, n) for a, b, c, n in axis.get("phases") or []
                      if a <= t < b), None)
        chip = phase[3] if phase else (axis["title"] or "技能轴")
        col = phase[2] if phase else "#e8a33d"
        cw = self.tw(chip, (FONT, 11, "bold")) + 26
        self.rrect(PAD, 10, PAD + cw, 40, 8, "#131a24", self.blend(col, 200), 1)
        self.rrect(PAD + 2, 12, PAD + 7, 38, 3, col)
        self.txt(PAD + 15, 25, text=chip, anchor="w", fill=col,
                       font=(FONT, 11, "bold"))

        nxt = next((q for q in self.notes if q["t"] >= t - 0.05), None)
        bx = PAD + cw + 18
        if nxt:
            dt = max(0.0, nxt["t"] - t)
            big = f'{nxt["op"]} · {nxt["label"]}'
            self.txt(bx, 25, text=big, anchor="w", fill="#f2f6fc", font=F_BIG)
            bx += self.tw(big, F_BIG) + 10
            if nxt["badge"]:
                self.badge(bx + 12, 25, nxt["badge"], NOTE[nxt["typ"]][1], 12)
                bx += 30
            bx += 8
            lab = f"{dt:4.1f}s"
            lw = self.tw(lab, (FONT, 12, "bold")) + 22
            self.rrect(bx, 12, bx + lw, 38, 7, "#152219", "#4fd18b", 1)
            self.txt(bx + lw / 2, 25, text=lab, fill="#9fe8bf",
                           font=(FONT, 12, "bold"))
        else:
            self.txt(bx, 25, text="一轮结束 · 归零", anchor="w",
                           fill="#76808f", font=F_BIG)

        tim = f"{t:5.1f} / {dur:g}s"
        self.txt(W - PAD, 14, text=tim, anchor="e", fill="#dbe4f0",
                       font=(FONT, 12, "bold"))
        mtag = "♪ 音乐" if (axis.get("music") and self.music.playing) else (
            "♪ 待机" if axis.get("music") else "")
        if mtag:
            self.txt(W - PAD, 33, text=mtag, anchor="e",
                           fill="#7fbf8f" if self.music.playing else "#4b5566", font=F_XS)
        else:
            self.txt(W - PAD, 33, text=f"{self._view()} · F2 切换", anchor="e",
                           fill="#4b5566", font=F_XS)

    def draw_footer(self, lanes_bot):
        cv = self.cv
        hint = "F1 音乐 · F2 视图 · F3 导入链接 · F4 重载 · F5 透明度 · F6 换轴 · F7 位置 · F8 穿透 · F9 暂停 · F10 归零 · F11 编辑 · F12 退出"
        self.txt(W - PAD, self.H - 8, text=hint, anchor="e", fill="#39414f", font=F_XS)
        left = os.path.basename(self.path)
        self.txt(PAD + 2, self.H - 8, text=left, anchor="w", fill="#4b5566", font=F_XS)
        if self.axis.get("title"):
            self.txt(PAD + 8 + self.tw(left, F_XS), self.H - 8,
                           text="｜ " + self.axis["title"], anchor="w",
                           fill="#39414f", font=F_XS)

    def draw_status(self):
        cv = self.cv
        now = time.perf_counter()
        if self.err:
            self.rrect(PAD, self.H - 34, PAD + 470, self.H - 16, 6, "#2a1214", "#e0533d", 1)
            self.txt(PAD + 8, self.H - 25, text="轴文件错误：" + self.err[:36],
                           anchor="w", fill="#ff9e90", font=F_XS)
        elif self.toast and now < self.toast_until:
            self.rrect(PAD, self.H - 34, PAD + 320, self.H - 16, 6, "#12201a", "#4fd18b", 1)
            self.txt(PAD + 8, self.H - 25, text=self.toast[:36], anchor="w",
                           fill="#9fe8bf", font=F_XS)

    def draw_overlay(self, lanes_bot):
        cv = self.cv
        if self.countdown > 0:
            self.rrect(W / 2 - 150, self.H / 2 - 50, W / 2 + 150, self.H / 2 + 50, 14,
                       "#0a0d12", "#e8a33d", 2)
            num = str(int(self.countdown) + 1) if self.countdown > 0.25 else "GO"
            self.txt(W / 2, self.H / 2 - 14, text=num, fill="#e8a33d",
                           font=(FONT, 26, "bold"))
            self.txt(W / 2, self.H / 2 + 22, text="切回游戏 · 0s 起手",
                           fill="#8a93a3", font=(FONT, 10))
        elif self.paused:
            self.txt(W / 2, (LANE_TOP + lanes_bot) / 2, text="⏸ 已暂停（F9 继续）",
                           fill="#7d8798", font=(FONT, 13, "bold"))

    # ---------- 视图：车道 ----------
    def draw_lanes(self):
        cv, t, axis = self.cv, self.t, self.axis
        n = len(axis["lanes"])
        lanes_bot = LANE_TOP + n * (LANE_H + LANE_GAP) - LANE_GAP

        x = HEAD_PLAY - (t % 5) * PPS
        while x < LANE_R + 60:
            if LANE_L <= x <= LANE_R:
                cv.create_line(x, LANE_TOP - 6, x, lanes_bot + 6, fill="#151c27")
            x += 5 * PPS

        panel = (self.mode == "panel")
        focus = (self.mode == "focus")
        fw = getattr(self, "focus_win", 3.0)
        if focus:
            # 焦点窗口的两条边界线
            for sgn in (-1, 1):
                gx = HEAD_PLAY + sgn * fw * PPS
                if LANE_L < gx < LANE_R:
                    cv.create_line(gx, LANE_TOP - 10, gx, lanes_bot + 8,
                                   fill="#3a2a12")
                    self.txt(gx, LANE_TOP - 16, text=f"{'+' if sgn > 0 else '−'}{fw:g}s",
                             anchor="center" if sgn < 0 else "center",
                             fill="#8a6a33", font=F_XS)
        for a2, b2, c2 in (axis.get("windows") or []) if panel else []:
            xa = max(LANE_L, HEAD_PLAY + (a2 - t) * PPS)
            xb = min(LANE_R, HEAD_PLAY + (b2 - t) * PPS)
            if xb > xa:
                cv.create_rectangle(xa, LANE_TOP - 6, xb, lanes_bot + 6,
                                    fill=self.blend(c2, 20), outline="")

        for i, ln in enumerate(axis["lanes"]):
            y = LANE_TOP + i * (LANE_H + LANE_GAP)
            if panel:
                cv.create_rectangle(LANE_L, y, LANE_R, y + LANE_H,
                                    fill="#0e131b", outline="#161d28")
            else:
                cv.create_line(LANE_L, y + LANE_H, LANE_R, y + LANE_H,
                               fill="#26303f")

        for q in self.notes:
            if focus and abs(q["t"] - t) > fw:
                continue
            x = HEAD_PLAY + (q["t"] - t) * PPS
            tw_ = self.tw(q["label"], F_NOTE)
            wid = 21 + tw_ + 11
            if panel:
                if x - wid / 2 < LANE_L or x - wid / 2 > LANE_R:
                    continue
            else:
                if x - wid / 2 <= LANE_L or x + wid / 2 >= LANE_R:
                    continue
            y = LANE_TOP + q["lane"] * (LANE_H + LANE_GAP)
            fill, edge, fg = NOTE[q["typ"]]
            x0, x1 = x - wid / 2, x + wid / 2
            hit = abs(q["t"] - t) < 0.15
            if hit:
                self.rrect(x0 - 7, y - 4, x1 + 7, y + LANE_H + 4, 11, self.blend(edge, 38))
                self.rrect(x0 - 3, y - 1, x1 + 3, y + LANE_H + 1, 9, self.blend(edge, 95))
            self.rrect(x0, y + 6, x1, y + LANE_H - 6, 7, fill, edge, 1)
            self.pic(x0 + 12, y + LANE_H / 2, q["typ"], edge, 16, q["op"])
            self.txt(x0 + 21, y + LANE_H / 2, text=q["label"], anchor="w",
                           fill="#ffffff" if hit else fg, font=F_NOTE)

        if panel:
            cv.create_rectangle(0, LANE_TOP - 8, LANE_L, lanes_bot + 8, fill="#0a0d12", outline="")
            cv.create_rectangle(LANE_R, LANE_TOP - 8, W, lanes_bot + 8, fill="#0a0d12", outline="")
        for i, ln in enumerate(axis["lanes"]):
            y = LANE_TOP + i * (LANE_H + LANE_GAP)
            self.badge(PAD + 11, y + LANE_H / 2, axis["keys"][i] if i < len(axis["keys"]) else str(i + 1),
                       ln["color"], 9)
            self.txt(PAD + 26, y + LANE_H / 2 - 8, text=ln["name"], anchor="w",
                           fill=ln["color"], font=F_LANE)
            self.txt(PAD + 26, y + LANE_H / 2 + 8, text=ln["role"], anchor="w",
                           fill="#5b6577", font=F_ROLE)
        cv.create_line(LANE_L - 1, LANE_TOP - 6, LANE_L - 1, lanes_bot + 6, fill="#1a2230")

        cv.create_line(HEAD_PLAY, LANE_TOP - 10, HEAD_PLAY, lanes_bot + 10,
                       fill="#e8a33d", width=2)
        cv.create_polygon(HEAD_PLAY - 7, LANE_TOP - 12, HEAD_PLAY + 7, LANE_TOP - 12,
                          HEAD_PLAY, LANE_TOP - 3, fill="#e8a33d", outline="")

        by = lanes_bot + 18
        cv.create_line(LANE_L, by - 6, LANE_R, by - 6, fill="#151c27")
        self.txt(PAD + 2, by + 10, text="接下来", anchor="w", fill="#5b6577",
                       font=(FONT, 9, "bold"))
        qx = LANE_L
        for q in [z for z in self.notes if z["t"] >= t][:5]:
            lab = f'{q["t"] - t:4.1f}s  {q["op"]}·{q["label"]}'
            w = self.tw(lab, F_XS) + 36
            if qx + w > LANE_R:
                break
            self.rrect(qx, by - 1, qx + w, by + 19, 6,
                       "#111823" if self.mode != "clear" else "", NOTE[q["typ"]][1], 1)
            self.badge(qx + 11, by + 9, q["badge"], NOTE[q["typ"]][1], 8)
            self.txt(qx + 24, by + 9, text=lab, anchor="w", fill="#b8c2d2", font=F_XS)
            qx += w + 7

    # ---------- 视图：卡片 ----------
    def draw_cards(self):
        cv, t, axis = self.cv, self.t, self.axis
        top, bot = 58, self.H - 40
        mid = (top + bot) / 2
        fw = getattr(self, "focus_win", 3.0)
        focus = (self.mode == "focus")
        pool = [q for q in self.notes if (not focus) or abs(q["t"] - t) <= fw]
        upcoming = [q for q in pool if q["t"] >= t - 0.02]
        cur = upcoming[0] if upcoming else None
        rest = upcoming[1:5]

        # 当前步大卡
        cx0, cy0 = PAD, mid - 66
        cw, ch = 300, 132
        if cur:
            fill, edge, fg = NOTE[cur["typ"]]
            pulse = 1.0
            if axis.get("bpm"):
                sec = 60.0 / axis["bpm"]
                pulse = 1.0 + 0.25 * max(0.0, 1 - ((t % sec) / sec))
            self.rrect(cx0 - 2, cy0 - 2, cx0 + cw + 2, cy0 + ch + 2, 14,
                       self.blend(edge, int(70 * pulse)))
            self.rrect(cx0, cy0, cx0 + cw, cy0 + ch, 12,
                       "#101823" if self.mode != "clear" else "", edge, 2)
            self.badge(cx0 + 34, cy0 + 34, cur["badge"], edge, 20)
            self.txt(cx0 + 64, cy0 + 22, text=cur["op"], anchor="w",
                           fill="#f2f6fc", font=(FONT, 15, "bold"))
            self.pic(cx0 + 36, cy0 + 78, cur["typ"], edge, 32, cur["op"])
            self.txt(cx0 + 52, cy0 + 78, text=cur["label"], anchor="w",
                           fill=fg, font=(FONT, 17, "bold"))
            left = cur["t"] - t
            self.txt(cx0 + 20, cy0 + ch - 22,
                           text=f"NOW · 还剩 {left:4.1f}s", anchor="w",
                           fill="#e8a33d" if left < 0.35 else "#6b7686",
                           font=(FONT, 10, "bold"))
        else:
            self.rrect(cx0, cy0, cx0 + cw, cy0 + ch, 12, "#101823", "#2a3342", 1.5)
            self.txt(cx0 + cw / 2, mid, text="一轮结束", fill="#76808f",
                           font=(FONT, 15, "bold"))

        # 后续小卡
        sx = cx0 + cw + 16
        sw = (LANE_R - sx - 3 * 10) / 4
        for i, q in enumerate(rest):
            x0 = sx + i * (sw + 10)
            y0 = mid - 50
            fill, edge, fg = NOTE[q["typ"]]
            self.rrect(x0, y0, x0 + sw, y0 + 100, 10,
                       "#0f1620" if self.mode != "clear" else "", NOTE[q["typ"]][1], 1)
            self.badge(x0 + 22, y0 + 24, q["badge"], edge, 12)
            self.txt(x0 + 40, y0 + 18, text=q["op"][:5], anchor="w",
                           fill="#c9d3e1", font=(FONT, 10, "bold"))
            self.pic(x0 + 16, y0 + 62, q["typ"], edge, 16, q["op"])
            self.txt(x0 + 24, y0 + 62, text=q["label"], anchor="w", fill=fg,
                           font=(FONT, 10, "bold"))
            self.txt(x0 + 12, y0 + 86, text=f'{q["t"] - t:4.1f}s', anchor="w",
                           fill="#6b7686", font=(FONT, 9))

        # 步进进度（细条贴在底部）
        if cur:
            nxt = rest[0]["t"] if rest else axis["duration"]
            span = max(0.001, nxt - cur["t"])
            frac = min(1.0, max(0.0, (t - cur["t"]) / span))
            cv.create_rectangle(PAD, bot + 4, LANE_R, bot + 7, fill="#141b25", outline="")
            cv.create_rectangle(PAD, bot + 4, PAD + (LANE_R - PAD) * frac, bot + 7,
                                fill=NOTE[cur["typ"]][1], outline="")

    # ---------- 主绘制 ----------
    def draw(self):
        cv = self.cv
        cv.delete("all")
        if self.mode == "panel":
            self.rrect(0, 0, W, self.H, 10, "#0a0d12", "#1e2734", 1)
        if self._view() == "cards":
            self.draw_header(self.H - 40)
            self.draw_cards()
            self.draw_footer(self.H - 40)
            self.draw_status()
            self.draw_overlay(self.H - 40)
        else:
            n = len(self.axis["lanes"])
            lanes_bot = LANE_TOP + n * (LANE_H + LANE_GAP) - LANE_GAP
            self.draw_header(lanes_bot)
            self.draw_lanes()
            self.draw_footer(lanes_bot)
            self.draw_status()
            self.draw_overlay(lanes_bot)

    # ---------- 循环 ----------
    def tick(self):
        self.poll_hotkeys()
        now = time.perf_counter()
        if now > self._next_watch:
            self._next_watch = now + 1.0
            self.rescan()
        dt = min(0.2, now - self.last)
        self.last = now
        dur = self.axis["duration"]
        if self.countdown > 0:
            self.countdown -= dt
        elif not self.paused:
            if self.axis.get("music") and self.music.playing:
                p = self.music.pos()
                if p is not None:
                    self.t = p - float(self.axis.get("offset") or 0)
                    if self.t < 0:
                        self.t = 0.0
            else:
                self.t += dt
                if self.t >= dur:
                    self.t -= dur
            if self.sound:
                for q in self.notes:
                    if abs(q["t"] - self.t) < dt:
                        try:
                            import winsound
                            winsound.Beep(1180 if q["typ"] in ("ult", "exec") else 880, 25)
                        except Exception:
                            pass
                        break
        self.draw()
        self.root.after(30, self.tick)


def grab(hud, out):
    r = hud.root
    r.deiconify()
    r.lift()
    r.update()
    time.sleep(0.5)
    r.update()
    hwnd = hud._hwnd()
    gdi = ctypes.windll.gdi32
    hdc = u32.GetWindowDC(hwnd)
    mdc = gdi.CreateCompatibleDC(hdc)
    bmp = gdi.CreateCompatibleBitmap(hdc, W, hud.H)
    gdi.SelectObject(mdc, bmp)
    u32.PrintWindow(hwnd, mdc, 2)

    class BMI(ctypes.Structure):
        _fields_ = [("biSize", ctypes.c_ulong), ("biWidth", ctypes.c_long),
                    ("biHeight", ctypes.c_long), ("biPlanes", ctypes.c_ushort),
                    ("biBitCount", ctypes.c_ushort), ("biCompression", ctypes.c_ulong),
                    ("biSizeImage", ctypes.c_ulong), ("biXPelsPerMeter", ctypes.c_long),
                    ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", ctypes.c_ulong),
                    ("biClrImportant", ctypes.c_ulong)]

    bi = BMI()
    bi.biSize = ctypes.sizeof(BMI)
    bi.biWidth, bi.biHeight = W, -hud.H
    bi.biPlanes, bi.biBitCount, bi.biCompression = 1, 32, 0
    buf = ctypes.create_string_buffer(W * hud.H * 4)
    gdi.GetDIBits(mdc, bmp, 0, hud.H, buf, ctypes.byref(bi), 0)
    from PIL import Image
    img = Image.frombuffer("RGBA", (W, hud.H), buf, "raw", "BGRA", 0, 1).convert("RGB")
    img.save(out)
    print("preview:", out, img.size)
    r.destroy()


def selftest(at=13.0, view=None, out=r"E:\DSH\endfield_hud_preview.png"):
    grab(Hud(selftest=True, at=at, view=view), out)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        i = sys.argv.index("--selftest")
        at = float(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 13.0
        v = None
        if "--view" in sys.argv:
            v = sys.argv[sys.argv.index("--view") + 1]
        selftest(at, v)
    else:
        Hud(path=sys.argv[1] if len(sys.argv) > 1 else None).root.mainloop()














