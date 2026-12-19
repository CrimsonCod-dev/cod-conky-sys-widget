#!/usr/bin/env python3
"""Tint the Conky accent (border, labels, separator) to match the wallpaper hue."""
import colorsys
import math
import os
import re

try:
    from PIL import Image
except ImportError:
    Image = None

KDESKTOPRC = os.path.expanduser("~/.trinity/share/config/kdesktoprc")
CONKYRC = os.path.expanduser("~/.conkyrc")
SATURATION = 0.55
VALUE = 0.78


def wallpaper_path(conf_path=KDESKTOPRC):
    try:
        with open(conf_path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return None
    def section(name):
        m = re.search(
            rf"^\[{re.escape(name)}\][ \t\r]*\n(.*?)(?=^\[|\Z)", text, re.M | re.S
        )
        return m.group(1) if m else ""

    desk = re.search(r"^DeskNum=(\d+)[ \t\r]*$", section("Background Common"), re.M)
    desk = desk.group(1) if desk else "0"
    for m in re.finditer(
        r"^Wallpaper(?:\[\$e\])?=(.*)$", section(f"Desktop{desk}"), re.M
    ):
        path = os.path.expanduser(os.path.expandvars(m.group(1).strip()))
        if path and os.path.isfile(path):
            return path
    return None


def accent_from_image(path):
    if Image is None:
        return None
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((128, 128))
        sx = sy = sw = 0.0
        for r, g, b in im.getdata():
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s >= 0.15 and v >= 0.1:
                w = s * v
                a = 2 * math.pi * h
                sx += math.cos(a) * w
                sy += math.sin(a) * w
                sw += w
    if sw == 0:
        return None
    hue = (math.atan2(sy, sx) / (2 * math.pi)) % 1.0
    r, g, b = colorsys.hsv_to_rgb(hue, SATURATION, VALUE)
    return f"{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}"


def update_conkyrc(accent, conkyrc=CONKYRC):
    try:
        with open(conkyrc, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return False
    new = text
    for key in ("color1", "default_color"):
        pattern = re.compile(rf"^(\s*{key}\s*=\s*')[0-9a-fA-F]{{6}}(')", re.M)
        new, n = pattern.subn(lambda m: m.group(1) + accent + m.group(2), new)
        if n != 1:
            return False
    if new != text:
        tmp = conkyrc + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(new)
        os.replace(tmp, conkyrc)
    return True


if __name__ == "__main__":
    try:
        path = wallpaper_path()
        accent = accent_from_image(path) if path else None
        if accent:
            update_conkyrc(accent)
    except Exception:
        pass
