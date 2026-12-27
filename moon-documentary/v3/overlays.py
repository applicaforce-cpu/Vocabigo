"""Titles, honesty labels and the two diagrams (tide, axial tilt), drawn on the finished 1080p frame."""
import numpy as np
import cv2
from core import ease

GOLD, GREY, WHITE = (236, 178, 96), (150, 156, 170), (236, 236, 240)


def label(img, text, s, t, a, b, fade):
    if not a <= t <= b or fade < 0.05:
        return
    w = text.layer(s, 17, "Inter-SemiBold", GREY, 2.0)[0].shape[1]
    text.draw(img, s, (30 + w // 2, 1040), 17, t, a, b, weight="Inter-SemiBold", color=GREY, track=2.0, breathe=False)


def left(img, text, s, x, y, size, t, a, b, color=WHITE, weight="Inter-SemiBold", track=3.0):
    if not a <= t <= b:
        return
    w = text.layer(s, size, weight, color, track)[0].shape[1]
    text.draw(img, s, (x + w // 2 - 40, y), size, t, a, b, weight=weight, color=color, track=track, breathe=False)


def layer_blend(img, over, alpha):
    mask = over.any(axis=2)
    img[mask] = (img[mask] * (1 - alpha) + over[mask] * alpha).astype(np.uint8)


def tide_panel(img, text, t, fade, t0):
    a = ease(t, t0, t0 + 0.6) * fade
    if a <= 0.01:
        return
    x, y, w, h = 1310, 48, 560, 210
    roi = img[y:y + h, x:x + w]
    roi[:] = (roi * (1 - 0.62 * a)).astype(np.uint8)
    over = np.zeros_like(img)
    mid = y + 128
    cv2.line(over, (x + 28, mid), (x + w - 28, mid), (70, 76, 92), 1, cv2.LINE_AA)
    reach = ease(t, t0 + 0.2, t0 + 3.4)
    xs = np.linspace(0, 1, 240)
    for amp, col, th, dashed in ((56, (170, 176, 190), 2, True), (56 * 0.46, GOLD, 4, False)):
        pts = np.stack([x + 28 + xs * (w - 56), mid - amp * np.sin(xs * 4 * np.pi + t * 0.0)], 1)
        n = int(len(pts) * reach)
        for i in range(n - 1):
            if dashed and (i // 6) % 2:
                continue
            cv2.line(over, tuple(pts[i].astype(int)), tuple(pts[i + 1].astype(int)), col, th, cv2.LINE_AA)
    layer_blend(img, over, a)
    if t < t0 + 30:
        left(img, text, "TIDE HEIGHT", x + 28, y + 30, 20, t, t0, t0 + 40)
        left(img, text, "with the Moon", x + 250, y + 30, 17, t, t0 + 0.3, t0 + 40, color=(170, 176, 190), track=1.0)
        left(img, text, "Sun only: about 46%", x + 28, y + 192, 19, t, t0 + 1.8, t0 + 40, color=GOLD, track=1.0)


def project(p, params, t, dur):
    from scipy.interpolate import PchipInterpolator
    k = np.array(params["cam"], float)
    v = PchipInterpolator(k[:, 0], k[:, 1:], axis=0)(min(max(t / dur, 0), 1))
    eye, tgt = v[:3], v[3:]
    f = (tgt - eye) / np.linalg.norm(tgt - eye)
    rt = np.cross(f, [0, 1, 0])
    rt /= np.linalg.norm(rt)
    up = np.cross(rt, f)
    d = np.asarray(p, float) - eye
    z = d @ f
    th = np.tan(np.radians(36) / 2)
    sx, sy = (d @ rt) / (z * th * 16 / 9), (d @ up) / (z * th)
    return (int((sx + 1) / 2 * 1920), int((1 - sy) / 2 * 1080))


def axis_vec(deg):
    a = np.radians(deg)
    return np.array([np.sin(a), np.cos(a), 0.0])


def tilt_diagram(img, text, t, fade, film, params):
    from film import dur, word, tilt_angle
    d = dur("tilt")
    a = ease(t, 0.7, 1.6) * fade
    if a <= 0.01:
        return
    how, later, q = word("tilt", "how"), word("tilt", "later"), word("tilt", "the")
    P = lambda p: project(p, params, t, d)
    now = tilt_angle(t)
    over = np.zeros_like(img)

    def seg(u, v, col, th, dashed=False):
        pts = [P(u + (v - u) * s) for s in np.linspace(0, 1, 25)]
        for i in range(24):
            if not dashed or i % 2 == 0:
                cv2.line(over, pts[i], pts[i + 1], col, th, cv2.LINE_AA)

    up = np.array([0.0, 1.0, 0.0])
    seg(up * 1.04, up * 1.55, (130, 140, 165), 2, dashed=True)        # perpendicular to the orbit
    seg(-up * 1.55, -up * 1.04, (130, 140, 165), 2, dashed=True)
    how_far = ease(t, q - 0.3, q + 1.0)
    if how_far > 0:                                                    # possible range, no numbers claimed
        for deg in np.linspace(14, 33, 20):
            v = axis_vec(deg)
            cv2.line(over, P(v * 1.06), P(v * (1.06 + 0.40 * how_far)), (86, 72, 52), 2, cv2.LINE_AA)
    v = axis_vec(now)
    seg(v * 1.02, v * 1.50, GOLD, 4)
    seg(-v * 1.50, -v * 1.02, GOLD, 4)
    arc = [P(axis_vec(x) * 1.32) for x in np.linspace(0, now, 30)]
    cv2.polylines(over, [np.array(arc)], False, (210, 214, 226), 2, cv2.LINE_AA)
    layer_blend(img, over, a)
    left(img, text, "EARTH'S AXIAL TILT", 90, 120, 24, t, 0.7, d - 0.4)
    left(img, text, "TODAY: 23.4°", 90, 168, 44, t, 0.9, how - 0.1, color=GOLD, weight="InterDisplay-Bold")
    left(img, text, "EARLY MODELS: WILD SWINGS", 90, 168, 36, t, how + 0.3, later - 0.1, color=GOLD, weight="InterDisplay-Bold")
    left(img, text, "LATER MODELS: MORE LIMITED", 90, 168, 36, t, later, q - 0.1, color=GOLD, weight="InterDisplay-Bold")
    left(img, text, "STILL AN OPEN QUESTION", 90, 168, 36, t, q, d - 0.4, color=GOLD, weight="InterDisplay-Bold")
    label(img, text, "SCHEMATIC · TIME COMPRESSED", t, 0.5, d - 0.3, fade)


def draw(img, text, name, t, fade, film, params):
    from film import dur, word, HOOK_CUT, OUT_AT, GONE
    d = dur(name)
    if name == "hook":
        if t < HOOK_CUT:
            label(img, text, "REPRESENTATIVE", t, 0.1, HOOK_CUT - 0.1, fade)
        else:
            label(img, text, "EARTH SHOWN LARGER THAN LIFE", t, HOOK_CUT + 0.3, d + 5, fade)
    elif name == "astronaut":
        label(img, text, "EARTH SHOWN LARGER THAN LIFE", t, -5, d - 0.2, fade)
        left(img, text, "WHAT IF THE MOON", 90, 112, 54, t, 0.35, 4.1, weight="InterDisplay-Bold", track=5.0)
        left(img, text, "DISAPPEARED TOMORROW?", 90, 182, 54, t, 0.55, 4.1, color=GOLD, weight="InterDisplay-Bold", track=5.0)
    elif name == "space":
        label(img, text, "SIZES TO SCALE · DISTANCE COMPRESSED · MOONLIGHT EXAGGERATED", t, 0.3, d - 0.1, fade)
        if t > GONE:
            k = min((t - GONE) * 0.15, 1.2)                     # shown far slower than real time
            left(img, text, f"MOONLIGHT STILL ON ITS WAY  {k:0.1f} of 1.3 s", 90, 100, 30, t, GONE + 0.4, d - 0.4)
            left(img, text, "TIME SLOWED", 90, 138, 18, t, GONE + 0.6, d - 0.4, color=GREY)
    elif name == "moon_ocean":
        label(img, text, "MOON SHOWN LARGER THAN LIFE · TIME SLOWED", t, 0.3, OUT_AT, fade)
    elif name == "milkyway":
        label(img, text, "AS SEEN BY DARK-ADAPTED EYES", t, 0.5, d - 0.3, fade)
    elif name == "coast":
        tide_panel(img, text, t, fade, word("coast", "sun") - 0.2)
        label(img, text, "TIME-LAPSE · DASHED LINES: OLD HIGH AND LOW WATER · ILLUSTRATIVE", t, 0.5, d - 0.3, fade)
    elif name == "turtles":
        label(img, text, "REPRESENTATIVE · EXPOSURE BRIGHTENED", t, 0.5, d - 0.3, fade)
    elif name == "tilt":
        tilt_diagram(img, text, t, fade, film, params)
