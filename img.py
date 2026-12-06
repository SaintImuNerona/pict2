#!/usr/bin/env python3
"""
ascii_window.py - draws any image as ASCII art, live, in its own window.

  * Opens ONE window (no terminal scrolling).
  * "Drawing" animation: a pen traces the outlines first, then color/tone
    spreads outward from the face (or main subject).
  * After drawing, each detected region keeps its own animation
    (subjects: pulse / shimmer / sparkle / glitch, background: ripple / drift / rain).
  * Faces are detected and kept calm and sharp so they stay readable.

Install:  pip install opencv-python numpy pillow
Run:      python ascii_window.py "D:\\path\\to\\photo.jpg"
Keys:     R or click = redraw   |   Esc = quit
Options:  --cell 4      smaller characters = more detail (default 5)
          --draw-secs 12  slower drawing
          --no-draw       skip the drawing intro
"""
import argparse
import sys
import time
from types import SimpleNamespace

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FG_STYLES = ["pulse", "shimmer", "sparkle", "glitch"]
BG_STYLES = ["ripple", "drift", "rain", "binary"]
FONTS = ["consola.ttf", "Consolas.ttf", "DejaVuSansMono.ttf", "cour.ttf",
         "LiberationMono-Regular.ttf", "Menlo.ttc"]


# ------------------------------------------------------------ glyph atlas
def build_atlas(cw, chh):
    """Pre-render every printable ASCII char as a small tile; derive a tone ramp."""
    font = None
    for name in FONTS:
        for size in range(28, 5, -1):
            try:
                f = ImageFont.truetype(name, size)
            except OSError:
                break
            if f.getlength("M") <= cw + 0.01 and sum(f.getmetrics()) <= chh:
                font = f
                break
        if font:
            break
    if font is None:
        font = ImageFont.load_default()
    asc, desc = font.getmetrics()
    x0 = max(0, (cw - round(font.getlength("M"))) // 2)
    y0 = max(0, (chh - (asc + desc)) // 2)
    atlas = np.zeros((128, chh, cw), np.float32)
    for code in range(33, 127):
        im = Image.new("L", (cw, chh), 0)
        ImageDraw.Draw(im).text((x0, y0), chr(code), fill=255, font=font)
        atlas[code] = np.asarray(im, np.float32) / 255.0
    codes = np.arange(32, 127)
    cov = atlas[32:127].mean(axis=(1, 2))
    order = np.argsort(cov)
    return atlas, codes[order], (cov[order] / cov.max())


# ----------------------------------------------------------------- loading
def load(path, cols, aspect=0.5):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    rows = max(8, int(h / w * cols * aspect))
    grid = np.array(img.resize((cols, rows), Image.LANCZOS))
    s = min(1.0, 640 / max(w, h))
    big = np.array(img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS))
    return grid, big


def prepare(grid):
    """Sharpened local-contrast gray (char density) + hue-preserving bright colors."""
    g8 = cv2.cvtColor(grid, cv2.COLOR_RGB2GRAY)
    g8 = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(6, 6)).apply(g8)
    gray = g8.astype(np.float32) / 255.0
    gray = np.clip(gray + 0.8 * (gray - cv2.GaussianBlur(gray, (0, 0), 1.0)), 0, 1) ** 0.85
    hsv = cv2.cvtColor(grid, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)
    rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    # tone is carried by character density, so keep colors bright (hue only)
    rgb = np.clip(rgb * (255.0 / np.maximum(rgb.max(axis=2, keepdims=True), 60)), 0, 255)
    return gray.astype(np.float32), rgb.astype(np.float32)


# ------------------------------------------------------ subjects & faces
def foreground(big, H, W):
    h, w = big.shape[:2]
    fg = None
    try:
        mask = np.zeros((h, w), np.uint8)
        rect = (int(w * .05), int(h * .05), int(w * .9), int(h * .9))
        cv2.grabCut(cv2.cvtColor(big, cv2.COLOR_RGB2BGR), mask, rect,
                    np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_RECT)
        fg = ((mask == 1) | (mask == 3)).astype(np.uint8)
    except cv2.error:
        pass
    if fg is None or not 0.03 < fg.mean() < 0.9:
        Y, X = np.mgrid[0:h, 0:w]
        fg = ((((X / w - .5) / .32) ** 2 + ((Y / h - .5) / .4) ** 2) < 1).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.resize(fg, (W, H), interpolation=cv2.INTER_NEAREST).astype(bool)


def find_faces(big, H, W):
    mask = np.zeros((H, W), np.uint8)
    try:
        cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        if cas.empty():
            return mask.astype(bool)
        g = cv2.equalizeHist(cv2.cvtColor(big, cv2.COLOR_RGB2GRAY))
        faces = cas.detectMultiScale(g, 1.1, 5, minSize=(max(24, big.shape[1] // 14),) * 2)
    except Exception:
        faces = []
    bh, bw = big.shape[:2]
    for (x, y, w, h) in faces:
        cv2.ellipse(mask, (int((x + w / 2) * W / bw), int((y + h / 2) * H / bh)),
                    (max(1, int(w * .55 * W / bw)), max(1, int(h * .65 * H / bh))),
                    0, 0, 360, 1, -1)
    return mask.astype(bool)


def segment(grid, fg, face, fg_k, bg_k):
    H, W, _ = grid.shape
    lab = cv2.cvtColor(grid, cv2.COLOR_RGB2LAB).astype(np.float32)
    Y, X = np.mgrid[0:H, 0:W]
    feats = np.dstack([lab, X[..., None] / W * 40, Y[..., None] / H * 40]).astype(np.float32)
    labels = np.zeros((H, W), np.int32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    for mask, k, off in ((fg, fg_k, 0), (~fg, bg_k, fg_k)):
        n = int(mask.sum())
        if n == 0:
            continue
        k = max(1, min(k, n))
        if k == 1:
            labels[mask] = off
            continue
        _, lbl, _ = cv2.kmeans(feats[mask], k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
        labels[mask] = lbl.ravel() + off
    labels = cv2.medianBlur(labels.astype(np.uint8), 3).astype(np.int32)
    regions = []
    for rid in np.unique(labels):
        m = (labels == rid) & ~face
        if m.sum():
            regions.append(dict(mask=m, area=m.mean(), is_fg=bool(rid < fg_k)))
    if face.any():
        regions.append(dict(mask=face, area=face.mean(), is_fg=True, style="calm"))
    for kind, styles in ((True, FG_STYLES), (False, BG_STYLES)):
        group = sorted([r for r in regions if r["is_fg"] == kind and "style" not in r],
                       key=lambda r: -r["area"])
        for i, r in enumerate(group):
            r["style"] = styles[i % len(styles)]
    for i, r in enumerate(regions):
        r["phase"] = i * 1.7
    return regions


# ----------------------------------------------------- drawing timeline
def build_edges(gray):
    g8 = (gray * 255).astype(np.uint8)
    e = cv2.Canny(cv2.GaussianBlur(g8, (3, 3), 0), 50, 130)
    gx, gy = cv2.Sobel(gray, cv2.CV_32F, 1, 0), cv2.Sobel(gray, cv2.CV_32F, 0, 1)
    ang = (np.degrees(np.arctan2(gy, gx)) + 90) % 180  # stroke direction
    codes = np.full(gray.shape, ord("|"))
    codes = np.where((ang < 22.5) | (ang >= 157.5), ord("-"), codes)
    codes = np.where((ang >= 22.5) & (ang < 67.5), ord("\\"), codes)
    codes = np.where((ang >= 112.5) & (ang < 157.5), ord("/"), codes)
    # pen order: longest outlines first, then smaller details
    cnts, _ = cv2.findContours(e, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    cnts = sorted(cnts, key=len, reverse=True)
    total = sum(len(c) for c in cnts) or 1
    edge_t = np.full(e.shape, np.inf, np.float32)
    seq = 0
    for c in cnts:
        pts = c[:, 0, :]
        ts = ((seq + np.arange(len(pts))) / total).astype(np.float32)
        seq += len(pts)
        np.minimum.at(edge_t, (pts[:, 1], pts[:, 0]), ts)
    return edge_t, codes


def build_fill_order(H, W, center, rng):
    Y, X = np.mgrid[0:H, 0:W]
    d = np.hypot((X - center[0]) / W, (Y - center[1]) / H)
    t = 0.8 * d / d.max() + 0.2 * rng.random((H, W))
    return (t / t.max()).astype(np.float32)


# -------------------------------------------------------------- animations
# Each returns (brightness 0-1, char-code override or None, rgb) for the whole grid.
def s_calm(c, t, ph):
    f = 0.96 + 0.04 * np.sin(t * 1.8 + ph)
    return c.gray * f, None, c.rgb * f


def s_pulse(c, t, ph):
    f = 0.7 + 0.3 * np.sin(t * 2.6 + ph)
    return c.gray, None, c.rgb * f


def s_shimmer(c, t, ph):
    pos = (t * 22) % (c.W + c.H + 30) - 15
    band = np.exp(-((c.X + c.Y - pos) ** 2) / 40.0)
    return c.gray + band * .5, None, c.rgb + band[..., None] * 120


def s_sparkle(c, t, ph):
    s = c.rng.random((c.H, c.W)) < 0.02
    ov = np.where(s, c.rng.choice(np.array([42, 43, 120, 46]), (c.H, c.W)), 0)
    return c.gray, ov, np.where(s[..., None], 255.0, c.rgb)


def s_glitch(c, t, ph):
    shifts = np.where(c.rng.random(c.H) < 0.03, c.rng.integers(-4, 5, c.H), 0)
    xs = (c.X + shifts[:, None]) % c.W
    rgb = c.rgb[c.Y, xs].copy()
    rows = shifts != 0
    rgb[rows, :, 0] = c.rgb[c.Y, (xs + 2) % c.W, 0][rows]
    return c.gray[c.Y, xs], None, rgb


def s_binary(c, t, ph):
    ov = np.where(c.gray > .45, 49, 48)
    ov = np.where(c.rng.random((c.H, c.W)) < .06, 97 - ov, ov)  # swap 48<->49
    return c.gray, ov, c.rgb * .5 + np.array([0, 150, 130]) * c.gray[..., None]


def s_ripple(c, t, ph):
    dx = (np.sin(c.Y * .45 + t * 3 + ph) * 2.0).astype(int)
    xs = (c.X + dx) % c.W
    return c.gray[c.Y, xs], None, c.rgb[c.Y, xs]


def s_drift(c, t, ph):
    xs = (c.X + (t * 2 * (1 + c.Y % 3)).astype(int)) % c.W
    return c.gray[c.Y, xs], None, c.rgb[c.Y, xs]


def s_rain(c, t, ph):
    tail = 10
    head = (t * (5 + 8 * c.col_seed) + c.col_seed * 97) % (c.H + tail)
    trail = head[None, :] - c.Y
    inten = np.where((trail >= 0) & (trail < tail), 1 - trail / tail, 0.0)
    ov = c.rng.choice(np.array([ord(x) for x in "01$#@%&*+="]), (c.H, c.W))
    rgb = inten[..., None] * np.array([80, 255, 120]) + (1 - inten[..., None]) * c.rgb * .5
    rgb = np.where((trail >= 0) & (trail < 1.5), 255.0, rgb)
    return np.maximum(c.gray * .4, inten), ov, rgb


STYLE_FN = dict(calm=s_calm, pulse=s_pulse, shimmer=s_shimmer, sparkle=s_sparkle,
                glitch=s_glitch, binary=s_binary, ripple=s_ripple, drift=s_drift, rain=s_rain)


def render_frame(c, regions, t, mode="still"):
    """mode: 'still' = frozen picture, 'gentle' = only twinkles on the subject,
    'full' = every region animates (pulse, ripple, rain, ...)."""
    b, rgb = c.gray.copy(), c.rgb.copy()
    ov = np.zeros((c.H, c.W), np.int32)
    for r in regions:
        style = r["style"]
        if mode == "still" or (mode == "gentle" and not (r["is_fg"] and style != "calm")):
            continue
        if mode == "gentle":
            style = "sparkle"
        rb, rov, rrgb = STYLE_FN[style](c, t, r["phase"])
        m = r["mask"]
        b[m], rgb[m] = rb[m], rrgb[m]
        if rov is not None:
            ov[m] = rov[m]
    idx = np.clip(np.searchsorted(c.ramp_cov, np.clip(b, 0, 1)), 0, len(c.ramp_codes) - 1)
    codes = np.where(ov > 0, ov, c.ramp_codes[idx])
    return codes, np.clip(rgb, 0, 255).astype(np.float32)


def draw_state(c, codes, rgb, p):
    """Mix the final frame with the pencil-sketch / fill-in progress p (0..1)."""
    if p >= 1:
        return codes, rgb
    pe = min(1.0, p / 0.5)            # outlines are drawn during the first half
    pf = max(0.0, (p - 0.3) / 0.7)    # tone & color spread from 30% onward
    out_c = np.full(codes.shape, 32)
    out_rgb = np.zeros_like(rgb)
    edge_on = c.edge_t <= pe
    out_c[edge_on], out_rgb[edge_on] = c.sketch_codes[edge_on], 190.0
    pen = edge_on & (c.edge_t > pe - 0.012) & (pe < 1)
    out_c[pen], out_rgb[pen] = ord("@"), 255.0
    fill_on = c.fill_t <= pf
    out_c[fill_on], out_rgb[fill_on] = codes[fill_on], rgb[fill_on]
    front = fill_on & (c.fill_t > pf - 0.03)
    out_rgb[front] = out_rgb[front] * .3 + 255 * .7
    return out_c, out_rgb


def compose(c, codes, rgb):
    g = c.atlas[codes].transpose(0, 2, 1, 3).reshape(c.H * c.chh, c.W * c.cw)
    col = np.repeat(np.repeat(rgb, c.chh, axis=0), c.cw, axis=1)
    return (g[..., None] * col).astype(np.uint8)


# -------------------------------------------------------------------- main
def build_scene(path, cell, cols_override, screen, subjects, zones):
    cw, chh = cell, cell * 2
    w, h = Image.open(path).size
    sw, sh = screen
    max_pw = min(0.96 * sw, 0.86 * sh * w / h)
    cols = cols_override or max(40, int(max_pw // cw))
    grid, big = load(path, cols, aspect=cw / chh)
    gray, rgb = prepare(grid)
    H, W = gray.shape
    face = find_faces(big, H, W)
    regions = segment(grid, foreground(big, H, W), face, subjects, zones)

    atlas, ramp_codes, ramp_cov = build_atlas(cw, chh)
    Y, X = np.mgrid[0:H, 0:W]
    rng = np.random.default_rng(7)
    edge_t, sketch_codes = build_edges(gray)
    pts = np.argwhere(face) if face.any() else np.argwhere(
        np.logical_or.reduce([r["mask"] for r in regions if r["is_fg"]]))
    cy, cx = pts.mean(axis=0) if len(pts) else (H / 2, W / 2)
    c = SimpleNamespace(gray=gray, rgb=rgb, H=H, W=W, X=X, Y=Y, rng=rng,
                        col_seed=rng.random(W), atlas=atlas, ramp_codes=ramp_codes,
                        ramp_cov=ramp_cov, cw=cw, chh=chh, edge_t=edge_t,
                        sketch_codes=sketch_codes,
                        fill_t=build_fill_order(H, W, (cx, cy), rng))
    print(f"Grid {W}x{H} chars, {len(regions)} regions, faces found: {bool(face.any())}")
    for r in regions:
        print(f"  {'subject' if r['is_fg'] else 'background':10s} {r['area']*100:5.1f}% -> {r['style']}")
    return c, regions


def main():
    ap = argparse.ArgumentParser(description="ASCII art that draws itself in a window")
    ap.add_argument("image")
    ap.add_argument("--cell", type=int, default=5, help="char width in px (smaller = more detail)")
    ap.add_argument("--cols", type=int, default=0, help="force number of character columns")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--draw-secs", type=float, default=10.0)
    ap.add_argument("--no-draw", action="store_true")
    ap.add_argument("--effects", choices=["still", "gentle", "full"], default="still",
                    help="after drawing: still = frozen (default), gentle = subject twinkles "
                         "only, full = all regions animate")
    ap.add_argument("--subjects", type=int, default=3)
    ap.add_argument("--zones", type=int, default=2)
    ap.add_argument("--snapshot", metavar="OUT.png", help="save one frame and exit (no window)")
    ap.add_argument("--at", type=float, default=1.0, help="draw progress for --snapshot (0-1)")
    a = ap.parse_args()

    if a.snapshot:
        c, regions = build_scene(a.image, a.cell, a.cols, (1920, 1080), a.subjects, a.zones)
        codes, rgb = render_frame(c, regions, 1.0, "still")
        codes, rgb = draw_state(c, codes, rgb, a.at)
        Image.fromarray(compose(c, codes, rgb)).save(a.snapshot)
        print("Saved", a.snapshot)
        return

    import tkinter as tk
    from PIL import ImageTk
    try:  # crisp, correctly sized window on Windows high-DPI screens
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    root.title("ASCII Drawing  -  R / click: redraw   Esc: quit")
    root.configure(bg="black")
    root.resizable(False, False)
    c, regions = build_scene(a.image, a.cell, a.cols,
                             (root.winfo_screenwidth(), root.winfo_screenheight()),
                             a.subjects, a.zones)
    label = tk.Label(root, bg="black", bd=0)
    label.pack()
    state = {"t0": time.perf_counter(), "done": False}
    still = render_frame(c, regions, 0.0, "still")  # the finished picture, frozen
    draw_len = 0.0 if a.no_draw else a.draw_secs

    def show(codes, rgb):
        photo = ImageTk.PhotoImage(Image.fromarray(compose(c, codes, rgb)))
        label.configure(image=photo)
        label.image = photo

    def step():
        t0 = time.perf_counter()
        t = t0 - state["t0"]
        p = 1.0 if a.no_draw else min(1.0, t / a.draw_secs)
        if p >= 1.0 and a.effects == "still":
            if not state["done"]:          # show the final picture once, then hold still
                show(*still)
                state["done"] = True
            root.after(60, step)
            return
        if p >= 1.0:                       # optional effects start only after drawing ends
            show(*render_frame(c, regions, t - draw_len, a.effects))
        else:
            show(*draw_state(c, still[0], still[1], p))
        root.after(max(1, int(1000 / a.fps - (time.perf_counter() - t0) * 1000)), step)

    def restart(_=None):
        state["t0"] = time.perf_counter()
        state["done"] = False

    root.bind("<r>", restart)
    root.bind("<R>", restart)
    root.bind("<Button-1>", restart)
    root.bind("<Escape>", lambda e: root.destroy())
    step()
    root.mainloop()


if __name__ == "__main__":
    main()
