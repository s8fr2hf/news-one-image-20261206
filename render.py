#!/usr/bin/env python3
"""Render the front page for Sunday 6 December 2026 as a 1024x1024 PNG.

Pure Pillow drawing: masthead, one lead story with a ballot-box scene, and
five smaller story cards, each with its own small flat illustration, a
headline, a sentence or two of sourced fact, and a source + date line.
Scenes are drawn in a fixed reference space and scaled to their box, so the
same scene works at any card size.
Run:  python3 render.py [output-path]   (default: entry.png next to this file)
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RED = (166, 25, 46)
BLUE = (31, 78, 121)
TEAL = (31, 110, 110)
GOLD = (201, 162, 39)
GREEN = (46, 125, 50)
RULE = (26, 26, 26)
CARD_BG = (255, 253, 247)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)            # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)               # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill=INK, spacing=4):
    """Draw wrapped text; return the y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def rule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes
class Canvas:
    """Draw in a fixed reference space, scaled to the real box."""

    def __init__(self, draw, box, rw, rh):
        self.d = draw
        self.x0, self.y0, self.x1, self.y1 = box
        self.rw, self.rh = rw, rh
        self.kx = (self.x1 - self.x0) / rw
        self.ky = (self.y1 - self.y0) / rh
        self.k = min(self.kx, self.ky)

    def X(self, v):
        return self.x0 + v * self.kx

    def Y(self, v):
        return self.y0 + v * self.ky

    def w(self, v):
        return max(1, int(round(v * self.k)))

    def rect(self, x0, y0, x1, y1, **kw):
        self.d.rectangle([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], **kw)

    def ell(self, x0, y0, x1, y1, **kw):
        self.d.ellipse([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], **kw)

    def circ(self, cx, cy, r, **kw):
        """A true circle: centre mapped, radius by the uniform scale."""
        x, y = self.X(cx), self.Y(cy)
        rr = r * self.k
        self.d.ellipse([x - rr, y - rr, x + rr, y + rr], **kw)

    def line(self, pts, width=2, **kw):
        self.d.line([(self.X(x), self.Y(y)) for x, y in pts],
                    width=self.w(width), **kw)

    def poly(self, pts, **kw):
        self.d.polygon([(self.X(x), self.Y(y)) for x, y in pts], **kw)

    def text(self, x, y, s, size, **kw):
        self.d.text((self.X(x), self.Y(y)), s,
                    font=SANS_B(max(8, int(round(size * self.k)))), **kw)


def scene_ballot(d, box):
    """Ballot box with a ballot going in. Reference space 372 x 300."""
    c = Canvas(d, box, 372, 300)
    c.rect(0, 0, 372, 300, fill=(214, 232, 240))
    c.rect(0, 248, 372, 300, fill=(120, 160, 120))
    c.circ(330, 38, 24, fill=GOLD)
    c.poly([(128, 22), (196, 22), (188, 108), (136, 108)],
           fill=(255, 255, 255), outline=INK)
    c.line([(146, 46), (178, 46)], width=3)
    c.line([(146, 62), (178, 62)], width=3)
    c.line([(150, 82), (168, 98)], fill=RED, width=5)
    c.line([(168, 98), (186, 74)], fill=RED, width=5)
    c.rect(52, 108, 252, 248, fill=BLUE)
    c.rect(52, 108, 252, 128, fill=(23, 58, 90))
    c.rect(128, 112, 176, 120, fill=(10, 20, 30))
    c.text(62, 254, "VOTE", 26, fill=(255, 255, 255))


def scene_marbles(d, box):
    """Gambia's marble vote: coloured marbles dropping into a drum."""
    c = Canvas(d, box, 312, 96)
    c.rect(0, 0, 312, 96, fill=(232, 240, 214))
    c.rect(96, 52, 216, 88, fill=(150, 110, 60))
    c.ell(88, 38, 224, 62, fill=(190, 150, 90))
    for cx, cy, col in [(70, 22, RED), (150, 14, GOLD),
                        (232, 24, TEAL), (190, 40, GREEN)]:
        c.circ(cx, cy, 13, fill=col, outline=INK)


def scene_chart(d, box):
    """Rising candlesticks and a clock set to 9 p.m."""
    c = Canvas(d, box, 312, 96)
    c.rect(0, 0, 312, 96, fill=(222, 232, 244))
    for cx, top, h in [(22, 52, 26), (62, 40, 34), (102, 46, 22),
                       (142, 30, 40), (182, 20, 48)]:
        c.rect(cx, top, cx + 18, top + h, fill=GREEN)
        c.line([(cx + 9, top - 10), (cx + 9, top + h + 8)], width=2)
    c.line([(10, 70), (302, 70)], width=3)
    c.circ(260, 34, 26, fill=(255, 255, 255), outline=INK, width=3)
    c.line([(260, 34), (260, 16)], width=4)
    c.line([(260, 34), (246, 34)], width=4)
    c.text(14, 8, "23/5", 20, fill=BLUE)


def scene_golf(d, box):
    """Green, flagstick and ball under a sun."""
    c = Canvas(d, box, 312, 96)
    c.rect(0, 0, 312, 96, fill=(206, 232, 214))
    c.circ(276, 32, 20, fill=GOLD)
    c.ell(8, 44, 304, 96, fill=GREEN)
    c.ell(8, 44, 304, 84, fill=(74, 160, 80))
    c.line([(190, 20), (190, 64)], width=4)
    c.poly([(190, 20), (226, 30), (190, 40)], fill=RED)
    c.circ(190, 67, 7, fill=INK)
    c.circ(68, 74, 8, fill=(255, 255, 255), outline=INK)


def scene_plane(d, box):
    """Airliner between two small flags: Czech and Vietnamese colours."""
    c = Canvas(d, box, 312, 96)
    c.rect(0, 0, 312, 96, fill=(226, 234, 244))
    for cx, cy in [(60, 30), (210, 52), (140, 20)]:
        c.ell(cx - 26, cy - 10, cx + 26, cy + 10, fill=(255, 255, 255))
    c.poly([(26, 24), (148, 24), (174, 32), (148, 40), (26, 40)], fill=BLUE)
    # tall thin tail fin at the rear, swept wing below the middle
    c.poly([(30, 24), (40, 2), (54, 24)], fill=BLUE)
    c.poly([(88, 40), (102, 58), (118, 40)], fill=BLUE)
    # cockpit windows near the pointed nose
    c.circ(140, 30, 4, fill=(255, 255, 255))
    c.circ(154, 31, 4, fill=(255, 255, 255))
    # contrail
    c.line([(2, 34), (20, 34)], fill=(255, 255, 255), width=2)
    c.rect(22, 66, 62, 86, fill=(255, 255, 255), outline=INK)
    c.rect(22, 76, 62, 86, fill=RED)
    c.poly([(22, 66), (42, 76), (22, 86)], fill=BLUE)
    c.rect(250, 66, 290, 86, fill=RED, outline=INK)
    c.circ(270, 76, 6, fill=GOLD)


def scene_knesset(d, box):
    """Columned building with a clock: a deadline in parliament."""
    c = Canvas(d, box, 312, 96)
    c.rect(0, 0, 312, 96, fill=(236, 228, 210))
    c.rect(30, 34, 282, 52, fill=(120, 100, 70))
    c.poly([(40, 34), (156, 6), (272, 34)], fill=(150, 128, 92))
    for cx in (62, 116, 170, 224, 268):
        c.rect(cx - 8, 52, cx + 8, 74, fill=(200, 184, 150), outline=INK)
    c.rect(30, 74, 282, 86, fill=(120, 100, 70))


SCENES = {
    "ballot": scene_ballot,
    "marbles": scene_marbles,
    "chart": scene_chart,
    "golf": scene_golf,
    "plane": scene_plane,
    "knesset": scene_knesset,
}

# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "ELECTION DAY  ·  NORTHERN CYPRUS",
    "headline": "Northern Cyprus votes in twin elections",
    "body": ("Voters choose a new 50-seat parliament and local councils on the "
             "same day for the first time. Polls put the centre-left Republican "
             "Turkish Party close to the 26 seats needed to govern alone, with "
             "227,642 registered voters at 998 ballot boxes."),
    "source": "The Levant Files, citing the Cyprus News Agency",
    "date": "6 December 2026",
    "scene": "ballot",
}

CARDS = [
    {
        "kicker": "THE GAMBIA",
        "headline": "Gambia awaits result as Barrow seeks third term",
        "body": ("Gambians voted on Saturday; results are generally known "
                 "the day after the vote. Barrow seeks a third five-year term."),
        "source": "Reuters / France 24",
        "date": "6 December 2026",
        "scene": "marbles",
    },
    {
        "kicker": "MARKETS",
        "headline": "Wall Street switches on 23-hour trading",
        "body": ("Nasdaq and NYSE Arca open overnight sessions from 9 p.m. ET "
                 "on Sunday — US stocks go near round-the-clock."),
        "source": "Reuters",
        "date": "6 December 2026",
        "scene": "chart",
    },
    {
        "kicker": "SPORT  ·  GOLF",
        "headline": "Woods closes comeback week in Bahamas finale",
        "body": ("Woods plays the final round of the Hero World Challenge at "
                 "Albany, his first official start since the 2024 Open."),
        "source": "NBC Sports / PGA Tour",
        "date": "6 December 2026",
        "scene": "golf",
    },
    {
        "kicker": "DIPLOMACY",
        "headline": "Czech PM Babis begins official visit to Vietnam",
        "body": ("Prime Minister Andrej Babis visits Vietnam from Sunday to "
                 "9 December for talks on trade and cooperation."),
        "source": "Devdiscourse",
        "date": "6 December 2026",
        "scene": "plane",
    },
    {
        "kicker": "ISRAEL",
        "headline": "Eisenkot's deadline to form a government",
        "body": ("Eisenkot's 28-day mandate runs out around today. No bloc "
                 "won 61 seats; 67 of 120 Knesset members back him."),
        "source": "ABC News",
        "date": "6 December 2026",
        "scene": "knesset",
    },
]


def draw_card(d, x, y, w, h, card, head_size=20, body_size=14):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=INK, width=2)
    pad = 12
    ix, iy = x + pad, y + pad
    iw, ih = w - 2 * pad, 64
    SCENES[card["scene"]](d, (ix, iy, ix + iw, iy + ih))
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=INK, width=1)
    ty = iy + ih + 8
    d.text((x + pad, ty), card["kicker"], font=SANS_B(13), fill=RED)
    ty += 20
    ty = para(d, (x + pad, ty), card["headline"], SERIF_B(head_size),
              w - 2 * pad, spacing=2)
    ty += 4
    ty = para(d, (x + pad, ty), card["body"], SANS(body_size),
              w - 2 * pad, spacing=3)
    d.text((x + pad, y + h - 22),
           "%s  ·  %s" % (card["source"], card["date"]),
           font=SANS(12), fill=MUTED)


def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26
    right = W - mx

    # ---- masthead ----
    rule(d, mx, right, 30, width=4)
    name = "THE SUNDAY WORLD"
    nf = SERIF_B(62)
    nw = d.textlength(name, font=nf)
    d.text(((W - nw) / 2, 40), name, font=nf, fill=INK)
    d.text((mx, 112), "SUNDAY, 6 DECEMBER 2026",
           font=SANS_B(16), fill=INK)
    tag = "ONE PAGE  ·  SIX STORIES  ·  WORLD NEWS"
    tw = d.textlength(tag, font=SANS_B(16))
    d.text((right - tw, 112), tag, font=SANS_B(16), fill=INK)
    rule(d, mx, right, 136, width=4)

    # ---- lead story ----
    ly = 152
    lead_h = 300
    lx, lw = mx, 584
    sx = lx + lw + 16
    sw = right - sx
    d.text((lx, ly), LEAD["kicker"], font=SANS_B(16), fill=RED)
    hy = para(d, (lx, ly + 26), LEAD["headline"], SERIF_B(38), lw, spacing=3)
    by = para(d, (lx, hy + 10), LEAD["body"], SANS(19), lw, spacing=5)
    d.text((lx, ly + lead_h - 28),
           "%s  ·  %s" % (LEAD["source"], LEAD["date"]),
           font=SANS(14), fill=MUTED)
    SCENES[LEAD["scene"]](d, (sx, ly, right, ly + lead_h))
    d.rectangle([sx, ly, right, ly + lead_h], outline=INK, width=2)

    rule(d, mx, right, ly + lead_h + 14, width=2)

    # ---- secondary cards: 3 on top, 2 below ----
    top = ly + lead_h + 30
    gap = 12
    cw3 = (right - mx - 2 * gap) // 3
    ch3 = 228
    for i in range(3):
        draw_card(d, mx + i * (cw3 + gap), top, cw3, ch3, CARDS[i])
    top2 = top + ch3 + gap
    cw2 = (right - mx - gap) // 2
    ch2 = 232
    for i in range(2):
        draw_card(d, mx + i * (cw2 + gap), top2, cw2, ch2, CARDS[3 + i],
                  head_size=21, body_size=15)

    # ---- footer ----
    fy = top2 + ch2 + 12
    rule(d, mx, right, fy, width=2)
    foot = ("All six stories are from Sunday, 6 December 2026 (UTC). "
            "Sources are named on each story.")
    fw = d.textlength(foot, font=SANS(13))
    d.text(((W - fw) / 2, fy + 8), foot, font=SANS(13), fill=MUTED)

    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(out)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes)" % (out, size))
