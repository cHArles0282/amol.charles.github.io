"""Instagram edit of the desk clip: 1080x1920, light grade, text cards on the wall above the head.
Usage: python stop_list_reel.py input.mp4 output.mp4 [--frames t1,t2]"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
INTER_B = "/usr/share/fonts/truetype/inter/Inter-Bold.ttf"
INTER_M = "/usr/share/fonts/truetype/inter/Inter-Medium.ttf"
CARD, INK, ACC, MUTED = (250, 247, 241), (35, 34, 30), (228, 87, 46), (111, 106, 96)

# start, end, lines; a line in [brackets] is drawn in the accent colour
CARDS = [
    (0.0, 3.6, ["Every leadership plan", "says what to start.", "[Few say what to stop.]"]),
    (3.6, 7.8, ["The habit that got", "you promoted:", "[solving every problem yourself.]"]),
    (7.8, 12.2, ["As a leader, your value is", "[the decisions your team]", "[makes without you.]"]),
    (12.2, 16.2, ["So add one line", "to your plan:", "[what I will stop doing.]"]),
    (16.2, 19.5, ["Start list.", "Stop list.", "[You need both.]"]),
]


def find_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        import subprocess as sp
        name = "Inter:style=Bold" if "Bold" in path else "Inter:style=Medium"
        return ImageFont.truetype(sp.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True).stdout, size)


F_TXT, F_ACC, F_TAG = find_font(INTER_M, 52), find_font(INTER_B, 54), find_font(INTER_B, 28)


def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def card(d, lines, a, rise):
    pad, gap = 40, 14
    fonts = [F_ACC if l.startswith("[") else F_TXT for l in lines]
    texts = [l.strip("[]") for l in lines]
    widths = [d.textlength(t, font=f) for t, f in zip(texts, fonts)]
    lh = 66
    w = max(widths) + 2 * pad + 14
    h = lh * len(lines) + 2 * pad - gap + 40
    x0, y0 = (W - w) / 2, 210 + rise
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8], 30, fill=(0, 0, 0, int(45 * a)))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 30, fill=CARD + (int(242 * a),))
    d.rounded_rectangle([x0 + 22, y0 + 28, x0 + 30, y0 + h - 28], 4, fill=ACC + (int(255 * a),))
    d.text((x0 + pad + 14, y0 + pad - 4), "LEADERSHIP NOTE", font=F_TAG, fill=MUTED + (int(255 * a),))
    y = y0 + pad + 40
    for t, f in zip(texts, fonts):
        d.text((x0 + pad + 14, y), t, font=f, fill=(ACC if f is F_ACC else INK) + (int(255 * a),))
        y += lh


def overlay(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for t0, t1, lines in CARDS:
        if t0 <= t <= t1:
            a = (ease((t - t0) / 0.35) if t0 > 0 else 1.0) * ease((t1 - t) / 0.3)
            card(d, lines, a, int(18 * (1 - ease((t - t0) / 0.35))) if t0 > 0 else 0)
    return np.asarray(im).astype(np.float32) / 255


def main():
    src, dst = sys.argv[1], sys.argv[2]
    only = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    vf = (f"scale={W}:-2:flags=lanczos,crop={W}:{H},eq=contrast=1.06:saturation=1.12:gamma=0.94,"
          "unsharp=5:5:0.6:5:5:0.0,fps=30")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = None if only else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst],
        stdin=subprocess.PIPE)
    want = {int(round(t * FPS)) for t in only} if only else None
    i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        if want is None or i in want:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            ov = overlay(i / FPS)
            out = ((fr * (1 - ov[..., 3:]) + ov[..., :3] * ov[..., 3:]) * 255 + 0.5).astype(np.uint8)
            if enc: enc.stdin.write(out.tobytes())
            else: Image.fromarray(out).save(f"{dst}_{i / FPS:05.2f}.png")
        i += 1
    if enc: enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
