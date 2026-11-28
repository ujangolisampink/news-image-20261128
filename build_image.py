#!/usr/bin/env python3
"""Build the front page for news-image-20261128.

Composites AI-generated photorealistic photos (in art/) into a
1024x1024 newspaper front page for Saturday 28 November 2026:
masthead, region chips, UTC timeline, day-in-numbers strip, three
photo leads, ten photo stories, a numbered list of 27 more stories,
a world map with numbered pins, a DATE CHECK box, and a footer.

Run:  python3 build_image.py   (writes entry.png next to this file)
Only the standard library plus Pillow is used; no network.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
W, H = 1024, 1024
MARGIN = 14

PAPER = (246, 241, 227)
INK = (22, 19, 14)
NAVY = (22, 35, 63)
NAVY2 = (38, 56, 92)
RED = (176, 35, 24)
RED_DK = (140, 24, 16)
GOLD = (184, 138, 44)
MUTED = (107, 98, 82)
HAIR = (190, 180, 158)
WHITE = (255, 255, 255)
GREEN = (31, 110, 58)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_IT = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SERIF_BI = "/usr/share/fonts/truetype/noto/NotoSerif-BoldItalic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, fnt, width, max_lines):
    """Wrap to at most max_lines; ellipsize the last line if needed."""
    lines = wrap(draw, s, fnt, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and draw.textlength(lines[-1] + " …", font=fnt) > width:
        lines[-1] = lines[-1][:-1]
    lines[-1] += " …"
    return lines


def cover(path, w, h):
    """Load a photo, centre-crop to w:h, return the resized image."""
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    im = im.resize((round(iw * scale), round(ih * scale)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def disc(draw, cx, cy, r, label, size=11, fill=RED, fg=WHITE):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
                 outline=WHITE, width=2)
    fnt = font(SANS_BOLD, size)
    tw = draw.textlength(label, font=fnt)
    th = fnt.getbbox("0")[3]
    draw.text((cx - tw / 2, cy - th / 2 - 1), label, font=fnt, fill=fg)


def badge(draw, x, y, label, size=8, fill=RED_DK):
    """Small white-on-dark pill; returns its right edge."""
    fnt = font(SANS_BOLD, size)
    tw = draw.textlength(label, font=fnt)
    pad = 6
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 8],
                           radius=4, fill=fill)
    draw.text((x + pad, y + 3), label, font=fnt, fill=WHITE)
    return x + tw + pad * 2


def sure_chip(draw, x, y, kind, size=7):
    """HOW SURE tag: OFFICIAL / CONFIRMED / REPORTED / CLAIM / ON RECORD."""
    styles = {
        "OFFICIAL": (GREEN, WHITE),
        "CONFIRMED": (NAVY, WHITE),
        "REPORTED": (None, MUTED),
        "CLAIM": (RED, WHITE),
        "ON RECORD": (None, INK),
    }
    fill, fg = styles[kind]
    fnt = font(SANS_BOLD, size)
    tw = draw.textlength(kind, font=fnt)
    pad = 4
    box = [x, y, x + tw + pad * 2, y + size + 6]
    if fill is None:
        draw.rectangle(box, outline=MUTED, width=1)
    else:
        draw.rectangle(box, fill=fill)
    draw.text((x + pad, y + 2), kind, font=fnt, fill=fg)
    return box[2]


def rule(draw, x, y, w, color=INK, width=1):
    draw.line([(x, y), (x + w, y)], fill=color, width=width)

# ---------------------------------------------------------------- data

LEADS = [
    dict(n="1", photo="lead-kunar.jpg", badge="10 KILLED",
         kicker="KUNAR, AFGHANISTAN  ·  DISASTER",
         head="Blast beside a school kills 10",
         body=("A mining-explosives depot blows up beside a school in "
               "Asadabad; 110 are hurt, most of them children. Officials "
               "blame negligence at the depot."),
         source="AP · BBC · Reuters", sure="REPORTED"),
    dict(n="2", photo="lead-taiwan.jpg", badge="DPP 10 OF 22",
         kicker="TAIPEI, TAIWAN  ·  ELECTION",
         head="Taiwan votes — and the DPP gains",
         body=("Voters pick mayors and councils in 22 cities and counties. "
               "The ruling DPP wins 10 of 22 top posts and retakes "
               "Taichung; the KMT holds Taipei. The nuclear vote passes "
               "7.43m–4.56m."),
         source="Focus Taiwan · CNA · RTI", sure="OFFICIAL"),
    dict(n="3", photo="lead-victoria.jpg", badge="56 OF 88",
         kicker="MELBOURNE, AUSTRALIA  ·  POLITICS",
         head="Wilson sweeps Victoria at 36",
         body=("The Coalition wins a landslide, ending 12 years of Labor "
               "rule. Jess Wilson, 36, becomes the first woman elected "
               "premier; outgoing premier Ben Carroll loses his seat."),
         source="ABC Australia · Guardian", sure="OFFICIAL"),
]

SMALLS = [
    dict(n="4", photo="small-drones.jpg", badge="1,246 CLAIMED",
         kicker="KYIV  ·  WAR",
         head="Russia claims a record drone night",
         body=("Moscow claims 1,246 drones downed overnight. Kyiv says "
               "162 fired, 141 downed; seven killed in Nizhyn, one in "
               "Kyiv."),
         source="Reuters · RFE/RL", sure="CLAIM"),
    dict(n="5", photo="small-myanmar.jpg", badge="21 KILLED",
         kicker="MOE BYE, MYANMAR  ·  WAR",
         head="Wedding strike kills 21",
         body=("An airstrike hits a wedding: 21 dead, five of them "
               "children, 40+ hurt. A market strike in Mrauk-U kills "
               "nine more."),
         source="BBC · AP · witnesses", sure="REPORTED"),
    dict(n="6", photo="small-riyadh.jpg", badge="3RD IN 72 HRS",
         kicker="RIYADH  ·  CONFLICT",
         head="Missile over Riyadh stopped",
         body=("Saudi defences intercept a Houthi cruise missile aimed at "
               "the capital — the third such weapon in 72 hours. Riyadh "
               "hits back at Sanaa."),
         source="Saudi coalition · AP", sure="OFFICIAL"),
    dict(n="7", photo="small-falklands.jpg", badge="18–3 VOTE",
         kicker="FALKLANDS  ·  LAW",
         head="Tribunal rejects Falklands oil halt",
         body=("ITLOS rules 18–3 it has no jurisdiction, so Argentina "
               "loses its bid to stop Sea Lion drilling. The project goes "
               "ahead."),
         source="ITLOS · Reuters", sure="CONFIRMED"),
    dict(n="8", photo="small-netanyahu.jpg", badge="24 HOURS",
         kicker="JERUSALEM  ·  POLITICS",
         head="Netanyahu offers Eisenkot first turn",
         body=("Rival Eisenkot could serve first as premier in a unity "
               "government. He gives Netanyahu 24 hours to prove the "
               "offer is real."),
         source="Times of Israel · Al Jazeera", sure="ON RECORD"),
    dict(n="9", photo="small-gaza.jpg", badge="MSF TOLL: 17",
         kicker="GAZA CITY  ·  AID",
         head="Two MSF guards killed in clinic strike",
         body=("A Friday-night drone strike hits an MSF clinic; MSF "
               "condemns it on Saturday. Its Gaza staff toll reaches 17."),
         source="MSF · Al Jazeera", sure="CONFIRMED"),
    dict(n="10", photo="small-macys.jpg", badge="100 BALLOONS",
         kicker="NEW YORK  ·  CULTURE",
         head="Macy's 100th parade marches",
         body=("Delayed a day by a storm, the 100th parade steps off at "
               "08:30 ET — the first postponement in its 100 years — "
               "with 100 balloons."),
         source="AP · CBS", sure="OFFICIAL"),
    dict(n="11", photo="small-quake.jpg", badge="M5.0",
         kicker="LOS ANGELES  ·  QUAKES",
         head="M5.0 quake shakes the coast",
         body=("Struck at 17:30 UTC off Manhattan Beach, revised up from "
               "4.7. Felt across LA; no major damage reported."),
         source="USGS · CBS", sure="OFFICIAL"),
    dict(n="12", photo="small-algeria.jpg", badge="21.9% BY 4 PM",
         kicker="ALGIERS  ·  ELECTION",
         head="Algeria votes in local polls",
         body=("Turnout reaches 21.9% by 4 p.m. in nationwide communal "
               "and provincial elections."),
         source="Algérie Presse Service", sure="OFFICIAL"),
    dict(n="13", photo="small-canary.jpg", badge="14 DEAD",
         kicker="EL HIERRO  ·  MIGRATION",
         head="14 dead on a migrant boat",
         body=("Fourteen bodies are brought ashore after a boat carrying "
               "about 100 people is rescued off the Canary Islands."),
         source="EFE · Reuters", sure="REPORTED"),
]

ALSO = [
    "Mrauk-U market strike kills nine in Myanmar",
    "Ukraine hits Novoshakhtinsk refinery overnight",
    "Kyiv offers a Black Sea ceasefire to Moscow",
    "Taiwan backs nuclear power again, 7.43m–4.56m",
    "33 Chinese warplanes circle Taiwan",
    "Crete: 1,200+ migrants land; two dead off Gavdos",
    "Tirana rally turns violent; 34 hurt, nine police",
    "El Niño floods kill 34 in Ecuador; 2,000 families hit",
    "Army helicopter crashes in Peru; eight killed",
    "Russell takes Qatar GP pole; Mercedes 1–2",
    "Brentford stun Manchester United 4–0",
    "Wales thrash Japan 40–10 in London",
    "All Blacks beat England 26–8, take Nations title",
    "Davis Cup: Spain beat Britain into the final",
    "Malinin wins the NHK Trophy in Tokyo",
    "NZ post 356; India 116/6 on day two in Christchurch",
    "Iran's rial hits a record low, ~2.99m per dollar",
    "Saab wins a $492m radar order from Ukraine",
    "Eight states urge an early Palestinian vote in 2027",
    "France protests draw 44,500 people",
    "UN rapporteur Albanese arrives in Mexico",
    "Iran urges Iraq to reject US interference",
    "Estonia to shut five Russia crossings on 1 Dec",
    "UK pensions department hit by cyberattack",
    "Gukesh–Sindarov game four drawn, 2–2",
    "Adobe: Black Friday online sales hit $13.1bn",
    "Nasdaq +2.31%; S&P cuts France outlook, keeps A+",
]

NUMBERS = [
    ("10", "killed in the Kunar school blast"),
    ("110", "hurt, most of them children"),
    ("1,246", "drones Russia says it downed"),
    ("18–3", "ITLOS vote on Falklands oil"),
    ("56 of 88", "Coalition seats in Victoria"),
]

UTC_ITEMS = [
    ("00:00", "Taiwan polls open"),
    ("05:30", "Blast by a Kunar school"),
    ("07:00", "Victoria polls close"),
    ("13:30", "Macy's parade steps off"),
    ("15:27", "Taiwan tally reported"),
    ("17:30", "Quake off Los Angeles"),
]

CHIPS = [
    ("EUROPE 10", (22, 35, 63)),
    ("E. EUROPE 3", (52, 84, 130)),
    ("MIDDLE EAST 7", (140, 24, 16)),
    ("AFRICA 1", (166, 124, 42)),
    ("SOUTH ASIA 1", (31, 110, 96)),
    ("EAST ASIA 4", (47, 110, 58)),
    ("SE ASIA 2", (104, 74, 138)),
    ("OCEANIA 3", (178, 98, 24)),
    ("N. AMERICA 4", (84, 96, 110)),
    ("LATIN AMERICA 3", (122, 84, 44)),
    ("GLOBAL 2", (96, 96, 96)),
]

DATE_CHECK = [
    ("FRI 27 NOV", "Germany's €556bn budget passes · Mackenzie guilty over "
     "123 deaths · Uganda's Ebola mRNA trial launches · US disables "
     "'Pacific Archer' · Indonesia M7.7 quake · Quebec Bill 21 ruling"),
    ("THU 26 NOV", "Kuwait drone strike, 2 Italians killed · Nvidia halts "
     "AI server shipments"),
    ("SUN 29 NOV", "Not yet: Spain's snap election · OPEC+ decision · "
     "SpaceX USSF-380 · Libertadores final"),
    ("EARLIER", "COP31 talks collapse (22 Nov)"),
]

# lon/lat fractions of the map photo (equirectangular estimate).
PINS = [
    ("1", 0.693, 0.308),   # Kunar
    ("2", 0.836, 0.361),   # Taipei
    ("3", 0.903, 0.710),   # Melbourne
    ("4", 0.585, 0.222),   # Kyiv
    ("5", 0.769, 0.392),   # Moe Bye
    ("6", 0.630, 0.363),   # Riyadh
    ("7", 0.336, 0.787),   # Falklands
    ("8", 0.600, 0.315),   # Jerusalem (nudged up-left)
    ("9", 0.575, 0.360),   # Gaza City (nudged down-right)
    ("10", 0.294, 0.274),  # New York
    ("11", 0.167, 0.311),  # Los Angeles
    ("12", 0.508, 0.296),  # Algiers
    ("13", 0.450, 0.346),  # El Hierro
]


# ------------------------------------------------------------- sections

def draw_header(page, draw, y):
    """Top bar, masthead, red subhead. Returns the y below it."""
    f_top = font(SANS_BOLD, 11)
    draw.text((MARGIN, y), "THE WORLD IN ONE DAY", font=f_top, fill=INK)
    right = "40 STORIES  ·  11 REGIONS  ·  EVERY ITEM DATED"
    tw = draw.textlength(right, font=f_top)
    draw.text((W - MARGIN - tw, y), right, font=f_top, fill=MUTED)
    y += 16
    rule(draw, MARGIN, y, W - 2 * MARGIN, INK, 2)
    y += 8
    f_mast = font(SERIF_BLACK, 44)
    title = "Saturday 28 November 2026"
    tw = draw.textlength(title, font=f_mast)
    draw.text(((W - tw) / 2, y), title, font=f_mast, fill=INK)
    y += 52
    f_sub = font(SERIF_BI, 13)
    sub = ("Kunar school blast kills 10   •   Taiwan votes as jets circle"
           "   •   Labor loses Victoria after 12 years")
    tw = draw.textlength(sub, font=f_sub)
    draw.text(((W - tw) / 2, y), sub, font=f_sub, fill=RED)
    y += 20
    rule(draw, MARGIN, y, W - 2 * MARGIN, INK, 2)
    return y + 6


def draw_chips(page, draw, y):
    """Coloured region chips in one row. Returns the y below it."""
    fnt = font(SANS_BOLD, 9)
    gap = 5
    widths = [draw.textlength(t, font=fnt) + 14 for t, _ in CHIPS]
    total = sum(widths) + gap * (len(CHIPS) - 1)
    x = (W - total) / 2
    for (label, color), w in zip(CHIPS, widths):
        draw.rounded_rectangle([x, y, x + w, y + 17], radius=8, fill=color)
        draw.text((x + 7, y + 4), label, font=fnt, fill=WHITE)
        x += w + gap
    return y + 23


def draw_utc(page, draw, y):
    """Dark navy timeline strip. Returns the y below it."""
    h = 20
    draw.rectangle([MARGIN, y, W - MARGIN, y + h], fill=NAVY)
    f_b = font(SANS_BOLD, 9)
    f_r = font(SANS, 9)
    x = MARGIN + 8
    label = "SATURDAY IN UTC"
    draw.text((x, y + 5), label, font=f_b, fill=GOLD)
    x += draw.textlength(label, font=f_b) + 10
    draw.line([(x, y + 4), (x, y + h - 4)], fill=(120, 130, 155), width=1)
    x += 10
    for i, (t, what) in enumerate(UTC_ITEMS):
        seg = t + "  " + what
        draw.text((x, y + 5), t, font=f_b, fill=WHITE)
        x += draw.textlength(t, font=f_b) + 4
        draw.text((x, y + 5), what, font=f_r, fill=(214, 220, 232))
        x += draw.textlength(what, font=f_r)
        if i < len(UTC_ITEMS) - 1:
            draw.text((x, y + 5), "   •   ", font=f_r, fill=GOLD)
            x += draw.textlength("   •   ", font=f_r)
    return y + h + 6


def draw_numbers(page, draw, y):
    """Five big numbers with labels. Returns the y below it."""
    x0, x1 = MARGIN, W - MARGIN
    cw = (x1 - x0) / len(NUMBERS)
    f_num = font(SERIF_BLACK, 24)
    f_lab = font(SANS, 9)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = x0 + cw * i
        tw = draw.textlength(num, font=f_num)
        draw.text((cx + (cw - tw) / 2, y), num, font=f_num, fill=RED)
        lines = wrap(draw, lab, f_lab, cw - 12)
        ly = y + 30
        for ln in lines[:1]:
            tw = draw.textlength(ln, font=f_lab)
            draw.text((cx + (cw - tw) / 2, ly), ln, font=f_lab, fill=INK)
            ly += 11
        if i:
            draw.line([(cx, y + 2), (cx, y + 38)], fill=HAIR, width=1)
    rule(draw, MARGIN, y + 44, W - 2 * MARGIN, INK, 1)
    return y + 50


def draw_leads(page, draw, y):
    """Three photo leads side by side. Returns the y below them."""
    gap = 8
    cw = (W - 2 * MARGIN - 2 * gap) / 3
    photo_h = 104
    f_kick = font(SANS_BOLD, 9)
    f_head = font(SERIF_BOLD, 19)
    f_body = font(SANS, 10)
    f_src = font(SANS, 8)
    for i, lead in enumerate(LEADS):
        x = MARGIN + i * (cw + gap)
        photo = cover(os.path.join(ART, lead["photo"]), int(cw), photo_h)
        page.paste(photo, (int(x), y))
        draw.rectangle([x, y, x + cw, y + photo_h], outline=INK, width=1)
        disc(draw, x + 14, y + 14, 11, lead["n"], size=11)
        bw = draw.textlength(lead["badge"], font=font(SANS_BOLD, 8)) + 12
        badge(draw, x + cw - bw - 5, y + 5, lead["badge"])
        ty = y + photo_h + 4
        draw.text((x, ty), lead["kicker"], font=f_kick, fill=RED)
        ty += 12
        for ln in fit_lines(draw, lead["head"], f_head, cw, 2):
            draw.text((x, ty), ln, font=f_head, fill=INK)
            ty += 22
        ty += 2
        for ln in fit_lines(draw, lead["body"], f_body, cw, 3):
            draw.text((x, ty), ln, font=f_body, fill=(44, 40, 34))
            ty += 12
        by = y + photo_h + 4 + 12 + 44 + 2 + 36
        draw.text((x, by), lead["source"], font=f_src, fill=MUTED)
        chip_w = draw.textlength(lead["sure"], font=font(SANS_BOLD, 7)) + 8
        sure_chip(draw, x + cw - chip_w, by - 1, lead["sure"])
    return y + photo_h + 4 + 12 + 44 + 2 + 36 + 12


def section_head(page, draw, y, label):
    fnt = font(SANS_BOLD, 10)
    tw = draw.textlength(label, font=fnt)
    cx = (W - tw) / 2
    rule(draw, MARGIN, y + 7, cx - MARGIN - 10, HAIR, 1)
    draw.text((cx, y), label, font=fnt, fill=INK)
    rule(draw, cx + tw + 10, y + 7, W - MARGIN - (cx + tw + 10), HAIR, 1)
    return y + 13


def draw_grid(page, draw, y):
    """Ten small photo stories, 5 columns x 2 rows."""
    gap = 8
    cw = (W - 2 * MARGIN - 4 * gap) / 5
    photo_h = 56
    row_h = 138
    f_kick = font(SANS_BOLD, 8)
    f_head = font(SERIF_BOLD, 12)
    f_body = font(SANS, 8)
    f_src = font(SANS, 7)
    for idx, item in enumerate(SMALLS):
        r, c = divmod(idx, 5)
        x = MARGIN + c * (cw + gap)
        top = y + r * row_h
        photo = cover(os.path.join(ART, item["photo"]), int(cw), photo_h)
        page.paste(photo, (int(x), top))
        draw.rectangle([x, top, x + cw, top + photo_h], outline=INK, width=1)
        disc(draw, x + 10, top + 10, 8, item["n"], size=8)
        bw = draw.textlength(item["badge"], font=font(SANS_BOLD, 7)) + 10
        badge(draw, x + cw - bw - 4, top + 4, item["badge"], size=7)
        ty = top + photo_h + 3
        draw.text((x, ty), item["kicker"], font=f_kick, fill=RED)
        ty += 10
        for ln in fit_lines(draw, item["head"], f_head, cw, 2):
            draw.text((x, ty), ln, font=f_head, fill=INK)
            ty += 13
        ty += 1
        for ln in fit_lines(draw, item["body"], f_body, cw, 3):
            draw.text((x, ty), ln, font=f_body, fill=(44, 40, 34))
            ty += 10
        by = top + photo_h + 3 + 10 + 26 + 1 + 30
        draw.text((x, by), item["source"], font=f_src, fill=MUTED)
        chip_w = draw.textlength(item["sure"], font=font(SANS_BOLD, 6)) + 7
        sure_chip(draw, x + cw - chip_w, by - 1, item["sure"], size=6)
    return y + 2 * row_h


def draw_list(page, draw, y):
    """Numbered list of the remaining 27 stories, 3 columns x 9 rows."""
    f_num = font(SANS_BOLD, 9)
    f_txt = font(SANS, 9)
    cols, rows = 3, 9
    gap = 16
    cw = (W - 2 * MARGIN - (cols - 1) * gap) / cols
    for i, text in enumerate(ALSO):
        c, r = divmod(i, rows)
        x = MARGIN + c * (cw + gap)
        ty = y + r * 12
        n = str(14 + i)
        draw.text((x, ty), n, font=f_num, fill=RED)
        nx = x + draw.textlength(n, font=f_num) + 4
        draw.text((nx, ty), text, font=f_txt, fill=INK)
    return y + rows * 12 + 4


def draw_bottom(page, draw, y):
    """World map with numbered pins (left) + DATE CHECK box (right)."""
    band_h = 157
    map_w, map_h = 359, 145
    f_cap = font(SANS_BOLD, 9)
    cap = "WHERE IT HAPPENED  —  PINS 1–13 MATCH THE PICTURES"
    draw.text((MARGIN, y), cap, font=f_cap, fill=INK)
    my = y + 12
    mmap = Image.open(os.path.join(ART, "world-map.jpg")).convert("RGB")
    mw, mh = mmap.size
    crop_h = mw * map_h / map_w
    y0 = 40
    y1 = y0 + crop_h
    mmap = mmap.crop((0, int(y0), mw, int(y1)))
    mmap = mmap.resize((map_w, map_h), Image.LANCZOS)
    page.paste(mmap, (MARGIN, my))
    draw.rectangle([MARGIN, my, MARGIN + map_w, my + map_h],
                   outline=INK, width=1)
    for n, fx, fy in PINS:
        px = MARGIN + fx * map_w
        py = my + ((fy * mh - y0) / crop_h) * map_h
        disc(draw, px, py, 6, n, size=7)

    bx = MARGIN + map_w + 12
    bw = W - MARGIN - bx
    draw.rectangle([bx, y, bx + bw, y + band_h], outline=RED, width=2)
    f_t = font(SANS_BOLD, 10)
    draw.text((bx + 10, y + 6), "DATE CHECK  —  LEFT OUT, WRONG DAY",
              font=f_t, fill=RED)
    ty = y + 24
    f_day = font(SANS_BOLD, 9)
    f_txt = font(SANS, 9)
    for day, text in DATE_CHECK:
        draw.text((bx + 10, ty), day, font=f_day, fill=RED)
        dx = bx + 10 + draw.textlength(day, font=f_day) + 6
        for ln in wrap(draw, text, f_txt, bx + bw - 10 - dx):
            draw.text((dx, ty), ln, font=f_txt, fill=INK)
            ty += 12
        ty += 3
    return y + band_h


def draw_footer(page, draw, y):
    fnt = font(SANS, 8)
    line1 = ("Sources: Reuters, AP, AFP, BBC, ABC Australia, Focus Taiwan, "
             "CNA, Euronews, Al Jazeera, MSF, USGS, Adobe Analytics. Every "
             "story happened or was first reported on Saturday 28 November "
             "2026.")
    line2 = ("HOW SURE: OFFICIAL = an authority's own count or ruling  ·  "
             "CONFIRMED = two or more independent outlets  ·  REPORTED = "
             "one named outlet  ·  CLAIM = one side's word, unverified.  "
             "Photos are AI-generated illustrations of real events, not "
             "press photographs.")
    for i, ln in enumerate((line1, line2)):
        tw = draw.textlength(ln, font=fnt)
        draw.text(((W - tw) / 2, y + i * 11), ln, font=fnt, fill=MUTED)
    return y + 24


def build():
    page = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(page)
    y = 6
    y = draw_header(page, draw, y)
    y = draw_chips(page, draw, y)
    y = draw_utc(page, draw, y)
    y = draw_numbers(page, draw, y)
    y = draw_leads(page, draw, y)
    y = section_head(page, draw, y, "MORE FROM AROUND THE WORLD")
    y = draw_grid(page, draw, y)
    y = section_head(page, draw, y, "ALSO ON SATURDAY  —  27 MORE STORIES")
    y = draw_list(page, draw, y)
    y = draw_bottom(page, draw, y)
    y = draw_footer(page, draw, y + 2)
    print("final y:", y, "of", H)
    return page


if __name__ == "__main__":
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")
