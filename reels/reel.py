"""Shared look for the 100 Days of Fiber explainer Reels (Manim Community).

1080x1920, 30 fps. The frame is 9 x 16 units (1 unit = 120 px).
Instagram covers roughly the top 1.6 units and bottom 3.4 units with its own buttons, so all
text stays between y = -4.4 and y = 6.2, and x < 3.4 on the right.
"""
from manim import *

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width, config.frame_height = 9, 16
config.frame_rate = 30

BG, INK, MUTED = "#F4EFE6", "#23221E", "#6F6A60"
EARTH, EARTH_D = "#D6C6A8", "#BCA986"
POLE, POLE_D = "#8B6A45", "#6E5235"
ACC, BLUE, GREEN, RED = "#E4572E", "#2E6DB4", "#2E8B57", "#C0392B"
DUCT, CONC, CONC_D, STEEL = "#9AA3AD", "#C9CED3", "#8E969E", "#5D656E"
FONT = "Inter"
HANDLE = "@amolcharles_official"


def fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def T(s, size=34, color=INK, weight=NORMAL, **kw):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight, line_spacing=0.9, **kw)


def _greedy(words, n):
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def wrap(s, n):
    """Wrap to at most n characters a line, with lines of similar length (no single orphan word)."""
    words = s.split()
    lines = _greedy(words, n)
    k, best = len(lines), lines
    for m in range(n, 8, -1):
        cand = _greedy(words, m)
        if len(cand) > k:
            break
        best = cand
    return "\n".join(best)


class Reel(Scene):
    DAY = 0
    TITLE = ""          # header for the whole video
    HOOK = ""           # stake line shown big on frame 1
    HOOK_ACCENT = ""    # part of HOOK drawn in the accent colour
    TOPIC = ""          # small line under the header
    SAVE = "Save this for later"
    NEXT = ""

    def setup(self):
        self.camera.background_color = BG
        self.cap = None

    # ---------- opening ----------
    def hook(self, hold=2.2):
        tag = self.tag()
        big = T(wrap(self.HOOK, 16), 84, weight=BOLD, t2c={self.HOOK_ACCENT: ACC} if self.HOOK_ACCENT else {})
        fit(big, 7.4).move_to(UP * 1.0)
        topic = T(wrap(self.TITLE, 30), 40, MUTED).next_to(big, DOWN, buff=0.7)
        tag.next_to(big, UP, buff=0.7)
        self.add(tag, big, topic)          # on screen from the very first frame
        self.wait(hold)
        head = fit(T(wrap(self.TITLE, 24), 58, weight=BOLD), 7.8).move_to(UP * 5.35)
        sub = T(self.TOPIC, 34, MUTED).next_to(head, DOWN, buff=0.18)
        small_tag = self.tag(0.75).next_to(head, UP, buff=0.22)
        self.play(FadeOut(big, shift=UP * 0.4), ReplacementTransform(topic, head),
                  ReplacementTransform(tag, small_tag), run_time=0.8)
        self.play(FadeIn(sub, shift=DOWN * 0.1), run_time=0.4)
        self.header = VGroup(small_tag, head, sub)

    def tag(self, scale=1.0):
        t = T(f"100 DAYS OF FIBER  ·  DAY {self.DAY}", 28, "#FFFFFF", weight=BOLD)
        box = RoundedRectangle(corner_radius=0.18, width=t.width + 0.5, height=t.height + 0.3,
                               fill_color=ACC, fill_opacity=1, stroke_width=0)
        return VGroup(box, t.move_to(box)).scale(scale)

    # ---------- captions and labels ----------
    def caption(self, s, run_time=0.5, sub=None, hold=None):
        """Show a caption and hold it long enough to read (about 0.3 s a word, at least 1.8 s)."""
        t = T(wrap(s, 26), 42, INK, weight=MEDIUM)
        if sub:
            t = VGroup(T(s, 46, INK, weight=BOLD), T(sub, 38, MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        fit(t, 7.3)
        box = RoundedRectangle(corner_radius=0.22, width=8.2, height=t.height + 0.55, fill_color="#FFFFFF",
                               fill_opacity=0.96, stroke_color="#E2DACB", stroke_width=2)
        bar = Rectangle(width=0.1, height=box.height - 0.3, fill_color=ACC, fill_opacity=1, stroke_width=0)
        g = VGroup(box, t)
        t.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.42)
        bar.align_to(box, LEFT).shift(RIGHT * 0.18)
        g.add(bar)
        g.move_to(DOWN * 3.2)
        if self.cap is None:
            self.play(FadeIn(g, shift=UP * 0.15), run_time=run_time)
        else:
            self.play(FadeOut(self.cap, shift=UP * 0.15), FadeIn(g, shift=UP * 0.15), run_time=run_time)
        self.cap = g
        words = len((s + " " + (sub or "")).split())
        self.wait(hold if hold is not None else max(1.6, 0.26 * words))
        return g

    def label(self, point, s, side=RIGHT, length=1.0, color=INK, size=36, dy=0.0):
        point = np.array(point, dtype=float)
        end = point + side * length + UP * dy
        line = Line(point, end, stroke_color=color, stroke_width=3)
        dot = Dot(point, radius=0.07, color=color)
        txt = T(s, size, color)
        txt.next_to(end, side, buff=0.12)
        return VGroup(line, dot, txt)

    # ---------- closing ----------
    def takeaway(self, lines, dim=()):
        items = VGroup(*[T(wrap(l, 24), 44, INK if i else ACC, weight=BOLD if i == 0 else MEDIUM)
                         for i, l in enumerate(lines)]).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        box = RoundedRectangle(corner_radius=0.3, width=8.0, height=items.height + 0.9, fill_color="#FFFFFF",
                               fill_opacity=1, stroke_color="#E2DACB", stroke_width=2)
        fit(items, 7.2)
        items.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.45)
        card = VGroup(box, items).move_to(UP * 0.6)
        anims = [FadeIn(box, scale=0.96)] + ([FadeOut(self.cap)] if self.cap else [])
        anims += [m.animate.set_opacity(0.12) for m in dim]
        self.play(*anims, run_time=0.5)
        self.cap = None
        self.play(LaggedStart(*[FadeIn(i, shift=RIGHT * 0.2) for i in items], lag_ratio=0.35), run_time=1.2)
        self.wait(2.2)
        return card

    def endcard(self, keep=()):
        self.play(*[FadeOut(m) for m in self.mobjects if m not in keep], run_time=0.5)
        save = fit(T(wrap(self.SAVE, 18), 66, weight=BOLD), 7.6).move_to(UP * 2.4)
        icon = self.bookmark().next_to(save, UP, buff=0.5)
        follow = T(f"Follow {HANDLE}", 44, ACC, weight=BOLD).next_to(save, DOWN, buff=0.9)
        nxt = T(self.NEXT or f"Day {self.DAY + 1} drops tomorrow", 38, MUTED).next_to(follow, DOWN, buff=0.3)
        link = T("Full article: link in bio", 36, MUTED).next_to(nxt, DOWN, buff=0.25)
        tag = self.tag().next_to(link, DOWN, buff=0.8)
        self.play(FadeIn(icon, shift=DOWN * 0.2), Write(save), run_time=0.9)
        self.play(FadeIn(follow), FadeIn(nxt), FadeIn(link), FadeIn(tag), run_time=0.6)
        self.wait(2.2)

    def bookmark(self):
        pts = [[-0.35, 0.45, 0], [0.35, 0.45, 0], [0.35, -0.45, 0], [0, -0.2, 0], [-0.35, -0.45, 0]]
        return Polygon(*pts, stroke_color=ACC, stroke_width=6, fill_opacity=0)


# ---------- reusable drawings ----------
def ground(y=1.0, depth=4.0, width=9.4):
    earth = Rectangle(width=width, height=depth, fill_color=EARTH, fill_opacity=1, stroke_width=0)
    earth.move_to([0, y - depth / 2, 0])
    line = Line([-width / 2, y, 0], [width / 2, y, 0], stroke_color=INK, stroke_width=3)
    return VGroup(earth, line)


def truck(scale=1.0, color=BLUE):
    body = RoundedRectangle(corner_radius=0.08, width=2.1, height=1.0, fill_color=color, fill_opacity=1, stroke_width=0)
    cab = RoundedRectangle(corner_radius=0.08, width=0.8, height=0.75, fill_color=color, fill_opacity=1, stroke_width=0)
    cab.next_to(body, RIGHT, buff=0.06).align_to(body, DOWN)
    win = Rectangle(width=0.35, height=0.28, fill_color="#DDE8F3", fill_opacity=1, stroke_width=0).move_to(cab).shift(UP * 0.12 + RIGHT * 0.12)
    wheels = VGroup(*[Circle(radius=0.22, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(body.get_bottom() + RIGHT * x)
                      for x in (-0.6, 0.55)],
                    Circle(radius=0.22, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(cab.get_bottom()))
    g = VGroup(body, cab, win, wheels)
    return g.scale(scale)
