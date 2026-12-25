"""Özgün, konuya göre çizilmiş video arka planları (telif sorunu yok).  Kullanım: python3 engine/bg.py  -> engine/bg/<ad>.jpg (node + playwright)"""
import os, random
import subprocess

W, H = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bg")

def r(x, y, w, h, c, rx=0, o=1, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}" opacity="{o}" {extra}/>'
def ci(x, y, rad, c, o=1):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}" opacity="{o}"/>'
def el(x, y, a, b, c, o=1):
    return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" opacity="{o}"/>'
def pg(pts, c, o=1):
    return f'<polygon points="{pts}" fill="{c}" opacity="{o}"/>'
def ln(x1, y1, x2, y2, c, w=6, o=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'
def sky(a, b, id="g"):
    return f'<defs><linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>' + r(0, 0, W, H, f"url(#{id})")
def lamp(x, y, c="#ffd27a"):
    return ln(x, 0, x, y, "#222", 6) + pg(f"{x-90},{y+80} {x+90},{y+80} {x+40},{y} {x-40},{y}", "#2b2b33") + el(x, y + 95, 70, 22, c) + pg(f"{x-70},{y+95} {x+70},{y+95} {x+260},{y+560} {x-260},{y+560}", c, .13)
def plant(x, y, s=1.0, c="#3f9b6a"):
    g = "".join(el(x + dx * s, y - dy * s, 34 * s, 92 * s, c, .95).replace("/>", f' transform="rotate({a} {x+dx*s} {y-dy*s})"/>') for dx, dy, a in ((-70, 90, -38), (0, 150, 0), (70, 90, 38), (-35, 130, -18), (38, 130, 20)))
    return g + pg(f"{x-75*s},{y-20*s} {x+75*s},{y-20*s} {x+55*s},{y+110*s} {x-55*s},{y+110*s}", "#c96f4a")
def window(x, y, w, h, view, frame="#f3e9da"):
    cid = f"w{int(x)}{int(y)}"
    return f'<clipPath id="{cid}">{r(x, y, w, h, "#000")}</clipPath><g clip-path="url(#{cid})">{view}</g>' + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{frame}" stroke-width="22"/>' + ln(x + w / 2, y, x + w / 2, y + h, frame, 14) + ln(x, y + h * .5, x + w, y + h * .5, frame, 14)
def city(y0, c, seed, lit="#ffd98a", base=H, n=14):
    rnd = random.Random(seed); out = ""; x = -20
    while x < W:
        bw, bh = rnd.randint(90, 180), rnd.randint(180, 620)
        out += r(x, y0 - bh, bw, base - y0 + bh, c)
        for yy in range(int(y0 - bh + 30), int(y0 - 20), 62):
            for xx in range(x + 18, x + bw - 28, 44):
                if rnd.random() < .35: out += r(xx, yy, 20, 28, lit, 3, .9)
        x += bw + rnd.randint(4, 20)
    return out
def shelf(y, seed, cols=("#e4572e", "#f2b134", "#4f9d69", "#3f7cac", "#8e5ea2", "#d9d2c5")):
    rnd = random.Random(seed); out = r(0, y, W, 24, "#5a3a22"); x = 20
    while x < W - 40:
        bw, bh = rnd.randint(28, 58), rnd.randint(140, 230)
        out += r(x, y - bh, bw, bh, rnd.choice(cols), 4); x += bw + 5
    return out
def table(y, c="#8a5a36"):
    return r(0, y, W, 46, c, 10) + r(0, y + 46, W, H - y, "#3a2618")
def cup(x, y, c="#fff"):
    return r(x, y - 100, 110, 100, c, 22) + f'<path d="M{x+110} {y-80} q55 0 40 40 q-10 25 -45 22" stroke="{c}" stroke-width="16" fill="none"/>' + "".join(f'<path d="M{x+25+i*30} {y-125} q-22 -35 0 -65 q22 -30 0 -62" stroke="#fff" stroke-width="9" fill="none" opacity=".35"/>' for i in range(3))
def hills(y, c, amp, ph):
    return f'<path d="M0 {y} C {270+ph} {y-amp}, {540+ph} {y+amp}, {810+ph} {y-amp*.6} S 1080 {y}, 1080 {y} L1080 {H} L0 {H}Z" fill="{c}"/>'
def cloud(x, y, s, c="#fff", o=.8):
    return el(x, y, 130 * s, 50 * s, c, o) + ci(x - 40 * s, y - 30 * s, 55 * s, c, o) + ci(x + 40 * s, y - 42 * s, 70 * s, c, o)

def restaurant():
    s = sky("#5a1f2b", "#2a0e16") + "".join(r(x, 0, 14, 1250, "#7a2f3b", 0, .5) for x in range(40, W, 120))
    s += window(120, 420, 340, 520, sky("#1b2a52", "#46355e", "v1") + city(930, "#101a33", 3), "#d8b46a") + window(620, 420, 340, 520, sky("#1b2a52", "#46355e", "v2") + city(930, "#101a33", 8), "#d8b46a")
    s += lamp(300, 150) + lamp(780, 210)
    s += el(540, 1520, 620, 150, "#f4ede2") + r(0, 1520, W, 400, "#e9dfce")
    return s + el(300, 1500, 150, 45, "#fff") + el(780, 1500, 150, 45, "#fff") + ci(540, 1370, 26, "#ffb347") + r(526, 1390, 28, 110, "#fff2d0") + plant(80, 1400, .9)
def studio():
    s = sky("#1d0f45", "#3b1670")
    s += "".join(pg(f"{x},{y} {x+150},{y} {x+75},{y+130}", "#4b2a86", .55) for y in range(0, 1100, 150) for x in range((y // 150) % 2 * 75, W, 150))
    s += r(430, 520, 220, 360, "#c9c4d8", 110) + "".join(ln(460, y, 620, y, "#7d769a", 8) for y in range(600, 800, 40)) + f'<path d="M380 740 q0 220 160 220 q160 0 160 -220" stroke="#8e86ad" stroke-width="28" fill="none"/>' + r(522, 960, 36, 300, "#8e86ad")
    s += "".join(f'<circle cx="540" cy="700" r="{v}" fill="none" stroke="#ff9f1c" stroke-width="7" opacity="{.6-v/1300}"/>' for v in (260, 370, 480, 590))
    return s + table(1330, "#2b1b55")
def meeting():
    s = sky("#d9e4ea", "#9fb4c2")
    s += window(70, 260, 940, 620, sky("#8ec5e8", "#d6ecf7", "v1") + city(900, "#6c87a0", 11, "#eaf6ff"), "#44525f")
    s += r(160, 960, 420, 260, "#fff", 10) + ln(200, 1160, 270, 1080, "#2a7de1", 12) + ln(270, 1080, 350, 1120, "#2a7de1", 12) + ln(350, 1120, 520, 1000, "#2a7de1", 12)
    s += "".join(r(x, 1220, 180, 330, "#2f3e4e", 60) for x in (90, 320, 590, 820))
    return s + el(540, 1560, 640, 140, "#8a5a36") + r(0, 1560, W, 360, "#6d4527") + r(250, 1470, 170, 40, "#333", 8) + cup(720, 1500) + plant(980, 1150, 1.1)
def shop():
    s = sky("#f7b7a3", "#e8808a")
    s += r(80, 380, 920, 18, "#6b3b52", 9)
    for i, c in enumerate(("#2a9d8f", "#e9c46a", "#264653", "#f4a261", "#8d5a97", "#457b9d", "#fff")):
        x = 140 + i * 130
        s += f'<path d="M{x} 400 q0 -30 22 -30" stroke="#6b3b52" stroke-width="8" fill="none"/>' + pg(f"{x-55},470 {x-20},430 {x+20},430 {x+55},470 {x+40},520 {x+30},505 {x+45},{800+i%3*60} {x-45},{800+i%3*60} {x-30},505 {x-40},520", c)
    s += r(680, 950, 300, 640, "#8a4f62", 150) + r(710, 990, 240, 570, "#cfe8f5", 120) + ln(750, 1080, 860, 990, "#fff", 14, .7)
    s += "".join(r(90, 1360 - i * 110, 360, 90, c, 12) for i, c in enumerate(("#e9c46a", "#2a9d8f", "#fff")))
    return s + r(0, 1590, W, 330, "#b98263") + "".join(ln(x, 1590, x - 120, H, "#9c6a4f", 6) for x in range(0, 1300, 150))
def airport():
    s = sky("#6fb7ff", "#ffd9a8")
    s += cloud(240, 420, 1) + cloud(820, 300, .8)
    s += f'<g transform="translate(540 640) rotate(-12)">{el(0,0,330,55,"#fff")}{pg("-40,0 -190,210 -100,215 100,10","#dfe7f2")}{pg("-30,-5 -160,-190 -90,-195 90,-10","#c7d2e3")}{pg("-300,-10 -370,-130 -320,-135 -230,-15","#ff6b4a")}' + "".join(ci(-150 + i * 55, -12, 12, "#4a6fa5") for i in range(8)) + "</g>"
    s += r(0, 1080, W, 840, "#4d5d73") + r(0, 1080, W, 30, "#e8edf4") + "".join(r(x, 700, 26, 420, "#2f3b4d", 0, .85) for x in range(20, W, 260))
    s += r(120, 1270, 840, 180, "#14202f", 24) + "".join(r(170, 1305 + i * 45, 420, 20, "#ffcf4d", 4) + r(720, 1305 + i * 45, 180, 20, "#7fe0a0", 4) for i in range(3))
    return s + r(160, 1600, 190, 250, "#e4572e", 34) + r(210, 1540, 90, 80, "none", 20, 1, 'stroke="#222" stroke-width="18"') + r(400, 1660, 160, 190, "#2a9d8f", 30)
def cafe():
    s = sky("#c98d5b", "#8d5634")
    s += r(110, 250, 860, 380, "#243b2f", 18) + "".join(ln(180, y, 180 + w, y, "#f1f5e9", 12, .8) for y, w in ((340, 420), (420, 300), (500, 500))) + cup(800, 540, "#f1f5e9")
    s += shelf(880, 5, ("#f3e9da", "#d9a066", "#6b3f2a", "#c0504d")) + lamp(200, 650) + lamp(880, 650)
    s += r(0, 1180, W, 70, "#4a2c1b") + r(0, 1250, W, 670, "#6b4129") + "".join(r(x, 1300, 12, 600, "#55331f") for x in range(60, W, 130))
    s += r(640, 940, 300, 240, "#c9ced6", 26) + r(680, 990, 220, 60, "#333", 8) + ci(720, 1100, 18, "#ff6b4a") + ci(780, 1100, 18, "#444")
    return s + cup(170, 1180) + cup(340, 1180, "#ffd9a8")
def desk():
    s = sky("#2f6f73", "#1d494e")
    s += window(560, 260, 420, 560, sky("#ffcf8a", "#ff9e7a", "v1") + ci(770, 560, 90, "#fff2c2") + hills(720, "#8a5a72", 60, 0))
    s += r(100, 340, 330, 250, "#f4ede2", 8) + el(265, 480, 90, 60, "#e4572e") + r(100, 640, 330, 250, "#e9c46a", 8) + ci(265, 765, 70, "#264653")
    s += shelf(1060, 12) + table(1400, "#a6714a")
    s += r(350, 1090, 390, 270, "#1c1f26", 18) + r(372, 1112, 346, 226, "#79c6ff", 8) + r(280, 1365, 530, 36, "#c9ced6", 14)
    return s + cup(120, 1400) + plant(940, 1290, 1.2)
def examhall():
    s = sky("#e9e2d0", "#c9bfa6")
    s += "".join(r(x, 200, 200, 640, "#9db7cf", 100) + ln(x + 100, 220, x + 100, 840, "#fff", 10) + ln(x, 520, x + 200, 520, "#fff", 10) for x in (90, 440, 790))
    s += ci(540, 1010, 110, "#fff") + ci(540, 1010, 96, "#2d3142") + ci(540, 1010, 82, "#fff") + ln(540, 1010, 540, 950, "#2d3142", 10) + ln(540, 1010, 590, 1030, "#e4572e", 8)
    s += r(0, 1180, W, 740, "#8c7355")
    for row, y in enumerate((1260, 1460, 1700)):
        for i in range(3 + row % 2):
            x = 80 + i * 320 - (row % 2) * 130
            s += r(x, y, 230 + row * 20, 40, "#d8b98c", 8) + r(x + 50, y - 26, 110, 30, "#fff", 3) + r(x + 20, y + 40, 18, 100, "#5d4630") + r(x + 190, y + 40, 18, 100, "#5d4630")
    return s
def library():
    s = sky("#3b2416", "#1f120b")
    for i, y in enumerate((330, 600, 870, 1140, 1410)): s += shelf(y, 20 + i)
    s += r(0, 1600, W, 320, "#4a2f1d") + ln(760, 0, 640, H, "#c89b62", 26) + ln(930, 0, 810, H, "#c89b62", 26) + "".join(ln(755 - i * 8.6, 100 + i * 140, 925 - i * 8.6, 100 + i * 140, "#c89b62", 18) for i in range(12))
    return s + el(230, 1560, 190, 50, "#d9a441", .5) + r(215, 1420, 30, 150, "#b8860b") + pg("130,1440 330,1440 290,1340 170,1340", "#2f7d5b")
def classroom():
    s = sky("#f2dfae", "#e0c181")
    s += r(70, 300, 940, 640, "#8a5a36", 16) + r(100, 330, 880, 580, "#1f4d3a", 6)
    s += "".join(ln(170, y, 170 + w, y, "#e9f3ea", 9, .65) for y, w in ((430, 380), (520, 610), (610, 290))) + "".join(ci(640 + i * 70, 760, 30, "none") for i in range(3)) + ln(200, 720, 330, 850, "#ff8c7a", 16) + ln(330, 720, 200, 850, "#ff8c7a", 16)
    s += r(0, 1120, W, 800, "#b9845a")
    for y in (1220, 1450, 1700):
        for x in (60, 420, 780): s += r(x, y, 260, 46, "#e6b87d", 10) + r(x + 30, y + 46, 20, 150, "#666") + r(x + 210, y + 46, 20, 150, "#666")
    return s + ci(930, 190, 70, "#fff") + ln(930, 190, 930, 145, "#333", 8) + ln(930, 190, 965, 200, "#333", 8)
def park():
    s = sky("#9bdcff", "#e6f8ff") + ci(860, 300, 110, "#ffe27a") + cloud(260, 360, 1.1) + cloud(640, 560, .7)
    s += hills(1050, "#9bd18b", 110, -80) + hills(1200, "#6fbb6a", 80, 120)
    for x, y, k in ((140, 1050, 1.1), (330, 960, .7), (900, 1080, 1.25), (740, 980, .6)):
        s += r(x - 16 * k, y, 32 * k, 190 * k, "#7a5134") + ci(x, y - 30 * k, 110 * k, "#2f8f5b") + ci(x - 70 * k, y + 20 * k, 70 * k, "#38a267") + ci(x + 70 * k, y + 20 * k, 70 * k, "#277c4e")
    s += f'<path d="M470 1190 C 700 1400, 280 1600, 420 1920 L 860 1920 C 640 1600, 900 1380, 540 1190Z" fill="#e8d3a2"/>'
    return s + r(760, 1500, 260, 26, "#8a5a36", 8) + r(760, 1440, 260, 22, "#8a5a36", 8) + r(780, 1520, 20, 90, "#444") + r(980, 1520, 20, 90, "#444")
def kitchen():
    s = sky("#fff0c9", "#ffd98f")
    s += "".join(r(x, y, 112, 112, "#fff8e6", 8, .7) for y in range(880, 1240, 124) for x in range(6, W, 124))
    s += window(300, 240, 480, 520, sky("#ffb37a", "#ffe9a8", "v1") + ci(540, 640, 130, "#fff6cf") + hills(690, "#7fb77e", 50, 0), "#fff")
    s += r(40, 320, 220, 420, "#3f8f8a", 18) + r(820, 320, 220, 420, "#3f8f8a", 18) + ci(230, 530, 12, "#fff") + ci(850, 530, 12, "#fff")
    s += r(0, 1240, W, 60, "#6e4a33") + r(0, 1300, W, 620, "#3f8f8a") + "".join(r(x, 1350, 320, 500, "#4aa19b", 16) + r(x + 120, 1400, 80, 16, "#fff", 8) for x in (25, 380, 735))
    s += r(130, 1060, 200, 180, "#e4572e", 46) + r(170, 1040, 40, 30, "#8b2f1b") + r(250, 1040, 40, 30, "#8b2f1b")
    return s + el(580, 1225, 160, 30, "#fff") + ci(540, 1200, 42, "#f2b134") + cup(800, 1240, "#fff") + plant(980, 1130, .8)
def street():
    s = sky("#ff9a76", "#ffd3a5") + ci(540, 620, 190, "#fff1c4")
    s += city(1150, "#5b3a6e", 31, "#ffe29a", 1300)
    s += r(0, 1180, W, 740, "#3d3a4b") + r(0, 1180, W, 110, "#8d8798") + "".join(pg(f"{500},{y} {580},{y} {590+i*6},{y+110} {490-i*6},{y+110}", "#f7e7a6") for i, y in enumerate((1330, 1520, 1710)))
    for x in (110, 960): s += r(x, 760, 22, 500, "#2a2535") + ci(x + 11, 750, 42, "#ffe9a8")
    return s + r(170, 1360, 260, 110, "#2a9d8f", 34) + r(215, 1310, 160, 70, "#8fd3c8", 26) + ci(220, 1475, 34, "#1b1b22") + ci(380, 1475, 34, "#1b1b22")
def station():
    s = sky("#20344d", "#456282")
    s += "".join(f'<path d="M{x} 700 q180 -520 360 0" stroke="#8fa9c6" stroke-width="22" fill="none"/>' for x in (0, 360, 720))
    s += ci(540, 360, 86, "#fff") + ln(540, 360, 540, 305, "#222", 9) + ln(540, 360, 580, 380, "#222", 9)
    s += r(-60, 800, 1000, 440, "#d94f45", 90) + "".join(r(x, 870, 170, 170, "#bfe3ff", 24) for x in (20, 240, 460, 680)) + r(-60, 1100, 1000, 40, "#fff") + ci(130, 1250, 55, "#1d1d24") + ci(720, 1250, 55, "#1d1d24")
    s += r(0, 1300, W, 620, "#7d8794") + r(0, 1330, W, 36, "#ffd23f") + "".join(ln(x, 1366, x - 150, H, "#6c7582", 6) for x in range(0, 1400, 170))
    return s
def nightoffice():
    s = sky("#070b1f", "#1c2554") + "".join(ci(random.Random(i).randint(0, W), random.Random(i * 7).randint(0, 700), 3, "#fff", .7) for i in range(1, 70)) + ci(880, 260, 80, "#f4f1d0") + ci(850, 240, 70, "#0d1330")
    s += city(1200, "#0b1030", 44, "#ffd166", 1350)
    s += "".join(ln(x, 0, x, 1350, "#39427a", 16) for x in (30, 370, 710, 1050)) + ln(0, 760, W, 760, "#39427a", 16)
    s += table(1420, "#2c2f4a") + r(600, 1150, 330, 230, "#11131f", 16) + r(620, 1170, 290, 190, "#5ad1ff", 8, .85) + r(690, 1380, 150, 40, "#333")
    return s + pg("130,1230 300,1230 260,1120 170,1120", "#ff9f1c") + r(205, 1230, 20, 190, "#888") + pg("130,1230 300,1230 470,1420 0,1420", "#ffce6b", .2) + cup(420, 1420, "#c9c4d8")
def rain():
    rnd = random.Random(5)
    s = sky("#2c3e57", "#566f8c") + city(1150, "#1d2b40", 52, "#ffe29a", 1300)
    s += r(0, 1200, W, 720, "#222d3d")
    for x, y, c in ((90, 1330, "#c0392b"), (420, 1520, "#e9c46a"), (650, 1310, "#3f7cac"), (180, 1690, "#e8e8e8")):
        s += r(x, y, 330, 120, c, 44) + r(x + 60, y - 58, 200, 76, c, 30) + r(x + 85, y - 42, 150, 50, "#aeddff", 14) + ci(x + 70, y + 120, 36, "#111") + ci(x + 260, y + 120, 36, "#111") + ci(x + 318, y + 45, 18, "#fff3a0") + el(x + 165, y + 190, 190, 16, c, .3)
    s += r(960, 640, 70, 230, "#111", 30) + ci(995, 690, 26, "#ff4d4d") + ci(995, 755, 26, "#665500") + ci(995, 820, 26, "#0b4d2a") + r(985, 870, 20, 400, "#111")
    return s + "".join(ln(x := rnd.randint(0, W), y := rnd.randint(0, H), x - 16, y + 60, "#cfe4ff", 4, .45) for _ in range(230))
def homecall():
    s = sky("#b8a4e3", "#8a74c4")
    s += r(80, 300, 920, 660, "#20232e", 34) + r(110, 330, 860, 600, "#2f3446", 16)
    for i, (x, y, c) in enumerate(((135, 355, "#f4a261"), (555, 355, "#2a9d8f"), (135, 640, "#457b9d"), (555, 640, "#e76f8a"))):
        s += r(x, y, 390, 265, c, 18) + ci(x + 195, y + 100, 52, "#ffe0c2") + el(x + 195, y + 235, 105, 70, "#2b2d42")
    s += r(500, 960, 80, 150, "#20232e") + r(380, 1100, 320, 30, "#20232e", 12) + table(1400, "#d9b38c")
    return s + r(240, 1260, 600, 60, "#eee", 16) + "".join(r(270 + i * 55, 1275, 38, 28, "#bbb", 6) for i in range(10)) + plant(930, 1270, 1.1) + cup(70, 1400)
def beach():
    s = sky("#ff7b89", "#ffcf7a") + ci(540, 900, 230, "#fff0b3")
    s += r(0, 960, W, 380, "#2e8fa8") + "".join(ln(x, y, x + 110, y, "#aee6f0", 9, .7) for i, y in enumerate(range(1000, 1320, 62)) for x in range(40 + i % 2 * 90, W, 260))
    s += hills(1330, "#f3d9a0", 40, 60) + f'<path d="M180 1520 q-30 -380 70 -700" stroke="#6b4a2b" stroke-width="44" fill="none"/>' + "".join(el(250 + dx, 820 + dy, 190, 40, "#1f7a54").replace("/>", f' transform="rotate({a} {250+dx} {820+dy})"/>') for dx, dy, a in ((-150, 20, -20), (150, 10, 18), (-90, -90, 35), (100, -100, -35), (0, -130, 90)))
    s += pg("700,1500 1010,1500 855,1330", "#e4572e") + pg("780,1500 930,1500 855,1330", "#fff") + ln(855, 1500, 855, 1760, "#555", 14)
    return s + el(540, 1700, 90, 60, "#457b9d") + ci(940, 1780, 55, "#ffd23f")
def terrace():
    s = sky("#7fd1c7", "#d7f5ee") + cloud(820, 260, .9)
    s += r(0, 420, W, 900, "#f4c7a1") + r(0, 420, W, 90, "#b5533c")
    s += "".join(pg(f"{x},620 {x+135},620 {x+135},760 {x+67},810 {x},760", "#e4572e" if i % 2 else "#fff7ea") for i, x in enumerate(range(0, W, 135)))
    s += "".join(window(x, 870, 250, 330, sky("#35506b", "#6c8aa8", f"v{x}"), "#fff7ea") for x in (90, 415, 740))
    s += r(0, 1320, W, 600, "#c9b59a") + "".join(ln(x, 1320, x, H, "#b49f83", 5) for x in range(0, W, 135))
    for x in (270, 810): s += el(x, 1500, 210, 45, "#fff") + r(x - 12, 1520, 24, 230, "#555") + el(x, 1750, 100, 22, "#555") + cup(x - 90, 1490, "#e4572e") + el(x + 70, 1485, 60, 16, "#f2b134")
    return s + plant(70, 1290, .9) + plant(1010, 1290, .9)
def corner():
    s = sky("#4361a8", "#9fb8f0") + cloud(230, 300, 1)
    s += r(0, 520, 560, 800, "#e76f51") + r(560, 380, 520, 940, "#f4a261")
    s += "".join(r(x, y, 120, 150, "#2b3a55", 12) for x in (70, 320) for y in (600, 800)) + "".join(r(x, y, 130, 160, "#2b3a55", 65) for x in (640, 870) for y in (460, 680))
    s += r(40, 1000, 480, 80, "#264653", 14) + pg("40,1080 520,1080 560,1150 0,1150", "#2a9d8f") + r(80, 1160, 190, 160, "#ffe9a8", 8) + r(320, 1150, 140, 170, "#6b3f2a", 8) + cup(230, 1070, "#fff")
    s += r(0, 1320, W, 600, "#8d93a6") + r(0, 1320, W, 36, "#d9dce6") + "".join(r(x, 1560, 90, 280, "#fff", 0, .8) for x in range(60, W, 190))
    return s + r(960, 900, 20, 440, "#333") + r(880, 900, 180, 70, "#2a9d8f", 10)
def evening():
    s = sky("#4b2a63", "#a8506e")
    s += window(140, 240, 800, 800, sky("#ff8f6b", "#5b3a86", "v1") + ci(540, 700, 130, "#ffd27a") + city(1050, "#2a1a45", 66, "#ffe29a", 1060), "#e9d8c4")
    s += pg("60,200 230,200 190,1100 60,1150", "#d9584a") + pg("1020,200 850,200 890,1100 1020,1150", "#d9584a")
    s += r(120, 1240, 840, 250, "#2a9d8f", 90) + r(60, 1340, 960, 230, "#23867a", 70) + r(200, 1270, 200, 150, "#e9c46a", 40) + r(680, 1270, 200, 150, "#f4a261", 40)
    s += r(0, 1600, W, 320, "#6b3f52") + el(540, 1760, 430, 90, "#e9d8c4", .7)
    return s + ci(980, 1150, 60, "#ffd27a") + pg("900,1220 1060,1220 1030,1110 930,1110", "#fff2d0") + r(972, 1220, 16, 390, "#333")

SCENES = {f.__name__: f for f in (restaurant, studio, meeting, shop, airport, cafe, desk, examhall, library, classroom, park, kitchen, street,
                                  station, nightoffice, rain, homecall, beach, terrace, corner, evening)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, f in SCENES.items():
        open(f"{OUT}/{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{f()}</svg>')
    js = "const {chromium}=require('playwright'),fs=require('fs');(async()=>{const d=process.argv[1],b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});" \
         "for(const f of fs.readdirSync(d).filter(x=>x.endsWith('.svg'))){await p.setContent('<body style=margin:0>'+fs.readFileSync(d+'/'+f,'utf8'));await p.screenshot({path:d+'/'+f.replace('.svg','.jpg'),type:'jpeg',quality:88});fs.unlinkSync(d+'/'+f)}await b.close()})()"
    subprocess.run(["node", "-e", js, OUT], check=True)
    print(len(SCENES), "sahne")
