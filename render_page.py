#!/usr/bin/env python3
"""Render the front page for 'The Sunday Ledger' - Sunday 6 December 2026.

Draws a single 1024x1024 newspaper front page with PIL and writes it to
entry.png next to this script. Every story on the page was verified from
live news sources on 6 December 2026 and names its source and date.
Run: python3 render_page.py
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 30
CONTENT = W - 2 * MARGIN  # 964

PAPER = (248, 244, 232)
CARD = (255, 253, 246)
INK = (20, 20, 20)
MUTED = (90, 86, 76)
RED = (163, 22, 33)
RULE = (40, 40, 40)
LIGHT_RULE = (180, 174, 158)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_BOLD = lambda s: font("DejaVuSerif-Bold.ttf", s)  # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)  # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)  # noqa: E731
SANS_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)  # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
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


def draw_spaced(draw, xy, text, fnt, fill, spacing=2):
    """Draw text with extra tracking between characters."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def draw_chart(draw, box, closes, labels):
    """Small line chart of BTC daily closes inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    pad_l, pad_r, pad_t, pad_b = 44, 8, 26, 24
    plot_w = x1 - x0 - pad_l - pad_r
    plot_h = y1 - y0 - pad_t - pad_b
    lo, hi = 40000, 60000

    def px(i, v):
        x = x0 + pad_l + plot_w * i / (len(closes) - 1)
        y = y0 + pad_t + plot_h * (1 - (v - lo) / (hi - lo))
        return x, y

    title_f = SANS_BOLD(12)
    draw.text((x0, y0), "BITCOIN DAILY CLOSE (USD)", font=title_f, fill=INK)
    lab_f = SANS(10)
    for val in (40000, 50000, 60000):
        gy = y0 + pad_t + plot_h * (1 - (val - lo) / (hi - lo))
        draw.line([(x0 + pad_l, gy), (x1 - pad_r, gy)], fill=(214, 208, 192), width=1)
        lab = f"${val // 1000}k"
        tw = draw.textlength(lab, font=lab_f)
        draw.text((x0 + pad_l - tw - 6, gy - 6), lab, font=lab_f, fill=MUTED)
    pts = [px(i, v) for i, v in enumerate(closes)]
    draw.line(pts, fill=RED, width=3, joint="curve")
    for (px_, py_), v, lab in zip(pts, closes, labels):
        draw.ellipse([px_ - 4, py_ - 4, px_ + 4, py_ + 4], fill=RED)
        txt = f"${v:,}"
        tw = draw.textlength(txt, font=lab_f)
        draw.text((px_ - tw / 2, py_ - 20), txt, font=lab_f, fill=INK)
        tw2 = draw.textlength(lab, font=lab_f)
        draw.text((px_ - tw2 / 2, y1 - pad_b + 6), lab, font=lab_f, fill=MUTED)
    draw.text((x0, y1 - pad_b + 6), "", font=lab_f, fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    title_f = SERIF_BOLD(58)
    title = "THE SUNDAY LEDGER"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 34), title, font=title_f, fill=INK)
    sub_f = SANS_BOLD(15)
    sub = "SUNDAY, 6 DECEMBER 2026  ·  WORLD NEWS IN ONE PAGE"
    sw = d.textlength(sub, font=sub_f)
    d.text(((W - sw) / 2, 104), sub, font=sub_f, fill=RED)
    d.line([(MARGIN, 128), (W - MARGIN, 128)], fill=RULE, width=3)
    d.line([(MARGIN, 133), (W - MARGIN, 133)], fill=RULE, width=1)

    # ---- Lead story -----------------------------------------------------
    lx, ly, lw = MARGIN, 148, CONTENT
    d.text((lx, ly), "MARKETS  —  LEAD STORY", font=SANS_BOLD(14), fill=RED)
    head_f = SERIF_BOLD(38)
    headline = "Bitcoin sinks to $43,700 as quantum scare wipes out $3.6bn"
    head_lines = wrap(d, headline, head_f, lw)
    assert len(head_lines) <= 2, head_lines
    y = draw_lines(d, lx, ly + 26, head_lines, head_f, INK, 46)

    body_f = SANS(17)
    body = (
        "Bitcoin traded at $43,728 on Sunday morning, down 26.6% in a week, "
        "after an NSA advisory urging a faster move to post-quantum "
        "cryptography set off forced selling. Saturday's low of $40,833 on "
        "Binance was the weakest since January 2024, and US spot bitcoin "
        "ETFs lost $1.25bn across Thursday and Friday."
    )
    text_w = 610
    body_lines = wrap(d, body, body_f, text_w)
    assert len(body_lines) <= 5, body_lines
    by = y + 12
    draw_lines(d, lx, by, body_lines, body_f, INK, 24)
    src_f = SANS_BOLD(13)
    d.text((lx, by + len(body_lines) * 24 + 12),
           "Sources: CoinGecko, FinanceFeeds — 6 December 2026",
           font=src_f, fill=MUTED)

    chart_box = (lx + text_w + 24, y + 4, lx + lw, y + 4 + 196)
    d.rectangle(chart_box, outline=LIGHT_RULE, width=1)
    inner = (chart_box[0] + 8, chart_box[1] + 8,
             chart_box[2] - 8, chart_box[3] - 8)
    draw_chart(d, inner, [52853, 45500, 43079, 45109],
               ["3 Dec", "4 Dec", "5 Dec", "6 Dec"])

    lead_bottom = ly + 26 + len(head_lines) * 46 + 12 + 5 * 24 + 12 + 18
    d.line([(MARGIN, lead_bottom + 14), (W - MARGIN, lead_bottom + 14)],
           fill=RULE, width=2)

    # ---- Small stories grid --------------------------------------------
    stories = [
        ("PAKISTAN",
         "Eight hostages killed in Reko Diq mine attack",
         "Baloch militants stormed a camp at the Reko Diq copper-gold "
         "project on Friday night. Türkiye condemned the attack on Sunday "
         "and stood by Pakistan.",
         "Source: TRT World — 6 December 2026"),
        ("UNITED STATES",
         "Fort Hood gunman executed by firing squad",
         "Nidal Hasan was executed in Texas, the first US military "
         "execution in 65 years. Witnesses called the scene 'surreal' "
         "and nearly silent.",
         "Source: Reuters — 6 December 2026"),
        ("STRAIT OF HORMUZ",
         "Five tankers on fire, Iran says",
         "Five oil tankers were reported ablaze in the Strait of Hormuz "
         "on Sunday, Iran said, in the latest flare-up around the vital "
         "shipping lane.",
         "Source: Jist Feed — 6 December 2026"),
        ("GAMBIA",
         "Gambia votes with marbles",
         "Gambians chose their president on Saturday by dropping glass "
         "marbles into drums. Results are due today; early counts put "
         "Barrow ahead in Banjul.",
         "Source: Jist Feed — 6 December 2026"),
        ("AUSTRALIA",
         "Under-16 social media ban hits 1.5m accounts",
         "Australia's ban on social media for under-16s has affected 1.5 "
         "million accounts, in a world-first crackdown on children's "
         "access.",
         "Source: Horizon — 6 December 2026"),
        ("SPORT",
         "Hadjar takes maiden F1 pole in Abu Dhabi",
         "Isack Hadjar claimed his first Formula 1 pole at the Abu Dhabi "
         "season finale, ahead of Max Verstappen.",
         "Source: IQMIA — 6 December 2026"),
    ]

    grid_top = lead_bottom + 34
    gap = 17
    card_w = (CONTENT - 2 * gap) // 3  # 310
    card_h = 216
    row_gap = 16
    for idx, (kicker, head, body_txt, src) in enumerate(stories):
        col, row = idx % 3, idx // 3
        cx = MARGIN + col * (card_w + gap)
        cy = grid_top + row * (card_h + row_gap)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CARD,
                    outline=RULE, width=1)
        d.rectangle([cx, cy, cx + card_w, cy + 4], fill=RED)
        px = cx + 13
        py = cy + 16
        draw_spaced(d, (px, py), kicker, SANS_BOLD(11), RED, spacing=1)
        hf = SERIF_BOLD(19)
        h_lines = wrap(d, head, hf, card_w - 26)
        assert len(h_lines) <= 2, (kicker, h_lines)
        hy = draw_lines(d, px, py + 24, h_lines, hf, INK, 23)
        bf = SANS(13)
        b_lines = wrap(d, body_txt, bf, card_w - 26)
        assert len(b_lines) <= 4, (kicker, b_lines)
        draw_lines(d, px, hy + 6, b_lines, bf, INK, 18)
        d.text((px, cy + card_h - 24), src, font=SANS(11), fill=MUTED)

    footer_y = grid_top + 2 * card_h + row_gap + 14
    d.line([(MARGIN, footer_y), (W - MARGIN, footer_y)], fill=RULE, width=1)
    foot_f = SANS(12)
    foot = ("All stories from Sunday 6 December 2026 (UTC)  ·  "
            "Each story names its source and date  ·  The Sunday Ledger")
    fw = d.textlength(foot, font=foot_f)
    d.text(((W - fw) / 2, footer_y + 10), foot, font=foot_f, fill=MUTED)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
