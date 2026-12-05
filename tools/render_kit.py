#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Gera o kit de uma logo a partir dos SVGs de uma pasta: PNG (16–1024), ICO, JXL e logos em PNG.
    python3 tools/render_kit.py PASTA [prefixo=brumare]"""
import os, re, sys
from PIL import Image
import imagecodecs, numpy as np
from playwright.sync_api import sync_playwright
D = sys.argv[1]; P = sys.argv[2] if len(sys.argv) > 2 else "brumare"
with sync_playwright() as p:
    b = p.chromium.launch()
    def png(svgf, w, h, out, transp=True):
        t = open(os.path.join(D, svgf), encoding="utf-8").read().replace("<svg ", f'<svg style="width:{w}px;height:{h}px;display:block" ', 1)
        pg = b.new_page(viewport={"width": w, "height": h}); pg.set_content(f"<html><body style='margin:0;background:transparent'>{t}</body></html>")
        pg.wait_for_timeout(250); pg.screenshot(path=os.path.join(D, out), omit_background=transp); pg.close()
    for s in (16, 24, 32, 48, 64, 128, 256, 512, 1024):
        png(f"{P}-mark-pequeno.svg" if s <= 32 and os.path.exists(os.path.join(D, f"{P}-mark-pequeno.svg")) else f"{P}-mark.svg", s, s, f"{P}-{s}.png")
    for f in sorted(os.listdir(D)):
        if f.endswith(".svg") and "logo" in f or f.endswith(".svg") and ("og" in f or "banner" in f or "avatar" in f):
            w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', open(os.path.join(D, f), encoding="utf-8").read()).groups())
            png(f, int(w), int(h), f[:-4] + ".png", "transparente" in f)
    b.close()
Image.open(os.path.join(D, f"{P}-256.png")).save(os.path.join(D, f"{P}.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
for f in os.listdir(D):
    if f.endswith(".png"):
        open(os.path.join(D, f[:-4] + ".jxl"), "wb").write(imagecodecs.jpegxl_encode(np.asarray(Image.open(os.path.join(D, f)).convert("RGBA")), lossless=True))
print("kit:", D, len(os.listdir(D)), "arquivos")
