from reel import *


class Day19(Reel):
    DAY = 19
    TITLE = "Why fiber hangs in loops"
    TOPIC = "Snowshoes and slack storage"
    HOOK = "That oval of cable on the strand is on purpose."
    HOOK_ACCENT = "on purpose."
    SAVE = "Save this for your next aerial design"

    def construct(self):
        self.hook()
        gy = -1.3
        self.play(FadeIn(ground(gy, depth=0.5)), run_time=0.3)
        px = 3.2
        p = pole(px, gy, 3.4, w=0.34)
        strand = Line([-4.6, 2.9, 0], [px, 3.0, 0], stroke_color=STEEL, stroke_width=5)
        cab = Line([-4.6, 2.72, 0], [px, 2.82, 0], stroke_color=ACC, stroke_width=6)
        self.play(FadeIn(p), Create(strand), Create(cab), run_time=0.6)
        clo = RoundedRectangle(corner_radius=0.1, width=0.9, height=0.4, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([px - 0.9, 2.55, 0])
        self.play(FadeIn(clo), run_time=0.3)
        lc = self.label(clo.get_bottom(), "splice closure", DOWN, 0.5, INK, 32)
        self.play(Create(lc), run_time=0.3)
        # snowshoes and oval loop
        s1 = Arc(radius=0.55, start_angle=PI / 2, angle=PI, stroke_color=INK, stroke_width=8).move_to([-2.6, 2.3, 0])
        s2 = Arc(radius=0.55, start_angle=-PI / 2, angle=PI, stroke_color=INK, stroke_width=8).move_to([0.4, 2.3, 0])
        loop = RoundedRectangle(corner_radius=0.5, width=3.9, height=1.05, stroke_color=ACC, stroke_width=6).move_to([-1.1, 2.3, 0])
        self.play(Create(s1), Create(s2), run_time=0.5)
        self.play(Create(loop), run_time=1.0)
        ls = VGroup(self.label(s1.get_bottom(), "snowshoe", DOWN, 0.9, INK, 32),
                    self.label(loop.get_bottom() + RIGHT * 0.5, "slack loop", DOWN, 0.6, ACC, 32))
        self.play(*[Create(l) for l in ls], run_time=0.4)
        self.caption("Snowshoes are curved brackets used in pairs on the strand. The spare cable winds around them in an oval.")

        # lower the closure
        self.play(FadeOut(ls), FadeOut(lc), run_time=0.3)
        drop = VGroup(Line([px - 1.35, 2.6, 0], [px - 1.35, gy + 0.5, 0]), Line([px - 0.45, 2.6, 0], [px - 0.45, gy + 0.5, 0])).set_stroke(ACC, 5)
        tech = person(1.8, BLUE).move_to([px - 2.3, gy, 0], aligned_edge=DOWN)
        self.play(loop.animate.stretch_to_fit_width(1.8).move_to([-0.2, 2.3, 0]), s1.animate.move_to([-0.9, 2.3, 0]),
                  clo.animate.move_to([px - 0.9, gy + 0.5, 0]), Create(drop), run_time=1.6)
        self.play(FadeIn(tech), run_time=0.3)
        self.caption("Slack lets the closure come down to the ground or a bucket. Splicing there is far easier than at the top of a pole.")
        self.caption("After a cut, nearby slack means a repair in hours. No slack can mean a whole new span.")

        # bend radius
        self.wipe()
        c = np.array([0, 1.6, 0])
        k = 0.14
        big = Circle(radius=12 * k, stroke_color=BLUE, stroke_width=6).move_to(c)
        small = Circle(radius=6 * k, stroke_color=GREEN, stroke_width=6).move_to(c)
        tb = T("20 × diameter while pulling", 34, BLUE, weight=BOLD).next_to(big, UP, buff=0.15)
        ts = T("10 × once installed", 34, GREEN, weight=BOLD).next_to(big, DOWN, buff=0.15)
        self.play(Create(big), FadeIn(tb), run_time=0.6)
        self.play(Create(small), FadeIn(ts), run_time=0.6)
        ex = T("Example: 0.6 in cable = 12 in, then 6 in minimum radius", 28, MUTED).move_to([0, -0.95, 0])
        fit(ex, 7.8)
        self.play(FadeIn(ex), run_time=0.3)
        self.caption("Respect the bend radius. Common rule: 20 times the cable diameter under tension, 10 times installed.")
        self.caption("Snowshoes keep the loop within it. In India the loop length is often left to the crew, so state it on the drawing.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Slack loop rules", "Leave slack at every splice point.", "Enough to lower the closure.",
                       "Stay within the bend radius.", "Record every loop on the as-built."], dim=dim)
        self.endcard()
