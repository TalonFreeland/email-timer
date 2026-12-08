"""Builds the countdown GIF: real ticking seconds for DURATION seconds from now.
Digits and labels come from sprites.png (Industry, exported from InDesign).
Usage: TIMER_TARGET=2027-03-07T17:00:00Z python make_timer.py out.gif [duration_seconds]
"""
import os, sys, time
from datetime import datetime, timezone
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BG = (0, 26, 64); RULE = (37, 68, 114)
W, H, GROUP, CELL, PITCH = 840, 176, 210, 80, 60
# full-width email slice (2x of 660): navy band, card with border and green accent, label, then the digits block
SW, SH, BAND, LINE, GREEN = 1320, 348, (0, 43, 92), (42, 78, 128), (100, 178, 70)
CX0, CX1, CY1, DX, DY = 72, 1248, 280, 240, 84

def slice_base():
    im = Image.new("RGB", (SW, SH), BAND)
    im.paste(LINE, (CX0, 0, CX1, CY1)); im.paste(BG, (CX0 + 2, 2, CX1 - 2, CY1 - 2)); im.paste(GREEN, (CX0, 0, CX0 + 10, CY1))
    lab = Image.open(os.path.join(HERE, "label.png")).convert("RGB").crop((0, 0, 840, 40))
    im.paste(lab, (DX, 36))
    return im

def full(sb, f):
    im = sb.copy(); im.paste(f, (DX, DY)); return im

def load():
    s = Image.open(os.path.join(HERE, "sprites.png")).convert("RGB")
    digits = []
    for i in range(10):
        c = s.crop((i * CELL, 0, i * CELL + CELL, 112))
        digits.append(c.crop(((CELL - PITCH) // 2, 0, (CELL + PITCH) // 2, 112)))
    labels = s.crop((0, 120, 840, 160))
    return digits, labels

def base(labels):
    im = Image.new("RGB", (W, H), BG)
    im.paste(labels, (0, 128))
    for g in (1, 2, 3):
        im.paste(RULE, (g * GROUP - 1, 22, g * GROUP + 1, 156))
    return im

def frame(b, digits, left):
    left = max(0, left)
    vals = (min(left // 86400, 99), left % 86400 // 3600, left % 3600 // 60, left % 60)
    im = b.copy()
    for g, v in enumerate(vals):
        x0 = g * GROUP + (GROUP - 2 * PITCH) // 2
        im.paste(digits[v // 10], (x0, 8)); im.paste(digits[v % 10], (x0 + PITCH, 8))
    return im

def main():
    out = sys.argv[1]; dur = int(sys.argv[2]) if len(sys.argv) > 2 else 1800
    target = datetime.fromisoformat(os.environ["TIMER_TARGET"].replace("Z", "+00:00"))
    start = int(target.timestamp()) - int(time.time()) - int(os.environ.get("TIMER_LEAD", "0"))
    digits, labels = load(); b = base(labels); sb = slice_base()
    pal = full(sb, frame(b, digits, 86400 * 88 + 3600 * 23 + 45 * 60 + 67 % 60)).quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    frames = [full(sb, frame(b, digits, start - i)).quantize(palette=pal, dither=Image.Dither.NONE) for i in range(dur if start > 0 else 1)]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=1000, loop=0, optimize=False, disposal=1)
    print(out, len(frames), "frames", os.path.getsize(out), "bytes, starts at", start, "s left")

if __name__ == "__main__":
    main()
