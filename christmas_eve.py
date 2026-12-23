#!/usr/bin/env python3
"""
Christmas Eve - a tiny dot renderer (Python / tkinter, no installs needed).

In the dark, one spark runs along the fairy lights: 88 bulbs light one by
one, then the star, the fireplace, and snow outside the window, while a
cat sleeps through all of it on the rug.

Run:  python3 christmas_eve.py
Keys: R = restart the evening, S = skip to the lit room, Q = quit
"""
import math
import random
import time
import tkinter as tk

W, H = 960, 640
random.seed(20261224)

TREE_CX, TREE_TOP, TREE_BOT = 796, 116, 524
BULB_COLOURS = ["#ffd166", "#ff8fa3", "#8ecae6", "#b8f1cc", "#ffb703", "#f4a7c3"]

# 8 swags of fairy lights: 4+6+8+10+12+14+16+18 = 88 bulbs
bulbs = []
for row, count in enumerate([4, 6, 8, 10, 12, 14, 16, 18]):
    t = row / 7
    y = 168 + t * 328
    half = 32 + t * 112
    for i in range(count):
        u = i / (count - 1)
        bulbs.append({
            "x": TREE_CX - half + u * 2 * half,
            "y": y + math.sin(u * math.pi) * 14,  # the sag of the wire
            "c": BULB_COLOURS[(len(bulbs) * 7 + row) % len(BULB_COLOURS)],
            "phase": random.random() * 6.28,
        })

ornaments = []
for _ in range(46):
    t = random.random()
    ornaments.append((TREE_CX + (random.random() * 2 - 1) * (28 + t * 112),
                      156 + t * 352,
                      random.choice(["#c0392b", "#e0aa3e", "#7fb3d5", "#d988b9"])))
snowflakes = [{"x": 52 + random.random() * 236, "y": random.random() * 300,
               "s": 0.5 + random.random() * 1.4, "d": random.random() * 6.28}
              for _ in range(160)]

# timeline (seconds, loops)
SPARK_START, BULB_EVERY = 1.6, 0.17
STAR_AT = SPARK_START + len(bulbs) * BULB_EVERY + 0.4
FIRE_AT, SNOW_AT, FADE_AT, LOOP = STAR_AT + 0.9, STAR_AT + 2.5, 31.5, 35.0


def clamp(v, a, b):
    return max(a, min(b, v))


def smooth(t):
    t = clamp(t, 0, 1)
    return t * t * (3 - 2 * t)


def shade(hex_colour, f):
    n = int(hex_colour[1:], 16)
    r, g, b = (clamp(((n >> s) & 255) * f, 0, 255) for s in (16, 8, 0))
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


class ChristmasEve:
    def __init__(self, root):
        self.root = root
        root.title("christmas eve")
        self.cv = tk.Canvas(root, width=W, height=H, bg="#0a0a18",
                            highlightthickness=0)
        self.cv.pack()
        self.start = time.time()
        root.bind("<Key-r>", lambda e: self.restart())
        root.bind("<Key-s>", lambda e: self.skip())
        root.bind("<Key-q>", lambda e: root.destroy())
        self.frame()

    def restart(self):
        self.start = time.time()

    def skip(self):
        self.start = time.time() - (SNOW_AT + 3.2)

    def frame(self):
        now = time.time()
        t = (now - self.start) % LOOP
        self.paint(now, t)
        self.root.after(33, self.frame)  # ~30 fps

    def paint(self, now, t):
        c = self.cv
        c.delete("all")
        fade = 1 - smooth((t - FADE_AT) / 2.6)
        lit = clamp(int((t - SPARK_START) / BULB_EVERY), 0, len(bulbs))
        star = smooth((t - STAR_AT) / 1.2) * fade
        fire = smooth((t - FIRE_AT) / 2.4) * fade
        snow_amt = (0.15 + 0.85 * smooth((t - SNOW_AT) / 3)) * fade
        glow = (0.10 + 0.9 * lit / len(bulbs)) * fade
        flick = 0.86 + 0.14 * math.sin(now * 11)

        # wall + floor
        c.create_rectangle(0, 0, W, 464, fill=shade("#2a2140", 0.35 + 0.75 * glow), outline="")
        c.create_rectangle(0, 464, W, H, fill=shade("#33261c", 0.4 + 0.8 * glow), outline="")

        # window with snow outside
        wx, wy, ww, wh = 52, 68, 236, 300
        c.create_rectangle(wx - 10, wy - 10, wx + ww + 10, wy + wh + 10,
                           fill=shade("#4a3626", 0.4 + 0.8 * glow), outline="")
        c.create_rectangle(wx, wy, wx + ww, wy + wh, fill="#16264a", outline="")
        c.create_oval(wx + 162, wy + 38, wx + 206, wy + 82, fill="#e9e4cf", outline="")
        c.create_oval(wx + 152, wy + 30, wx + 196, wy + 74, fill="#16264a", outline="")
        c.create_polygon(wx, wy + wh, wx + 104, wy + 192, wx + 208, wy + wh,
                         fill="#dfe8f2", outline="")
        c.create_polygon(wx + 80, wy + wh, wx + 184, wy + 216, wx + ww, wy + wh,
                         fill="#cddcf0", outline="")
        shown = int(len(snowflakes) * snow_amt)
        for s in snowflakes[:shown]:
            s["y"] += s["s"]
            s["x"] += math.sin(now * 1.4 + s["d"]) * 0.45
            if s["y"] > wy + wh:
                s["y"], s["x"] = wy + 4, wx + random.random() * ww
            c.create_oval(s["x"], s["y"], s["x"] + 3, s["y"] + 3, fill="#f5f8ff", outline="")
        frame_c = shade("#4a3626", 0.4 + 0.8 * glow)
        c.create_rectangle(wx + ww / 2 - 4, wy, wx + ww / 2 + 4, wy + wh, fill=frame_c, outline="")
        c.create_rectangle(wx, wy + wh / 2 - 4, wx + ww, wy + wh / 2 + 4, fill=frame_c, outline="")

        # fireplace
        fx, fy, fw = 356, 256, 236
        c.create_rectangle(fx - 12, fy - 20, fx + fw + 12, fy,
                           fill=shade("#5a4230", 0.45 + 0.85 * glow), outline="")
        for ry in range(9):
            for rx in range(6):
                bx, by = fx + rx * 40 + (18 if ry % 2 else 0), fy + ry * 30
                if bx > fx + fw - 28:
                    continue
                c.create_rectangle(bx + 2, by + 2, bx + 36, by + 26,
                                   fill=shade(["#5d4a42", "#66524a", "#54423c"][(rx + ry) % 3],
                                              0.4 + 0.85 * glow), outline="")
        c.create_rectangle(fx + 52, fy + 88, fx + 184, fy + 264, fill="#120c0a", outline="")
        for i, col in enumerate(["#b03a3a", "#3a7d5c", "#b03a3a"]):  # stockings
            sx = fx + 32 + i * 76 + math.sin(now * 1.1 + i * 2) * 2.4 * fire
            c.create_rectangle(sx, fy, sx + 22, fy + 52, fill=shade(col, 0.45 + 0.85 * glow), outline="")
            c.create_rectangle(sx, fy, sx + 22, fy + 10, fill="#e8e2d4", outline="")
            c.create_rectangle(sx, fy + 42, sx + 32, fy + 58, fill=shade(col, 0.45 + 0.85 * glow), outline="")
        # logs + fire
        c.create_rectangle(fx + 72, fy + 232, fx + 160, fy + 248,
                           fill=shade("#4a2f1d", 0.5 + 0.7 * glow), outline="")
        if fire > 0.02:
            cx, base = fx + 118, fy + 236
            for i in range(26):
                u = i / 25
                hgt = (32 + 60 * math.sin(u * math.pi)) * fire * flick * \
                      (0.85 + 0.3 * math.sin(now * 9 + i * 2.3))
                x = cx - 48 + u * 96 + math.sin(now * 6 + i * 1.7) * 3
                for frac, r, col in [(0.45, 10, "#e65a1e"), (0.72, 7, "#faa032"), (1.0, 4, "#ffe18c")]:
                    y = base - hgt * frac
                    c.create_oval(x - r, y - r, x + r, y + r, fill=col, outline="")

        # rug + sleeping cat (slow breathing, one ear flicks)
        c.create_oval(284, 540, 668, 620, fill=shade("#5c2e35", 0.4 + 0.85 * glow), outline="")
        breath = 1 + 0.035 * math.sin(now * 1.15)
        cat = shade("#8a7a6d", 0.45 + 0.85 * glow)
        dark = shade("#6d5f54", 0.45 + 0.85 * glow)
        c.create_oval(408, 568 - 13 * breath, 544, 568 + 13 * breath, fill=cat, outline="")
        c.create_oval(402, 546, 446, 590, fill=cat, outline="")          # head
        c.create_polygon(408, 552, 414, 532, 422, 550, fill=dark, outline="")  # ears
        flick_ear = 5 if math.sin(now * 0.53) > 0.985 else 0
        c.create_polygon(428, 548, 438, 530 + flick_ear, 442, 548, fill=dark, outline="")
        c.create_arc(410, 556, 424, 570, start=200, extent=140, outline="#3a332c", width=3)
        for i in range(3):  # floating z's
            zt = (now * 0.22 + i / 3) % 1
            c.create_text(392 - zt * 20, 524 - zt * 52, text="z",
                          fill=shade("#c8cde6", (1 - zt) * glow),
                          font=("Georgia", int(14 + zt * 14)))

        # presents
        for px, py, col, rib in [(660, 536, "#b03a3a", "#e0aa3e"), (724, 552, "#3a6d8c", "#e8e2d4"),
                                 (864, 544, "#3a7d5c", "#e0aa3e"), (904, 564, "#7d4a8c", "#f4a7c3")]:
            c.create_rectangle(px, py, px + 52, py + 36, fill=shade(col, 0.45 + 0.85 * glow), outline="")
            c.create_rectangle(px + 22, py, px + 30, py + 36, fill=shade(rib, 0.5 + 0.8 * glow), outline="")
            c.create_rectangle(px, py + 14, px + 52, py + 22, fill=shade(rib, 0.5 + 0.8 * glow), outline="")

        # the tree: layered branches
        c.create_rectangle(TREE_CX - 12, TREE_BOT, TREE_CX + 12, TREE_BOT + 32,
                           fill=shade("#4a2f1d", 0.45 + 0.8 * glow), outline="")
        for layer in range(6, -1, -1):
            lt = layer / 6
            top_y = TREE_TOP + 32 + lt * (TREE_BOT - 88 - TREE_TOP - 32)
            half = 40 + lt * 120
            c.create_polygon(TREE_CX - half, top_y + 104, TREE_CX + half, top_y + 104,
                             TREE_CX, top_y,
                             fill=shade("#1e4d33" if layer % 2 else "#256040", 0.42 + 0.9 * glow),
                             outline="")
        for x, y, col in ornaments:
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill=shade(col, 0.5 + 0.9 * glow), outline="")
        # wire + bulbs
        c.create_line(*[(b["x"], b["y"]) for b in bulbs], fill="#141a14", width=2)
        for i, b in enumerate(bulbs):
            if i < lit:
                tw = 0.82 + 0.18 * math.sin(now * 3.2 + b["phase"])
                r = 13 * tw * fade
                c.create_oval(b["x"] - r, b["y"] - r, b["x"] + r, b["y"] + r,
                              fill=shade(b["c"], 0.35), outline="")
                c.create_oval(b["x"] - 4.5, b["y"] - 4.5, b["x"] + 4.5, b["y"] + 4.5,
                              fill=b["c"], outline="")
            else:
                c.create_oval(b["x"] - 4, b["y"] - 4, b["x"] + 4, b["y"] + 4,
                              fill=shade(b["c"], 0.32), outline="")
        # the travelling spark
        if SPARK_START < t and lit < len(bulbs):
            u = (t - SPARK_START) / BULB_EVERY
            i, f = int(u), u - int(u)
            a, b = bulbs[max(0, i - 1)], bulbs[min(len(bulbs) - 1, i)]
            sx, sy = a["x"] + (b["x"] - a["x"]) * f, a["y"] + (b["y"] - a["y"]) * f
            c.create_oval(sx - 11, sy - 11, sx + 11, sy + 11, fill="#8a6d2f", outline="")
            c.create_oval(sx - 5, sy - 5, sx + 5, sy + 5, fill="#fff3cf", outline="")
        # the star, last of all
        if star > 0.02:
            sx, sy, r_out = TREE_CX, TREE_TOP + 4, 22 * star
            pts = []
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5
                r = r_out * 0.45 if i % 2 else r_out
                pts += [sx + math.cos(ang) * r, sy + math.sin(ang) * r]
            c.create_polygon(*pts, fill="#ffd977", outline="")

        # HUD counter
        c.create_rectangle(28, 28, 470, 66, fill="#080814", outline="")
        c.create_text(42, 47, anchor="w", fill="#cfc8e8", font=("Courier", 17),
                      text=f"bulbs {lit}/{len(bulbs)} · fire {fire:.1f} · snow {shown}")


if __name__ == "__main__":
    root = tk.Tk()
    ChristmasEve(root)
    root.mainloop()
