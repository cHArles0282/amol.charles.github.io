"""Add labels to the AI-generated 'Types of conduit' clip.

Labels follow points in the scene with optical-flow tracking, so they stay on the
object while the camera moves. Usage:
    python conduit_labels.py input.mp4 output.mp4 [--frames t1,t2,...]
"""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, SRC_W, SRC_H = 1080, 1920, 720, 1280
K = W / SRC_W
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
WHITE, GREY, ORANGE, INK = (255, 255, 255), (205, 205, 200), (240, 138, 36), (35, 34, 30)

TITLE, SUBTITLE = "Types of conduit for fiber", "Which pipe goes where"
# (start, end, chip, one plain fact)
SCENES = [
    (0.0, 10.3, "1   PVC conduit", "Rigid pipe in straight lengths. Joints are glued."),
    (10.3, 15.2, "2   HDPE duct", "Flexible pipe on a drum. Long runs, few joints."),
    (15.2, 20.1, "3   Innerduct", "Small ducts inside a big duct. One cable each."),
    (20.1, 24.9, "4   PLB HDPE duct", "Silicone lining inside, so cable slides easily."),
    (24.9, 30.1, "Which one to use?", None),
]
# text, key time, anchor (source px), show window, elbow offset (source px), text side, colour, track
LABELS = [
    ("PVC conduit",          0.5,  (380, 800), (0.4, 3.3),  (-110, -150), "u", ORANGE, True),
    ("Bend",                 0.5,  (516, 890), (1.0, 3.3),  (40, -150),   "u", WHITE, True),
    ("Fiber cable inside",   2.5,  (500, 866), (1.9, 3.4),  (0, 110),     "d", WHITE, True),
    ("Socket joint (glued)", 4.5,  (290, 710), (3.9, 5.9),  (10, -170),   "u", ORANGE, True),
    ("Duct bank",            7.5,  (400, 740), (6.9, 8.7),  (-80, -190),  "u", ORANGE, True),
    ("Concrete encasement",  9.0,  (515, 640), (8.6, 10.2), (-40, -170),  "u", WHITE, True),
    ("HDPE duct",            12.5, (360, 800), (10.6, 15.0), (-40, 130),  "d", ORANGE, True),
    ("Duct drum",            12.5, (620, 380), (10.8, 15.0), (-150, 0),   "l", WHITE, True),
    ("Outer duct",           17.0, (140, 460), (15.6, 20.0), (40, -70),   "u", WHITE, True),
    ("Innerduct",            17.0, (520, 740), (15.6, 20.0), (60, -190),  "u", ORANGE, True),
    ("Silicone lining",      20.5, (150, 660), (20.4, 24.8), (40, -150),  "u", ORANGE, True),
    ("Cable blown in with air", 22.5, (160, 800), (21.9, 24.8), (60, 170), "d", WHITE, False),
]
# line-up: name, use, key anchor at 25.5 s; labels sit in a row above the pipes
LINEUP = [("PVC", "Duct banks", (90, 660)), ("HDPE", "Long runs", (250, 660)),
          ("Innerduct", "Many cables", (460, 600)), ("GI pipe", "Bridges", (650, 660))]
LINEUP_KEY, LINEUP_WIN, LINEUP_Y = 25.5, (25.2, 30.1), 350


def font(path, size): return ImageFont.truetype(path, size)
F_TITLE, F_SUB, F_CHIP, F_FACT = font(SERIF_B, 66), font(SERIF, 38), font(SERIF_B, 42), font(SERIF, 38)
F_LAB, F_NAME, F_USE = font(SERIF_B, 46), font(SERIF_B, 40), font(SERIF, 34)


def read_frames(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray", "-s", "360x640", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, 640, 360)


def track(gray, fps, key_t, pt, t0, t1):
    """Return {frame: (x, y)} in source pixels, following the point from key_t out to t0 and t1."""
    n = len(gray)
    fk, f0, f1 = int(round(key_t * fps)), max(0, int(t0 * fps) - 1), min(n - 1, int(t1 * fps) + 1)
    fk = min(max(fk, f0), f1)
    out = {fk: np.array(pt, float)}
    for step, stop in ((1, f1), (-1, f0)):
        p = np.array(pt, float) / 2
        g = np.stack(np.meshgrid(np.linspace(-8, 8, 5), np.linspace(-8, 8, 5)), -1).reshape(-1, 2) + p
        f = fk
        while (f < stop) if step > 0 else (f > stop):
            nxt = f + step
            new, st, _ = cv2.calcOpticalFlowPyrLK(gray[f], gray[nxt], g.astype(np.float32).reshape(-1, 1, 2), None,
                                                  winSize=(31, 31), maxLevel=3)
            ok = st.reshape(-1) == 1
            d = np.median((new.reshape(-1, 2) - g)[ok], 0) if ok.sum() >= 5 else np.zeros(2)
            p = p + d
            g = np.stack(np.meshgrid(np.linspace(-8, 8, 5), np.linspace(-8, 8, 5)), -1).reshape(-1, 2) + p
            f = nxt
            out[f] = p * 2
    fs = sorted(out)
    arr = np.array([out[f] for f in fs])
    k = 7                                    # smooth jitter
    pad = np.pad(arr, ((k // 2, k // 2), (0, 0)), mode="edge")
    sm = np.array([pad[i:i + k].mean(0) for i in range(len(arr))])
    return {f: sm[i] for i, f in enumerate(fs)}


def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def alpha_for(t, t0, t1, fin=0.35, fout=0.25): return ease((t - t0) / fin) * ease((t1 - t) / fout)


def text_rgba(d, xy, s, f, fill, a, anchor, stroke=4):
    d.text(xy, s, font=f, fill=fill + (int(255 * a),), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, int(200 * a)))


def clamp_x(d, x, s, f, anchor):
    w = d.textlength(s, font=f)
    left = x - (w / 2 if anchor[0] == "m" else (w if anchor[0] == "r" else 0))
    return x + max(0, 30 - left) - max(0, left + w - (W - 30))


def draw_label(d, a, anchor, elbow, s, side, color):
    ax, ay = anchor * K
    ex, ey = elbow * K
    grow = ease(a * 1.6)
    lx, ly = ax + (ex - ax) * grow, ay + (ey - ay) * grow
    d.line([(ax, ay), (lx, ly)], fill=(0, 0, 0, int(120 * a)), width=6)
    d.line([(ax, ay), (lx, ly)], fill=color + (int(255 * a),), width=3)
    d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=color + (int(255 * a),), outline=(0, 0, 0, int(160 * a)), width=2)
    if side == "u":   pos, anc = (ex, ey - 10), "mb"
    elif side == "d": pos, anc = (ex, ey + 10), "mt"
    elif side == "l": pos, anc = (ex - 12, ey), "rm"
    else:             pos, anc = (ex + 12, ey), "lm"
    pos = (clamp_x(d, pos[0], s, F_LAB, anc), pos[1])
    text_rgba(d, pos, s, F_LAB, color, a, anc)


def header(d, t):
    sc = next(s for s in SCENES if s[0] <= t < s[1])
    text_rgba(d, (W / 2, 150), TITLE, F_TITLE, WHITE, 1.0, "mm")
    text_rgba(d, (W / 2, 220), SUBTITLE, F_SUB, GREY, 1.0, "mm", 3)
    a = alpha_for(t, sc[0], sc[1], 0.3, 0.2) if sc[0] > 0 else ease((sc[1] - t) / 0.2)
    w = d.textlength(sc[2], font=F_CHIP) + 56
    d.rounded_rectangle([W / 2 - w / 2, 276, W / 2 + w / 2, 346], 35, fill=ORANGE + (int(240 * a),))
    d.text((W / 2, 311), sc[2], font=F_CHIP, fill=(255, 255, 255, int(255 * a)), anchor="mm")
    if sc[3]:
        text_rgba(d, (W / 2, 392), sc[3], F_FACT, WHITE, a, "mm", 3)


def top_shade():
    g = np.zeros((H, W, 4), np.uint8)
    h = 520
    g[:h, :, 3] = (np.linspace(185, 0, h) ** 1.0).astype(np.uint8)[:, None]
    return g


def main():
    src, dst = sys.argv[1], sys.argv[2]
    only = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[3] == "--frames" else None
    fps = 24.0
    gray = read_frames(src)
    tracks = []
    for s, kt, pt, (t0, t1), off, side, col, tr in LABELS:
        tracks.append(track(gray, fps, kt, pt, t0, t1) if tr else None)
    lineup = [track(gray, fps, LINEUP_KEY, pt, *LINEUP_WIN) for _, _, pt in LINEUP]
    shade = top_shade().astype(np.float32) / 255

    def overlay(i):
        t = i / fps
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        header(d, t)
        for (s, kt, pt, (t0, t1), off, side, col, tr), trk in zip(LABELS, tracks):
            if t0 <= t <= t1:
                p = trk.get(i, np.array(pt, float)) if trk else np.array(pt, float)
                draw_label(d, alpha_for(t, t0, t1), p, p + np.array(off), s, side, col)
        if LINEUP_WIN[0] <= t <= LINEUP_WIN[1]:
            for j, ((name, use, pt), trk) in enumerate(zip(LINEUP, lineup)):
                a = alpha_for(t, LINEUP_WIN[0] + 0.25 * j, LINEUP_WIN[1])
                p = trk.get(i, np.array(pt, float))
                ax, ay = p * K
                ey = LINEUP_Y * K
                d.line([(ax, ey + 4), (ax, ay)], fill=(255, 255, 255, int(220 * a)), width=3)
                d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=ORANGE + (int(255 * a),))
                x = clamp_x(d, ax, name, F_NAME, "mb")
                text_rgba(d, (x, ey - 44), name, F_NAME, ORANGE, a, "mb")
                text_rgba(d, (clamp_x(d, ax, use, F_USE, "mb"), ey - 2), use, F_USE, WHITE, a, "mb", 3)
        return np.asarray(im).astype(np.float32) / 255

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = None if only else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
         "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", dst],
        stdin=subprocess.PIPE)
    wanted = {int(round(t * fps)) for t in only} if only else None
    i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if wanted is None or i in wanted:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            fr = fr * (1 - shade[..., 3:]) + shade[..., :3] * shade[..., 3:]
            ov = overlay(i)
            fr = fr * (1 - ov[..., 3:]) + ov[..., :3] * ov[..., 3:]
            out = (fr * 255 + 0.5).astype(np.uint8)
            if enc: enc.stdin.write(out.tobytes())
            else: Image.fromarray(out).save(f"{dst}_{i / fps:05.2f}.png")
        i += 1
    if enc: enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
