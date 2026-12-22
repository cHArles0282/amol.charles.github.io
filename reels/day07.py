from reel import *


class Day07(Reel):
    DAY = 7
    TITLE = "The 40% rule for ducts"
    TOPIC = "Fill ratio and jam ratio"
    HOOK = "Too full and the pull jams."
    HOOK_ACCENT = "the pull jams."
    SAVE = "Save this for your next duct calculation"

    def construct(self):
        self.hook()
        c = np.array([0, 0.55, 0])
        R = 2.3
        wall = Annulus(inner_radius=R, outer_radius=R + 0.35, fill_color=DUCT, fill_opacity=1, stroke_width=0).move_to(c)
        bore = Circle(radius=R, fill_color="#FBF8F2", fill_opacity=1, stroke_width=0).move_to(c)
        self.caption("Look at the duct end-on.", hold=1.0)
        self.play(FadeIn(bore), DrawBorderThenFill(wall), run_time=0.8)

        od = DoubleArrow(c + LEFT * (R + 0.35) + DOWN * (R + 0.65), c + RIGHT * (R + 0.35) + DOWN * (R + 0.65),
                         buff=0, stroke_width=3, color=MUTED, tip_length=0.18)
        od_t = T("outside diameter", 32, MUTED).next_to(od, DOWN, buff=0.1)
        idl = DoubleArrow(c + LEFT * R, c + RIGHT * R, buff=0, stroke_width=4, color=BLUE, tip_length=0.2)
        id_t = T("inside diameter (bore)", 34, BLUE, weight=BOLD).next_to(idl, UP, buff=0.12)
        self.play(GrowFromCenter(od), FadeIn(od_t), run_time=0.6)
        self.caption("Use the real bore from the data sheet. A 2 inch duct is not 2 inches inside.")
        self.play(GrowFromCenter(idl), FadeIn(id_t), run_time=0.6)
        self.wait(0.6)
        self.play(FadeOut(VGroup(od, od_t, idl, id_t)), run_time=0.4)

        self.caption("Fill ratio = cable area ÷ inside area of the duct.")
        meter_lbl = T("FILL", 30, MUTED, weight=BOLD)
        tr = ValueTracker(0)
        colr = {"c": INK}
        meter_lbl.move_to(UP * 3.9 + LEFT * 1.3)
        val = always_redraw(lambda: T(f"{tr.get_value():.0f}%", 72, colr["c"], weight=BOLD).next_to(meter_lbl, RIGHT, buff=0.3))
        meter = VGroup(meter_lbl, val)
        self.play(FadeIn(meter), run_time=0.3)
        cables = [(1.0, (1.17, -0.03), 18.9), (0.9, (-0.31, 1.27), 34.2),
                  (0.55, (0.49, -1.62), 39.9), (0.7, (-1.02, -0.37), 49.2)]
        circles = []
        for i, (r, (x, y), f) in enumerate(cables):
            col = RED if f > 40.5 else ACC
            ci = Circle(radius=r, fill_color=col, fill_opacity=0.9, stroke_color=INK, stroke_width=2).move_to(c + np.array([x, y, 0]))
            circles.append(ci)
            if i == 2:
                self.caption("Three or more cables: plan for 40% at most. The NEC limit, borrowed by telecom.")
            if i == 3:
                self.caption("Add one more and it is over 40%. Go up a duct size.")
            self.play(FadeIn(ci, scale=0.6), tr.animate.set_value(f), run_time=0.8)
            if i == 2:
                ok = T("OK", 44, GREEN, weight=BOLD).move_to(UP * 3.9 + RIGHT * 2.4)
                colr["c"] = GREEN
                self.play(FadeIn(ok), run_time=0.3)
                self.wait(0.8)
            elif i == 3:
                colr["c"] = RED
                self.play(FadeOut(ok), Wiggle(circles[3]), run_time=0.7)
                self.wait(0.6)
            else:
                self.wait(0.5)

        # where 40% comes from
        self.play(*[FadeOut(ci) for ci in circles], FadeOut(meter), FadeOut(bore), FadeOut(wall), run_time=0.5)
        self.caption("Where 40% comes from: NEC Chapter 9 conduit fill limits.", hold=0.6)
        rows = [("1 cable", "53%"), ("2 cables", "31%"), ("3 or more", "40%")]
        tbl = VGroup()
        for j, (a, b) in enumerate(rows):
            ta = T(a, 46, INK, weight=MEDIUM).move_to([-1.2, 2.6 - j * 1.25, 0]).align_to([-3.4, 0, 0], LEFT)
            tb = T(b, 64, ACC if j == 2 else INK, weight=BOLD).move_to([2.2, 2.6 - j * 1.25, 0])
            ln = Line([-3.6, 2.0 - j * 1.25, 0], [3.6, 2.0 - j * 1.25, 0], stroke_color="#E2DACB", stroke_width=2)
            tbl.add(VGroup(ta, tb, ln))
        for rw in tbl:
            self.play(FadeIn(rw, shift=RIGHT * 0.2), run_time=0.45)
        self.caption("Two cables get the lowest limit: two round cables wedge easily. Telecom borrowed the 40% rule.")
        self.play(FadeOut(tbl), FadeIn(bore), FadeIn(wall), run_time=0.5)
        circles = []

        # jam ratio
        self.caption("Now three equal cables, each a third of the bore.", hold=1.4)
        r = R / 3
        start = [(-1.0, 1.0), (0.9, 1.2), (0.0, -1.2)]
        trio = [Circle(radius=r - 0.01, fill_color=ACC, fill_opacity=0.9, stroke_color=INK, stroke_width=2)
                .move_to(c + np.array([x, y, 0])) for x, y in start]
        self.play(*[FadeIn(t, scale=0.6) for t in trio], run_time=0.6)
        jam = VGroup(T("JAM RATIO", 30, MUTED, weight=BOLD), T("1.5 ÷ 0.5 = 3.0", 56, INK, weight=BOLD)).arrange(RIGHT, buff=0.3)
        fit(jam, 7.6).move_to(UP * 3.9)
        self.play(FadeIn(jam), run_time=0.4)
        self.caption("In a bend they line up side by side and wedge. Jam zone: 2.8 to 3.2.")
        targets = [c + LEFT * 2 * r, c, c + RIGHT * 2 * r]
        self.play(*[t.animate.move_to(p) for t, p in zip(trio, targets)], run_time=1.2)
        self.play(*[t.animate.set_fill(RED) for t in trio], wall.animate.set_fill(RED), run_time=0.3)
        self.play(*[Wiggle(t, scale_value=1.04) for t in trio], run_time=0.7)
        self.caption("Fill is only 33%, yet the pull still jams.")
        self.wait(0.8)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Size a duct", "Divide cable area by the real inside area.",
                       "Over 40%? Go up a size.", "Three cables? Check the jam ratio."], dim=dim)
        self.endcard()
