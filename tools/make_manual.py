# -*- coding: utf-8 -*-
"""生成《终末地 技能轴悬浮条 · 使用说明》docx"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

CN = "微软雅黑"
MONO = "Consolas"
ACCENT = RGBColor(0xB0, 0x6A, 0x12)
GREY = RGBColor(0x66, 0x6E, 0x7C)
INK = RGBColor(0x1A, 0x1E, 0x25)

doc = Document()

# ---------- 基础样式 ----------
st = doc.styles["Normal"]
st.font.name = CN
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
st.paragraph_format.line_spacing = 1.35
st.paragraph_format.space_after = Pt(4)

for name, size, color in (("Title", 26, INK), ("Heading 1", 16, ACCENT),
                          ("Heading 2", 13, INK), ("Heading 3", 11.5, INK)):
    s = doc.styles[name]
    s.font.name = CN
    s.font.size = Pt(size)
    s.font.color.rgb = color
    s.font.bold = True
    s.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    s.paragraph_format.space_before = Pt(10 if name != "Title" else 0)
    s.paragraph_format.space_after = Pt(6)

sec = doc.sections[0]
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)


def shade(par, hexcolor):
    pPr = par._p.get_or_add_pPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcolor)
    pPr.append(sh)


def code(text):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        shade(p, "F2F3F5")
        r = p.add_run(line if line else " ")
        r.font.name = MONO
        r.font.size = Pt(9)
        r.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def para(text, bold_prefix=None, size=10.5, color=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
        r.font.size = Pt(size)
    r = p.add_run(text)
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    return p


def bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(text)
    return p


def note(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    r = p.add_run("提示｜" + text)
    r.font.size = Pt(9.5)
    r.font.color.rgb = GREY
    return p


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.name = CN
        r.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(v))
            r.font.size = Pt(9.5)
            r.font.name = CN
            r.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def pic(path, width=15.4, caption=None):
    doc.add_picture(path, width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(caption)
        r.font.size = Pt(9)
        r.font.color.rgb = GREY


# ================= 封面 =================
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(40)
r = p.add_run("终末地  技能轴悬浮条")
r.font.size = Pt(30)
r.bold = True
r.font.name = CN
r.element.rPr.rFonts.set(qn("w:eastAsia"), CN)

p = doc.add_paragraph()
r = p.add_run("使用说明  ·  测试版 v1.0")
r.font.size = Pt(15)
r.font.color.rgb = ACCENT

p = doc.add_paragraph()
r = p.add_run("把「这一轮技能该什么时候按」做成一条一直浮在游戏画面上的时间轴。")
r.font.size = Pt(11)
r.font.color.rgb = GREY

doc.add_paragraph()
pic(r"E:\DSH\demo_icons_lanes.png", 15.6, "车道视图（默认）")
pic(r"E:\DSH\icon_sheet.png", 11.2,
    "内置的 8 个技能图标：atk / skill / chain / ult / dodge / exec / mark / buff（可替换）")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
r = p.add_run("测试重点：装得起来吗、看得清吗、挡住了多少画面、轴准不准。\n"
              "第 9 节有一张勾选清单，照着点一遍就行。")
r.font.size = Pt(10)
r.font.color.rgb = INK
shade(p, "FBF3E4")

doc.add_page_break()

# ================= 1 =================
doc.add_heading("1  这是什么", level=1)
para("一个常驻置顶的小悬浮条，把一轮战斗的技能顺序与时间点画成时间轴，实时跟着你走。")
bullet("四条轨道对应队伍里的四个干员，左边圆形数字是键位号位（1/2/3/4）。")
bullet("中间一条橙色竖线是 NOW，技能芯片从右往左滑过它。")
bullet("抬头一行大字直接告诉你：下一个是谁的什么技能、还剩几秒。")
bullet("默认没有底板（半透），只留芯片和文字，压在游戏画面上不挡视野。")
note("它只负责「提示」，不会替你按键，也不会读游戏内存。")

# ================= 2 =================
doc.add_heading("2  30 秒上手", level=1)
steps = [
    ("①  安装　", "双击「终末地技能轴_安装程序.exe」。弹出「Windows 已保护你的电脑」时点「更多信息 → 仍要运行」。"),
    ("②  启动　", "桌面会多一个「终末地技能轴」图标，双击打开。"),
    ("③  对齐　", "悬浮条上出现 3-2-1 倒计时，这时切回游戏。"),
    ("④  起手　", "数到 0 的瞬间按第一个技能（这套轴是梨诺的战技），轴就和你的节奏对齐了。"),
    ("⑤  微调　", "F9 暂停、F10 归零重来、F5 换透明度、F7 换个角落。"),
]
for k, v in steps:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(k)
    r.bold = True
    r.font.color.rgb = ACCENT
    p.add_run(v)

# ================= 3 =================
doc.add_heading("3  界面怎么看", level=1)
pic(r"E:\DSH\demo_icons_cards.png", 16.0, "卡片视图：当前步放大、后面排队、徽章上有进度环")
bullet("左边圆形数字 = 该干员的战技键位；芯片上的 E 是连携、⇧ 是终结技修饰键。", "键位：")
bullet("芯片颜色区分类型——战技青、连携橙、终结紫、印记爆发橙红、处决红。", "配色：")
bullet("底部一行是「接下来 5 步」，带相对秒数。", "队列：")

# ================= 4 =================
doc.add_heading("4  四种显示模式（F5 循环切换）", level=1)
table(["模式", "效果", "适合"],
      [["半透  glass", "没有底板，内容半透明，背景隐约透出", "默认，大多数时候用这个"],
       ["纯透明  clear", "背景完全透出，只剩芯片和小图标", "画面亮、需要最少遮挡时"],
       ["焦点  focus", "只显示 NOW 前后各 3 秒的芯片，其余全隐", "正式打本，挡视野最小"],
       ["暗板  panel", "深色底板，对比最强", "录屏、教学、看不懂的时候"]],
      widths=[3.2, 7.6, 4.6])
pic(r"E:\DSH\demo_focus.png", 16.0, "焦点模式：只有 NOW 附近的一小簇芯片")
para("想固定用某一档，在 axis.txt 里写 display focus；焦点模式的窗口宽度用 focus 3 调整（前后各 3 秒）。",
     bold_prefix="固定：")

# ================= 5 =================
doc.add_heading("5  热键（切进游戏也生效）", level=1)
table(["键", "作用", "备注"],
      [["F1", "音乐播放 / 停止", "音游模式，需要 axis.txt 里写 music 路径"],
       ["F2", "切换视图：车道 / 卡片", ""],
       ["F3", "从剪贴板导入分享链接", "复制 endfield-axis: 开头的链接后按"],
       ["F4", "立即重载轴", "改完 axis.txt 不用等自动重载"],
       ["F5", "切换显示模式", "半透 → 纯透明 → 焦点 → 暗板"],
       ["F6", "切换同目录其他轴文件", "多套轴轮换"],
       ["F7", "换位置（四个角轮换）", "挡住血条就换一个角"],
       ["F8", "点击穿透开关", "默认开，鼠标不会被挡"],
       ["F9", "暂停 / 继续", "看轴、截图、讲解时用"],
       ["F10", "回到 0s 重新对齐", "打乱了就按这个"],
       ["F11", "用记事本打开轴文件", ""],
       ["F12", "退出", "没有任务栏图标，只能按它关"]],
      widths=[1.6, 5.6, 8.2])

# ================= 6 =================
doc.add_heading("6  可视化排轴器（推荐先用这个）", level=1)
para("开始菜单 →「终末地排轴器」，会弹出一个网页界面（本地跑的，不联网）。"
     "它和悬浮条共用同一个 axis.txt：这边一保存，悬浮条约 1 秒自动变。")

para("界面分三块：", bold_prefix="")
bullet("左边：队伍与键位。点「＋ 添加」加干员，圆形数字是它的号位键。", "① ")
bullet("中间：时间轴。从右边把技能卡拖进来，卡片之间会出现「＋」缝，松开就插在那里；"
       "按住卡片还能左右拖动排序，鼠标移上去点左上角 × 删除。", "② ")
bullet("右边：技能面板（战技/连携/终结/普攻/闪避/处决/印记/姿态）+ 节奏参数"
       "（每步秒数、BPM、起点偏移、显示模式、焦点窗口）。", "③ ")

para("常用操作", bold_prefix="")
code("""
拖动卡片            调整顺序
点右边的技能卡       追加到末尾
拖技能卡到「＋」缝    插到指定位置
Ctrl + S            保存（也可以点右上角按钮）
导出分享链接         生成 endfield-axis: 链接，发给别人
导入链接             粘贴别人的链接，直接变成一条轴
重新载入             从 axis.txt 重新读，撤销这次改动
""")
note("排轴器只改 axis.txt，不改别的；关掉网页和黑窗口就退出了，悬浮条不受影响。")
para("时间怎么算：第 i 步的时间 = 起点偏移 + i × 每步秒数。每步秒数留空、只填 BPM 时，"
     "一步 = 一拍（60 ÷ BPM 秒）。想要「一拍两步」这种密度，直接把每步秒数填成半拍更方便。",
     color=GREY, size=9.5)

# ================= 6 =================
doc.add_heading("7  改轴", level=1)
para("轴就是一个文本文件，装在安装目录里（%LOCALAPPDATA%\\EndfieldAxisHUD\\axis.txt）。"
     "按 F11 直接打开编辑，存盘后约 1 秒自动重载，不用重启。")
para("写法一：直接给时间（秒）", bold_prefix="")
code("""
lane 提弗洛斯 #5e92d6 物理 · 印记破甲
2.0  战技
4.2  印记爆发
lane 小刻 #f0a75a 主控 · 自然爆发
13.0 战技
15.0 连携技
""")
para("写法二：只写顺序，用 step 排时间（更像排轴器）", bold_prefix="")
code("""
team 小刻 诀 提弗洛斯 梨诺
step 0.9
step 小刻 战技
step 诀 战技
step 小刻 连携
""")
para("可选配置行", bold_prefix="")
code("""
bpm 128            # 音游模式的速度
offset 0.4         # 音乐起点偏移（秒）
music D:\\music\\a.mp3
display focus      # panel / glass / clear / focus
focus 3            # 焦点模式前后秒数
keys 1 2 3 4       # 四个干员的键位徽章
keyCombo E
keyUltMod ⇧
""")
note("技能类型（skill/chain/ult/…）可以省略，程序会按名字里的关键字自动判断：战技、连携、终结、印记、处决、闪避、姿态、普攻。")

# ================= 7 =================
doc.add_heading("8  换图标", level=1)
para("安装目录下的 icons 文件夹，把 PNG 丢进去就会自动替换，没放就退回内置图标。命名优先级：")
code("""
干员名_类型.png    例 小刻_ult.png    只换小刻的终结技
干员名.png         例 提弗洛斯.png    换这名干员所有技能
类型.png           例 skill.png       换所有同类型技能

类型只有：atk  skill  chain  ult  dodge  exec  mark  buff
""")
para("建议 64px 正方形、透明背景 PNG。最省事的做法是游戏里截图，把技能按钮裁成正方形存下来改名。")

# ================= 8 =================
doc.add_heading("9  测试清单（照着点一遍）", level=1)
para("麻烦测试时逐项过一下，有问题的直接在第 11 节模板里写清楚。", color=GREY, size=9.5)
checks = [
    "双击安装包能装完，桌面出现「终末地技能轴」快捷方式",
    "双击快捷方式能启动，出现悬浮条且有 3 秒倒计时",
    "倒计时结束后轴能正常走，芯片会从右往左滑过 NOW 线",
    "F5 四档显示模式都能切，切完不闪退、不缺内容",
    "F2 车道视图和卡片视图都能正常显示",
    "F9 暂停后时间停住，再按继续能接着走",
    "F7 能把悬浮条换到不挡血条/不挡技能键的位置",
    "F8 关闭穿透后能用鼠标点悬浮条，开启后鼠标能穿过它点到游戏",
    "改 axis.txt 存盘，1 秒内悬浮条自动更新",
    "F11 能用记事本打开轴文件",
    "（有 mp3 的话）F1 能让音乐播放，轴跟着音乐走",
    "重启电脑后，快捷方式和配置都还在；重装不会覆盖改过的轴",
    "开始菜单「终末地排轴器」能打开网页界面，能看到当前这条轴",
    "排轴器里拖一张技能卡进时间轴，保存后悬浮条约 1 秒内跟着变",
    "开始菜单「卸载 终末地技能轴」能一键清干净，axis.txt 自动备份到文档",
]
for i, c in enumerate(checks, 1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("□  ")
    r.font.size = Pt(12)
    p.add_run(c)

# ================= 9 =================
doc.add_heading("10  已知限制", level=1)
bullet("只做提示，不代按、不读内存、不注入游戏进程。")
bullet("Windows 独占（界面用 tkinter，音乐走系统 MCI）。")
bullet("mp3 依赖系统解码器，个别编码可能放不出；放不出时轴照走，只是没有音乐。")
bullet("轴里的时间是示意值，按攻略和机制推的，不是逐帧实测。")
bullet("安装包没有数字签名，可能被 SmartScreen 或杀软误报。")

# ================= 10 =================
doc.add_heading("11  怎么反馈", level=1)
para("把下面这段复制过去填，再配一张悬浮条的截图，我基本就能定位问题。")
code("""
【问题】一句话描述
【复现】1. ……  2. ……  3. ……
【期望】本来应该怎样
【截图】悬浮条 / 报错窗口
【环境】Windows 版本 · 显示器分辨率 · 缩放比例
【当前设置】模式（F5）· 视图（F2）· 是否音游模式
""")
para("如果轴本身不对（时间点或顺序），请把 axis.txt 的内容也一起发我。", color=GREY, size=9.5)

# ================= 11 =================
doc.add_heading("12  卸载（一键）", level=1)
para("三种入口，效果一样，都是自动的：")
bullet("开始菜单 →「卸载 终末地技能轴」", "① ")
bullet("设置 → 应用和功能 →「终末地技能轴」→ 卸载", "② ")
bullet("进程序目录双击 卸载.bat", "③ ")
para("它会自动做五件事：")
code("""
1  关掉正在运行的悬浮条
2  把 axis.txt 备份到 文档\\EndfieldAxisHUD_axis_backup.txt
3  删掉桌面和开始菜单的快捷方式
4  删掉「应用和功能」里的登记项
5  删掉程序目录
""")
note("没有后台服务、不常驻进程；卸载后除了一份轴文件备份，什么都不留。")

# ---------- 页脚 ----------
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run("终末地 技能轴悬浮条 · 使用说明 v1.0 · 测试版")
r.font.size = Pt(8)
r.font.color.rgb = GREY
r.font.name = CN
r.element.rPr.rFonts.set(qn("w:eastAsia"), CN)

out = r"E:\DSH\终末地技能轴_使用说明.docx"
doc.save(out)
print("saved:", out)


