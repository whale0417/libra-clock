# -*- coding: utf-8 -*-
"""生成 04-按键与显示模式.gif

按 R4/FW/libra.c 的按键状态机逐帧模拟：
  单击 → 亮屏约 10 s 后熄屏；双击 → 切换常显/节能；
  长按 ≥1.5 s 松开 → 调时(小时闪烁) → 单击加 1 → 再长按 → 调分 → 再长按 → 确认并清零秒。
动画中时间走速已加速（亮屏倒计时 4 倍、常显 2 倍），仅用于演示。

用法：  python tools/make_button_gif.py
输出：  04-按键与显示模式.gif（仓库根目录）
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 800, 360, 2          # 成品尺寸与超采样倍数
FPS = 8                         # 0.125 s / 帧
FONT, FONTB = r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"

BG = (9, 18, 36)
BOARD = (14, 27, 52)
GOLD = (170, 135, 70)
TXT = (228, 234, 242)
DIM = (128, 142, 168)
PAD = (40, 54, 84)
GREEN, BLUE, AMBER = (70, 235, 165), (85, 175, 255), (255, 170, 60)
CHIP = {"off": (DIM, (32, 40, 58)), "lit": (GREEN, (16, 52, 42)),
        "always": (BLUE, (14, 40, 70)), "edit": (AMBER, (62, 42, 14))}


def font(bold, size):
    return ImageFont.truetype(FONTB if bold else FONT, size * SS)


def pos(cx, cy, r, idx, total):
    a = math.radians(-90 + 360 * idx / total)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def dot(d, x, y, r, fill):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def glow(ov, x, y, color, core=2.4, halo=7.0):
    """在 RGBA 叠加层上画一颗点亮的 LED：外晕 + 本体 + 高光。"""
    for k, a in ((1.0, 70), (0.62, 150)):
        r = halo * k * SS
        dot(ov, x, y, r, color + (a,))
    dot(ov, x, y, core * SS, color + (255,))
    dot(ov, x - 0.6 * SS, y - 0.6 * SS, 0.7 * SS, (255, 255, 255, 230))


def wrap(text, n):
    return [text[i:i + n] for i in range(0, len(text), n)]


def draw_face(im, st, blink_on):
    d, cx, cy, R = ImageDraw.Draw(im), 185 * SS, 180 * SS, 160 * SS
    d.ellipse([cx - R - 16 * SS, cy - R - 16 * SS, cx + R + 16 * SS, cy + R + 16 * SS],
              fill=BOARD, outline=GOLD, width=2 * SS)
    # 三圈未点亮的焊盘
    for r, n in ((R, 60), (R * 37.5 / 43.5, 60), (R * 29.1 / 43.5, 12)):
        for i in range(n):
            x, y = pos(cx, cy, r, i, n)
            dot(d, x, y, 1.6 * SS, PAD)
    if not st["lit"]:
        f = font(True, 15)
        d.text((cx, cy - 12 * SS), "熄屏", fill=DIM, font=f, anchor="mm")
        return
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # R4：外圈 12 个绿色刻度常亮
    for h in range(12):
        x, y = pos(cx, cy, R, h, 12)
        glow(od, x, y, GREEN, core=1.9, halo=5.0)
    h, m, s = st["h"], st["m"], st["s"]
    x, y = pos(cx, cy, R, s, 60)                       # 秒点（调时期间熄灭）
    if st["edit"] == 0:
        glow(od, x, y, GREEN)
    if not (st["edit"] == 2 and not blink_on):         # 分点
        x, y = pos(cx, cy, R * 37.5 / 43.5, m, 60)
        glow(od, x, y, BLUE)
    if not (st["edit"] == 1 and not blink_on):         # 时点
        x, y = pos(cx, cy, R * 29.1 / 43.5, h % 12, 12)
        glow(od, x, y, AMBER)
    im.alpha_composite(ov) if im.mode == "RGBA" else im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    f = font(True, 16)
    d.text((cx, cy - 10 * SS), f"{h:02d}:{m:02d}", fill=TXT, font=f, anchor="mm")
    f = font(False, 11)
    d.text((cx, cy + 12 * SS), f"{s:02d} s" if st["edit"] == 0 else "调时中", fill=DIM, font=f, anchor="mm")


def draw_panel(im, st, frame_in_seg):
    d = ImageDraw.Draw(im)
    x0 = 400 * SS
    d.text((x0, 30 * SS), "按键与显示模式", fill=TXT, font=font(True, 22), anchor="lm")
    d.line([x0, 52 * SS, (W - 24) * SS, 52 * SS], fill=(60, 75, 100), width=SS)
    fg, bg = CHIP[st["chip"]]
    d.rounded_rectangle([x0, 66 * SS, x0 + 118 * SS, 92 * SS], radius=6 * SS, fill=bg, outline=fg, width=SS)
    d.text((x0 + 59 * SS, 79 * SS), st["chip_txt"], fill=fg, font=font(True, 14), anchor="mm")
    d.text((x0, 118 * SS), st["action"], fill=TXT, font=font(True, 24), anchor="lm")
    for i, line in enumerate(wrap(st["desc"], 23)[:2]):
        d.text((x0, (156 + i * 22) * SS), line, fill=DIM, font=font(False, 14), anchor="lm")
    # 亮屏倒计时条
    if st.get("countdown"):
        left = max(0, 10 * (1 - frame_in_seg / st["countdown"]))
        d.rounded_rectangle([x0, 206 * SS, x0 + 360 * SS, 214 * SS], radius=4 * SS, fill=(30, 44, 70))
        if left > 0:
            d.rounded_rectangle([x0, 206 * SS, x0 + 360 * SS * left / 10, 214 * SS], radius=4 * SS, fill=GREEN)
        d.text((x0, 226 * SS), f"熄屏倒计时 {left:3.0f} s", fill=DIM, font=font(False, 12), anchor="lm")
    # 按键示意
    bx, by, br = 426 * SS, 300 * SS, 20 * SS
    btn = st.get("btn")
    if btn == "press":
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=GREEN, outline=TXT, width=SS)
    elif btn == "hold":
        p = min(1.0, frame_in_seg / 11)
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=AMBER, outline=TXT, width=SS)
        d.arc([bx - br - 6 * SS, by - br - 6 * SS, bx + br + 6 * SS, by + br + 6 * SS],
              -90, -90 + 360 * p, fill=AMBER, width=3 * SS)
    else:
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(26, 38, 62), outline=DIM, width=SS)
    label = {"press": "按下", "hold": f"按住 {frame_in_seg / 8:.3f} s / 1.5 s"}.get(btn, "松开")
    d.text((bx + 32 * SS, by - 10 * SS), "按键 SW1", fill=TXT, font=font(True, 13), anchor="lm")
    d.text((bx + 32 * SS, by + 10 * SS), label, fill=DIM, font=font(False, 12), anchor="lm")


# ---------------------------------------------------------------- 时间线
# (帧数, 状态)   inc: 段首执行的小时/分钟加一；reset: 段首秒清零；adv: 每隔几帧走 1 秒
SEGS = [
    (16, dict(lit=False, chip="off", chip_txt="节能模式", action="熄屏待机",
              desc="上电默认节能，灯全灭，RTC 持续走时。")),
    (1, dict(lit=False, chip="off", chip_txt="节能模式", action="单击", btn="press",
             desc="按下并松开（< 1.5 s）。")),
    (20, dict(lit=True, chip="lit", chip_txt="亮屏 10 s", action="单击 · 亮屏", countdown=20, adv=2,
              desc="三圈灯亮起，约 10 秒无操作自动熄屏。动画已加速。")),
    (3, dict(lit=False, chip="off", chip_txt="节能模式", action="10 秒到 · 自动熄屏",
             desc="回到节能模式。")),
    (1, dict(lit=False, chip="off", chip_txt="节能模式", action="双击 · 第 1 下", btn="press",
             desc="两次单击间隔需小于 0.45 s。")),
    (1, dict(lit=True, chip="lit", chip_txt="亮屏 10 s", action="双击 · 第 1 下",
             desc="松开后先亮屏。")),
    (1, dict(lit=True, chip="lit", chip_txt="亮屏 10 s", action="双击 · 第 2 下", btn="press",
             desc="再次按下。")),
    (21, dict(lit=True, always=True, chip="always", chip_txt="常显模式", action="双击 · 常显", adv=4,
              desc="松开后切换为常显，不再自动熄屏；再双击回到节能。")),
    (12, dict(lit=True, always=True, chip="always", chip_txt="常显模式", action="长按 1.5 s …", btn="hold",
              desc="按住约 1.5 秒后松开，进入调时。")),
    (12, dict(lit=True, always=True, edit=1, chip="edit", chip_txt="调时 · 小时", action="松开 · 进入调时",
              desc="橙色时灯 0.5 s 周期闪烁，秒点熄灭；单击加 1 小时。")),
    (1, dict(lit=True, always=True, edit=1, chip="edit", chip_txt="调时 · 小时", action="单击 · 小时 +1", btn="press",
             desc="松开时小时加一。")),
    (7, dict(lit=True, always=True, edit=1, inc="h", chip="edit", chip_txt="调时 · 小时", action="单击 · 小时 +1",
             desc="时点移动到下一格；再长按进入调分。")),
    (12, dict(lit=True, always=True, edit=1, chip="edit", chip_txt="调时 · 小时", action="长按 1.5 s …", btn="hold",
              desc="进入调分。")),
    (12, dict(lit=True, always=True, edit=2, chip="edit", chip_txt="调时 · 分钟", action="松开 · 进入调分",
              desc="蓝色分灯闪烁，时灯停止闪烁；单击加 1 分钟。")),
    (1, dict(lit=True, always=True, edit=2, chip="edit", chip_txt="调时 · 分钟", action="单击 · 分钟 +1", btn="press",
             desc="松开时分钟加一。")),
    (7, dict(lit=True, always=True, edit=2, inc="m", chip="edit", chip_txt="调时 · 分钟", action="单击 · 分钟 +1",
             desc="分点移动到下一格；再长按确认。")),
    (12, dict(lit=True, always=True, edit=2, chip="edit", chip_txt="调时 · 分钟", action="长按 1.5 s …", btn="hold",
              desc="确认设置。")),
    (16, dict(lit=True, always=True, edit=0, reset=True, chip="always", chip_txt="常显模式", action="松开 · 确认并清零秒",
              adv=4, desc="退出调时，秒点从 0 开始走时。调时中 30 s 无操作会自动取消。")),
]


def build():
    total = 10 * 3600 + 8 * 60 + 5       # 演示起始时间 10:08:05
    frames, since = [], 0
    for n, seg in SEGS:
        seg = dict(seg)
        if seg.get("inc") == "h":
            total += 3600
        elif seg.get("inc") == "m":
            total += 60
        if seg.get("reset"):
            total -= total % 60
        for i in range(n):
            if seg.get("adv") and since and since % seg["adv"] == 0 and seg["lit"] and not seg.get("edit"):
                total += 1
            since += 1
            h, r = divmod(total, 3600)
            m, s = divmod(r, 60)
            st = dict(seg, h=h, m=m, s=s, edit=seg.get("edit", 0))
            blink_on = int(len(frames) / FPS * 2) % 2 == 0      # 0.5 s 周期
            im = Image.new("RGBA", (W * SS, H * SS), BG + (255,))
            draw_face(im, st, blink_on)
            draw_panel(im, st, i)
            frames.append(im.convert("RGB").resize((W, H), Image.LANCZOS))
    # 合并连续相同的帧，减少体积
    out = []
    for f in frames:
        p = f.convert("P", palette=Image.ADAPTIVE, colors=128)
        if out and out[-1][0].tobytes() == p.tobytes():
            out[-1][1] += 1000 // FPS
        else:
            out.append([p, 1000 // FPS])
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "04-按键与显示模式.gif")
    out[0][0].save(path, save_all=True, append_images=[f for f, _ in out[1:]],
                   duration=[d for _, d in out], loop=0, optimize=False)
    print(f"{path}  帧数 {len(frames)} → 合并后 {len(out)}，{os.path.getsize(path) / 1024:.0f} KB")


if __name__ == "__main__":
    build()
