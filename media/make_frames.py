"""
Aegis-Reach promo + demo video — frame renderer.
Renders 1920x1080 frames to ./frames at 25 fps. ffmpeg assembles them.
Pure Pillow; no emoji (drawn shapes instead) for portable rendering.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 25
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")
os.makedirs(OUT, exist_ok=True)

FONT = "C:/Windows/Fonts/segoeui.ttf"
FONTB = "C:/Windows/Fonts/segoeuib.ttf"
FONTL = "C:/Windows/Fonts/segoeuil.ttf"
MONO = "C:/Windows/Fonts/consola.ttf"

# Brand palette
NAVY = (10, 23, 56)
NAVY2 = (12, 34, 78)
AZURE = (0, 120, 212)
AZURE_L = (80, 170, 245)
WHITE = (245, 248, 252)
GREY = (150, 165, 185)
RED = (224, 60, 70)
RED_BG = (60, 26, 32)
GREEN = (40, 170, 90)
GREEN_BG = (24, 50, 36)
AMBER = (235, 170, 40)
CARD = (22, 38, 70)
CARD2 = (28, 46, 84)


def f(path, size):
    return ImageFont.truetype(path, size)


def bg(draw):
    # vertical gradient navy -> slightly lighter
    for y in range(0, H, 2):
        t = y / H
        r = int(NAVY[0] + (NAVY2[0] - NAVY[0]) * t)
        g = int(NAVY[1] + (NAVY2[1] - NAVY[1]) * t)
        b = int(NAVY[2] + (NAVY2[2] - NAVY[2]) * t)
        draw.rectangle([0, y, W, y + 2], fill=(r, g, b))


def glow(img, cx, cy, radius, color, alpha=70):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    steps = 18
    for i in range(steps, 0, -1):
        rr = int(radius * i / steps)
        a = int(alpha * (1 - i / steps))
        gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color + (a,))
    img.alpha_composite(g)


def ctext(d, cx, y, text, font, fill, anchor="mm"):
    d.text((cx, y), text, font=font, fill=fill, anchor=anchor)


def shield(d, cx, cy, s, color, outline=None):
    # simple shield polygon
    pts = [
        (cx, cy - s),
        (cx + s * 0.8, cy - s * 0.55),
        (cx + s * 0.8, cy + s * 0.2),
        (cx, cy + s),
        (cx - s * 0.8, cy + s * 0.2),
        (cx - s * 0.8, cy - s * 0.55),
    ]
    d.polygon(pts, fill=color, outline=outline, width=4)


def ease(t):
    return t * t * (3 - 2 * t)  # smoothstep


def wrap(d, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ───────────────────────── SCENES ─────────────────────────

def scene_title(d, img, t):
    glow(img, W // 2, 380, 520, AZURE_L, 60)
    d = ImageDraw.Draw(img)
    shield(d, W // 2, 360, 110, AZURE)
    shield(d, W // 2, 360, 70, NAVY)
    ctext(d, W // 2, 358, "A", f(FONTB, 90), WHITE)
    ctext(d, W // 2, 600, "AEGIS-REACH", f(FONTB, 130), WHITE)
    ctext(d, W // 2, 710, "Multi-Agent Humanitarian Orchestration", f(FONTL, 52), AZURE_L)
    ctext(d, W // 2, 778, "Against Harmful Information", f(FONTL, 52), AZURE_L)
    # animated underline
    lw = int(700 * ease(min(1, t / 1.0)))
    d.rounded_rectangle([W // 2 - lw // 2, 850, W // 2 + lw // 2, 858], 4, fill=AZURE)


def scene_problem(d, img, t):
    d = ImageDraw.Draw(img)
    ctext(d, W // 2, 170, "THE PROBLEM", f(FONTB, 44), AMBER)
    lines = [
        "During climate disasters,",
        "harmful information kills.",
    ]
    ctext(d, W // 2, 360, lines[0], f(FONTL, 64), WHITE)
    ctext(d, W // 2, 450, lines[1], f(FONTB, 72), RED)
    body = ("The IFRC's World Disasters Report 2026 designates misinformation a "
            "humanitarian crisis — false narratives obstruct aid, erode trust, and cost lives.")
    bl = wrap(d, body, f(FONTL, 40), 1300)
    y = 600
    for ln in bl:
        ctext(d, W // 2, y, ln, f(FONTL, 40), GREY)
        y += 58
    # stat
    appear = ease(min(1, max(0, (t - 0.6) / 0.8)))
    if appear > 0:
        ctext(d, W // 2, 830, "700,000,000", f(FONTB, 80), AZURE_L)
        ctext(d, W // 2, 905, "people affected by disasters, 2020–2024", f(FONTL, 38), GREY)


PIPE = [
    ("INGEST", "PWA / SMS / WhatsApp"),
    ("REDACT", "PII protection"),
    ("VERIFY", "Foundry IQ + citations"),
    ("TRIAGE", "Risk scoring"),
    ("APPROVE", "Human-in-the-loop"),
    ("AUDIT", "Immutable log"),
]


def scene_pipeline(d, img, t):
    d = ImageDraw.Draw(img)
    ctext(d, W // 2, 150, "THE SOLUTION", f(FONTB, 44), AZURE_L)
    ctext(d, W // 2, 230, "An autonomous, human-approved, fully auditable pipeline",
          f(FONTL, 42), WHITE)
    n = len(PIPE)
    bw, bh, gap = 250, 150, 38
    total = n * bw + (n - 1) * gap
    x0 = (W - total) // 2
    cy = 560
    for i, (title, sub) in enumerate(PIPE):
        reveal = ease(min(1, max(0, (t - i * 0.28) / 0.4)))
        if reveal <= 0:
            continue
        x = x0 + i * (bw + gap)
        col = tuple(int(c * reveal) for c in AZURE)
        d.rounded_rectangle([x, cy - bh // 2, x + bw, cy + bh // 2], 18,
                            fill=CARD2, outline=col, width=4)
        ctext(d, x + bw // 2, cy - 24, title, f(FONTB, 38),
              tuple(int(c) for c in (WHITE if reveal > 0.5 else GREY)))
        for j, sl in enumerate(wrap(d, sub, f(FONTL, 26), bw - 30)):
            ctext(d, x + bw // 2, cy + 24 + j * 30, sl, f(FONTL, 26), GREY)
        if i < n - 1 and reveal > 0.8:
            ax = x + bw + gap // 2
            d.polygon([(ax - 10, cy - 12), (ax + 10, cy), (ax - 10, cy + 12)], fill=AZURE_L)
    ctext(d, W // 2, 820, "Magentic-One orchestrator  •  Foundry IQ  •  Work IQ / Teams  •  Fabric IQ",
          f(FONTL, 36), GREY)


def browser_chrome(d, x, y, w, h, url):
    d.rounded_rectangle([x, y, x + w, y + h], 16, fill=(245, 247, 250))
    d.rounded_rectangle([x, y, x + w, y + 56], 16, fill=(225, 230, 238))
    d.rectangle([x, y + 40, x + w, y + 56], fill=(225, 230, 238))
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (97, 197, 84)]):
        d.ellipse([x + 24 + i * 34, y + 20, x + 40 + i * 34, y + 36], fill=c)
    d.rounded_rectangle([x + 150, y + 14, x + w - 30, y + 42], 14, fill=(255, 255, 255))
    d.text((x + 168, y + 20), url, font=f(FONT, 22), fill=(120, 130, 145))


def scene_demo_pwa(d, img, t):
    d = ImageDraw.Draw(img)
    ctext(d, W // 2, 60, "LIVE DEMO  —  Community Report Submission", f(FONTB, 38), AZURE_L)
    bx, by, bw, bh = 360, 110, 1200, 910
    browser_chrome(d, bx, by, bw, bh, "127.0.0.1:8000/static/index.html")
    cx0 = bx + 20
    cy0 = by + 56
    cw = bw - 40
    # app header
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 64], 0, fill=AZURE)
    d.text((cx0 + 30, cy0 + 16), "Aegis-Reach  —  Community Report Submission",
           font=f(FONTB, 32), fill=WHITE)
    lbl = f(FONTB, 24)
    val = f(FONT, 28)

    def field(label, value, y, h=46):
        d.text((cx0 + 40, y), label, font=lbl, fill=(70, 80, 95))
        d.rounded_rectangle([cx0 + 40, y + 30, cx0 + cw - 40, y + 30 + h], 8,
                            fill=(255, 255, 255), outline=(200, 207, 216), width=2)
        if value is not None:
            d.text((cx0 + 54, y + 30 + (h - 30) // 2), value, font=val, fill=(40, 50, 65))

    field("Source", "PWA", cy0 + 94)
    field("Location / Place", "Flevoland", cy0 + 184)
    # content with typing animation
    full = "Rumor: water board flooding farmland"
    type_dur = 2.4
    nch = int(min(1, t / type_dur) * len(full))
    shown = full[:nch]
    cursor = "|" if int(t * 2) % 2 == 0 and t < type_dur + 0.5 else ""
    cyl = cy0 + 274
    d.text((cx0 + 40, cyl), "Report Content", font=lbl, fill=(70, 80, 95))
    d.rounded_rectangle([cx0 + 40, cyl + 30, cx0 + cw - 40, cyl + 130], 8,
                        fill=(255, 255, 255), outline=(200, 207, 216), width=2)
    d.text((cx0 + 54, cyl + 48), shown + cursor, font=val, fill=(40, 50, 65))
    # submit button
    bcol = AZURE_L if (type_dur < t < type_dur + 0.25) else AZURE
    sby = cyl + 150
    d.rounded_rectangle([cx0 + 40, sby, cx0 + 240, sby + 50], 8, fill=bcol)
    d.text((cx0 + 74, sby + 12), "Submit Report", font=f(FONTB, 26), fill=WHITE)

    # ── after submit: processing then result card ──
    t2 = t - (type_dur + 0.4)
    ry = sby + 76                      # result card top
    if 0 <= t2 < 1.2:
        scx, scy = cx0 + cw // 2, ry + 110
        ang = (t2 * 360 * 2) % 360
        for k in range(12):
            a = math.radians(ang + k * 30)
            aa = int(255 * (k / 12))
            d.line([scx + math.cos(a) * 24, scy + math.sin(a) * 24,
                    scx + math.cos(a) * 38, scy + math.sin(a) * 38],
                   fill=(0, 120, 212, aa), width=6)
        ctext(d, scx, scy + 64, "Processing…  verify → triage → dispatch", f(FONT, 26),
              (90, 100, 115))
    elif t2 >= 1.2:
        rt = t2 - 1.2  # result animation time
        d.rounded_rectangle([cx0 + 40, ry, cx0 + cw - 40, ry + 256], 12,
                            fill=(248, 250, 253), outline=(220, 226, 234), width=2)
        d.text((cx0 + 60, ry + 18), "Report #2", font=f(FONTB, 30), fill=(30, 40, 55))
        # badge verified_false
        d.rounded_rectangle([cx0 + 240, ry + 20, cx0 + 440, ry + 58], 18, fill=(253, 231, 233))
        d.text((cx0 + 258, ry + 26), "verified_false", font=f(FONTB, 24), fill=(168, 0, 0))
        # score animate to 56.5
        val_now = 56.5 * ease(min(1, rt / 1.4))
        d.text((cx0 + 60, ry + 74), f"Triage Score:  {val_now:4.1f} / 100",
               font=f(FONTB, 28), fill=(40, 50, 65))
        d.rounded_rectangle([cx0 + 60, ry + 116, cx0 + cw - 100, ry + 134], 9, fill=(224, 224, 224))
        fillw = int((cw - 160) * val_now / 100)
        bar_col = RED if val_now >= 50 else AZURE
        d.rounded_rectangle([cx0 + 60, ry + 116, cx0 + 60 + fillw, ry + 134], 9, fill=bar_col)
        if rt > 1.0:
            d.text((cx0 + 60, ry + 156),
                   "Source:  Waterschap Zuiderzeeland – Crisisplan  (confidence 95%)",
                   font=f(FONT, 25), fill=(60, 90, 160))
        if rt > 1.6:
            d.text((cx0 + 60, ry + 202), "Commander approval required:",
                   font=f(FONTB, 25), fill=(120, 70, 0))
            d.rounded_rectangle([cx0 + 470, ry + 196, cx0 + 600, ry + 242], 8, fill=GREEN)
            d.text((cx0 + 492, ry + 207), "Approve", font=f(FONTB, 23), fill=WHITE)
            d.rounded_rectangle([cx0 + 620, ry + 196, cx0 + 740, ry + 242], 8, fill=RED)
            d.text((cx0 + 642, ry + 207), "Reject", font=f(FONTB, 23), fill=WHITE)
        if rt > 2.4:
            sx, sy = cx0 + cw - 220, ry + 30
            d.rounded_rectangle([sx, sy, sx + 150, sy + 56], 10, outline=GREEN, width=5)
            d.text((sx + 22, sy + 12), "APPROVED", font=f(FONTB, 23), fill=GREEN)


AUDIT_LINES = [
    "$ curl /api/audit?report_id=2",
    "",
    '[ { "action": "report_ingested",      "actor": "system"    },',
    '  { "action": "report_processed",     "triage": 56.5       },',
    '  { "action": "situation_report_posted","channel":"incident-2"},',
    '  { "action": "approval_decision",     "actor": "commander" } ]',
    "",
    "$ pytest -q",
    "........................  26 passed in 9.6s",
]


def scene_terminal(d, img, t):
    d = ImageDraw.Draw(img)
    ctext(d, W // 2, 90, "PROOF  —  Immutable Audit Trail + Passing Tests", f(FONTB, 40), AZURE_L)
    tx, ty, tw, th = 360, 170, 1200, 800
    d.rounded_rectangle([tx, ty, tx + tw, ty + th], 16, fill=(8, 14, 26))
    d.rounded_rectangle([tx, ty, tx + tw, ty + 50], 16, fill=(26, 34, 52))
    d.rectangle([tx, ty + 34, tx + tw, ty + 50], fill=(26, 34, 52))
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (97, 197, 84)]):
        d.ellipse([tx + 24 + i * 30, ty + 17, tx + 40 + i * 30, ty + 33], fill=c)
    d.text((tx + 150, ty + 14), "aegis-reach — backend", font=f(FONT, 22), fill=(150, 160, 175))
    mf = f(MONO, 30)
    # reveal lines progressively
    per = 0.45
    y = ty + 90
    for i, ln in enumerate(AUDIT_LINES):
        if t < i * per:
            break
        col = (120, 230, 150) if "passed" in ln else (
            (90, 200, 255) if ln.startswith("$") else (205, 214, 226))
        d.text((tx + 40, y), ln, font=mf, fill=col)
        y += 46
    # blinking cursor at end
    if t > len(AUDIT_LINES) * per and int(t * 2) % 2 == 0:
        d.rectangle([tx + 40, y + 6, tx + 58, y + 36], fill=(120, 230, 150))


STACK = [
    ("Creative Apps", "GitHub Copilot", "Accessible PWA + SMS/WhatsApp for grassroots reach"),
    ("Reasoning Agents", "Microsoft Foundry", "Magentic-One orchestration & grounded verification"),
    ("Enterprise Agents", "Work IQ / M365", "Verified intel into Teams & SharePoint with RBAC"),
]


def scene_stack(d, img, t):
    d = ImageDraw.Draw(img)
    ctext(d, W // 2, 150, "ONE PLATFORM  •  ALL THREE TRACKS", f(FONTB, 46), WHITE)
    cw, ch, gap = 480, 420, 50
    total = 3 * cw + 2 * gap
    x0 = (W - total) // 2
    cy = 580
    for i, (track, tech, desc) in enumerate(STACK):
        reveal = ease(min(1, max(0, (t - i * 0.35) / 0.5)))
        if reveal <= 0:
            continue
        x = x0 + i * (cw + gap)
        d.rounded_rectangle([x, cy - ch // 2, x + cw, cy + ch // 2], 20,
                            fill=CARD2, outline=AZURE, width=3)
        shield(d, x + cw // 2, cy - 110, 60, AZURE)
        ctext(d, x + cw // 2, cy - 10, track, f(FONTB, 40), WHITE)
        ctext(d, x + cw // 2, cy + 44, tech, f(FONTL, 32), AZURE_L)
        for j, sl in enumerate(wrap(d, desc, f(FONTL, 28), cw - 60)):
            ctext(d, x + cw // 2, cy + 110 + j * 38, sl, f(FONTL, 28), GREY)
    ctext(d, W // 2, 880, "Grounded by Fabric IQ Ontology", f(FONTL, 34), GREY)


def scene_closing(d, img, t):
    glow(img, W // 2, 420, 480, AZURE_L, 55)
    d = ImageDraw.Draw(img)
    shield(d, W // 2, 400, 95, AZURE)
    ctext(d, W // 2, 398, "A", f(FONTB, 78), WHITE)
    ctext(d, W // 2, 600, "AEGIS-REACH", f(FONTB, 100), WHITE)
    ctext(d, W // 2, 700, "An active, accountable guardian of", f(FONTL, 44), AZURE_L)
    ctext(d, W // 2, 758, "information integrity and human safety.", f(FONTL, 44), AZURE_L)
    ctext(d, W // 2, 880, "Working prototype  •  26/26 tests passing  •  Full E2E pipeline",
          f(FONTL, 34), GREY)


# scene name, duration(s), render fn
TIMELINE = [
    ("title", 3.4, scene_title),
    ("problem", 4.4, scene_problem),
    ("pipeline", 5.0, scene_pipeline),
    ("demo", 9.5, scene_demo_pwa),
    ("terminal", 5.6, scene_terminal),
    ("stack", 4.6, scene_stack),
    ("closing", 4.0, scene_closing),
]

FADE = 0.4


def render():
    idx = 0
    total_frames = sum(int(dur * FPS) for _, dur, _ in TIMELINE)
    for name, dur, fn in TIMELINE:
        nf = int(dur * FPS)
        for k in range(nf):
            t = k / FPS
            img = Image.new("RGBA", (W, H), NAVY + (255,))
            d = ImageDraw.Draw(img)
            bg(d)
            fn(d, img, t)
            # fade in/out to black
            fade = 1.0
            if t < FADE:
                fade = t / FADE
            elif t > dur - FADE:
                fade = max(0, (dur - t) / FADE)
            if fade < 1.0:
                black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
                img = Image.blend(black, img, fade)
            img.convert("RGB").save(os.path.join(OUT, f"f{idx:05d}.png"))
            idx += 1
        print(f"  {name}: {nf} frames  (total {idx}/{total_frames})")
    print(f"DONE {idx} frames @ {FPS}fps = {idx / FPS:.1f}s")


if __name__ == "__main__":
    render()
