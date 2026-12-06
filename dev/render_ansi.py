"""Render captured ANSI output to a PNG so the colours can be checked without a terminal.

Usage: python dev/render_ansi.py <text-with-escapes> <out.png> [cols]
"""
import re
import sys

from PIL import Image, ImageDraw, ImageFont

BG = (16, 20, 24)
PALETTE = {
    30: (60, 60, 60), 31: (224, 85, 97), 32: (140, 194, 101), 33: (213, 178, 107),
    34: (74, 165, 240), 35: (193, 98, 222), 36: (66, 179, 194), 37: (208, 208, 208),
}
DIM = 0.45

SGR = re.compile(r'\x1b\[([0-9;]*)m')


def parse(line):
    """-> [(text, colour, bold, dim)]"""
    out, fg, bold, dim = [], (208, 208, 208), False, False
    pos = 0
    for m in SGR.finditer(line):
        if m.start() > pos:
            out.append((line[pos:m.start()], fg, bold, dim))
        params = [int(p) for p in m.group(1).split(';') if p] or [0]
        for p in params:
            if p == 0:
                fg, bold, dim = (208, 208, 208), False, False
            elif p == 1:
                bold = True
            elif p == 2:
                dim = True
            elif p in PALETTE:
                fg = PALETTE[p]
        pos = m.end()
    if pos < len(line):
        out.append((line[pos:], fg, bold, dim))
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    text = open(src, encoding='utf-8', errors='replace').read().replace('\r', '')
    lines = text.split('\n')
    font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 16)
    cw, ch = font.getbbox('M')[2] + 1, 20
    width = max(len(SGR.sub('', l)) for l in lines) + 1
    img = Image.new('RGB', (cw * width + 24, ch * len(lines) + 20), BG)
    d = ImageDraw.Draw(img)
    for row, line in enumerate(lines):
        x = 12
        for chunk, fg, bold, dim in parse(line):
            colour = tuple(int(c * DIM + b * (1 - DIM)) for c, b in zip(fg, BG)) if dim else fg
            d.text((x, 10 + row * ch), chunk, font=font, fill=colour)
            if bold:
                d.text((x + 1, 10 + row * ch), chunk, font=font, fill=colour)
            x += cw * len(chunk)
    img.save(dst)
    print('%s: %dx%d' % (dst, img.width, img.height))


if __name__ == '__main__':
    main()
