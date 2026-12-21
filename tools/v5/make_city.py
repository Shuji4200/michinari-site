#!/usr/bin/env python3
"""トップのファーストビュー背景：一点透視の街並み（道路・ビル・遠くの街）の線画を作る。
出力は <path> の並び（左から右の順）。tools/build_v5.py がトップの <svg id="city"> に入れ、main.js が1本ずつ描く。"""
import random

W, H = 1600, 900
VX, VY = 1010, 455          # 消失点
F, CAM = 900, 1.7           # 焦点距離・目の高さ(m)
random.seed(11)
paths = []


def P(X, Y, Z):
    return (VX + F * X / Z, VY + F * (CAM - Y) / Z)


def poly(pts, close=True):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")
    paths.append((min(p[0] for p in pts), d))


def line(a, b):
    poly([a, b], close=False)


def building(X0, X1, Z0, Z1, Hh, side):
    """X0..X1 の幅、Z0..Z1 の奥行き、高さ Hh。side=-1 左側（右面が道路向き）、+1 右側"""
    xr = X1 if side < 0 else X0          # 道路に面した面の X
    # 正面（手前の面）
    poly([P(X0, 0, Z0), P(X1, 0, Z0), P(X1, Hh, Z0), P(X0, Hh, Z0)])
    # 道路側の側面
    poly([P(xr, 0, Z0), P(xr, 0, Z1), P(xr, Hh, Z1), P(xr, Hh, Z0)])
    # 屋上の奥の線
    line(P(X0 if side < 0 else X1, Hh, Z0), P(X0 if side < 0 else X1, Hh, Z1)) if False else None
    # 窓（階ごとの横線）：正面は水平線、側面は消失点へ向かう線
    fl = 3.4
    y = fl
    while y < Hh - 1:
        a, b = P(X0 + 0.6, y, Z0), P(X1 - 0.6, y, Z0)
        line(a, b)
        line(P(xr, y, Z0 + 0.4), P(xr, y, Z1 - 0.4))
        y += fl
    # 正面の縦の区切り
    n = max(2, int((X1 - X0) / 4))
    for i in range(1, n):
        x = X0 + (X1 - X0) * i / n
        line(P(x, 0.6, Z0), P(x, Hh - 0.6, Z0))


# 道路（消失点に向かう線）と横断歩道
for xb in [-17, -9, -4.5, 4.5, 9, 17]:
    line(P(xb, 0, 2.2), P(xb, 0, 260))
for z in [6, 7.2, 8.6, 10.4, 12.8, 16, 21, 28, 40, 60]:
    line(P(-7, 0, z), P(7, 0, z)) if z in (6, 7.2) else line(P(-0.2, 0, z), P(0.2, 0, z + 1.6))
for k in range(-6, 7):
    poly([P(k * 0.9 - 0.3, 0, 4.4), P(k * 0.9 + 0.3, 0, 4.4), P(k * 0.9 + 0.3, 0, 5.4), P(k * 0.9 - 0.3, 0, 5.4)])

# 左右のビル（手前から奥へ）
z = 15
while z < 170:
    d = random.uniform(8, 16)
    building(-19 - random.uniform(6, 12), -17, z, z + d, random.choice([12, 16, 20, 26, 32, 40]), -1)
    z += d + random.uniform(1, 4)
z = 18
while z < 170:
    d = random.uniform(8, 16)
    building(17, 19 + random.uniform(6, 12), z, z + d, random.choice([10, 14, 20, 24, 30, 38, 46]), 1)
    z += d + random.uniform(1, 4)

# 遠くの街（地平線の上の小さなビル）
x = -20
while x < W + 20:
    w = random.uniform(14, 46); h = random.uniform(16, 120)
    if abs(x + w / 2 - VX) > 150:
        poly([(x, VY), (x, VY - h), (x + w, VY - h), (x + w, VY)])
        for yy in range(int(VY - h + 10), int(VY - 4), 9):
            line((x + 4, yy), (x + w - 4, yy))
    x += w + random.uniform(2, 14)
# 高架道路（ゆるいカーブ）
paths.append((0, f"M-20 {VY-40} C 420 {VY-150}, 820 {VY-60}, {VX} {VY-10}"))
paths.append((0, f"M-20 {VY-18} C 420 {VY-128}, 820 {VY-40}, {VX} {VY-4}"))
line((-20, VY), (VX - 160, VY)); line((VX + 160, VY), (W + 20, VY))


def clip(d):
    return d


paths.sort(key=lambda p: p[0])
out = "".join(f'<path d="{d}"/>' for _, d in paths)
open(__file__.replace("make_city.py", "city_paths.svg"), "w").write(out)
print(len(paths), "paths")
