from reel import *
import math


class Day10(Reel):
    DAY = 10
    TITLE = "Pull fiber without breaking it"
    TOPIC = "Tension, lubricant, pull points and swivels"
    HOOK = "Pulling damage hides until the test results."
    HOOK_ACCENT = "hides until the test results."
    SAVE = "Save this for your next pull plan"

    def meter(self, val, limit=600):
        bar_bg = RoundedRectangle(corner_radius=0.1, width=6.0, height=0.36, fill_color="#E6DFD2", fill_opacity=1, stroke_width=0).move_to([0, 3.0, 0])
        frac = min(val / 1250, 1.0)
        col = RED if val > limit else GREEN
        bar = RoundedRectangle(corner_radius=0.1, width=max(6.0 * frac, 0.05), height=0.36, fill_color=col, fill_opacity=1, stroke_width=0)
        bar.align_to(bar_bg, LEFT).set_y(3.0)
        lim_x = bar_bg.get_left()[0] + 6.0 * limit / 1250
        lim = DashedLine([lim_x, 2.7, 0], [lim_x, 3.3, 0], stroke_color=INK, stroke_width=4)
        lim_t = T("600 lbf limit", 26, INK, weight=BOLD).next_to(lim, UP, buff=0.05)
        num = T(f"{val:.0f} lbf", 44, col, weight=BOLD).move_to([0, 2.2, 0])
        return VGroup(bar_bg, bar, lim, lim_t, num)

    def construct(self):
        self.hook()
        self.caption("Outside plant loose-tube cable is commonly rated 600 lbf, about 2,700 N. Pull on the strength member, never the fibers.", hold=3.6)
        # route: straight then two bends at the far end
        y0 = 0.9
        pts = [[-3.6, y0, 0], [1.6, y0, 0], [2.8, y0 - 0.0, 0]]
        route = VGroup(Line([-3.6, y0, 0], [1.4, y0, 0]), ArcBetweenPoints([1.4, y0, 0], [2.4, y0 - 1.0, 0], angle=-PI / 2),
                       ArcBetweenPoints([2.4, y0 - 1.0, 0], [3.4, y0 - 2.0, 0], angle=PI / 2)).set_stroke(DUCT, 16)
        self.play(Create(route), run_time=0.8)
        b1 = self.label(route[1].point_from_proportion(0.5), "bend", UP + RIGHT * 0.4, 0.5, size=30)
        b2 = self.label(route[2].point_from_proportion(0.5), "bend", LEFT + DOWN * 0.3, 0.5, size=30)
        self.play(Create(b1), Create(b2), run_time=0.4)
        note = T("Example: friction 0.5, 90° bends, 50 lbf back tension", 26, MUTED).move_to([0, -1.4, 0])
        fit(note, 7.8)
        self.play(FadeIn(note), run_time=0.3)
        self.caption("Friction adds tension along a straight run. Every bend multiplies it, here by about 2.2.")

        # scenario A: reel at the straight end, pulling into the bends
        reel_a = Circle(radius=0.35, stroke_color=POLE_D, stroke_width=8).move_to([-3.6, y0 + 0.6, 0])
        self.play(FadeIn(reel_a), run_time=0.3)
        self.caption("Reel at the far end from the bends:", hold=0.5)
        m = self.meter(50)
        self.play(FadeIn(m), run_time=0.3)
        eye = Dot([-3.6, y0, 0], radius=0.15, color=ACC)
        self.add(eye)
        for seg, val in [(0, 250), (1, 548), (2, 1203)]:
            self.play(MoveAlongPath(eye, route[seg]), Transform(m, self.meter(val)), run_time=1.1, rate_func=linear)
        self.play(Flash(eye, color=RED), run_time=0.5)
        self.caption("Tension reaches about 1,200 lbf. Twice the limit. The cable is damaged.")

        # scenario B: reel at the bend end
        self.play(FadeOut(reel_a), FadeOut(eye), run_time=0.3)
        reel_b = Circle(radius=0.35, stroke_color=POLE_D, stroke_width=8).move_to([3.4, y0 - 2.0 + 0.0, 0]).shift(RIGHT * 0.0 + UP * 0.0)
        reel_b.move_to([3.85, y0 - 2.3, 0])
        self.play(FadeIn(reel_b), Transform(m, self.meter(50)), run_time=0.4)
        self.caption("Same route, reel at the end nearest the bends, while the cable is still slack:", hold=0.8)
        eye = Dot([3.4, y0 - 2.0, 0], radius=0.15, color=ACC)
        self.add(eye)
        rev = [route[2].copy().reverse_points(), route[1].copy().reverse_points(), route[0].copy().reverse_points()]
        for seg, val in zip(rev, [110, 241, 441]):
            self.play(MoveAlongPath(eye, seg), Transform(m, self.meter(val)), run_time=1.1, rate_func=linear)
        self.caption("About 440 lbf. Under the limit. Same cable, same duct, just a different reel position.")

        # lubricant and swivel
        self.wipe()
        rope = Line([-3.9, 2.4, 0], [-0.6, 2.4, 0], stroke_color=STEEL, stroke_width=6)
        sw = VGroup(Circle(radius=0.28, fill_color=INK, fill_opacity=1, stroke_width=0), Line([-0.12, 0, 0], [0.12, 0, 0], stroke_color="#FFFFFF", stroke_width=4)).move_to([-0.3, 2.4, 0])
        cab = Line([0.0, 2.4, 0], [3.9, 2.4, 0], stroke_color=ACC, stroke_width=8)
        self.play(Create(rope), FadeIn(sw), Create(cab), run_time=0.6)
        ls = self.label(sw.get_bottom(), "breakaway swivel", DOWN, 0.6, size=32)
        self.play(Create(ls), Rotate(rope, 0.0), run_time=0.4)
        self.play(Rotate(sw, 4 * PI), run_time=0.7)
        self.caption("A swivel keeps pulling-tape twist out of the cable. A breakaway swivel's shear pin lets go before the cable's limit.")
        gel = VGroup(*[Dot([x, 2.4 + (0.18 if i % 2 else -0.18), 0], radius=0.07, color=BLUE) for i, x in enumerate(np.arange(0.3, 3.8, 0.4))])
        self.play(LaggedStart(*[FadeIn(g, scale=0.3) for g in gel], lag_ratio=0.1), run_time=0.8)
        self.caption("Lubricate all the way: water-based gel at the feed end. Never grease, oil or dish soap.")

        # figure eight
        fig = ParametricFunction(lambda t: np.array([2.0 * np.sin(t), 1.0 * np.sin(2 * t), 0]), t_range=[0, 2 * PI], stroke_color=ACC, stroke_width=7).move_to([0, 0.0, 0])
        self.play(Create(fig), run_time=1.2)
        self.caption("Too long for one pull? Pull to a midpoint and lay it in a figure-eight so it can't twist. Then pull onward.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["A good pull is", "Slow.", "Lubricated.", "Measured.", "Boring."], dim=dim)
        self.endcard()
