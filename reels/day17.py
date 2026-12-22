from reel import *


class Day17(Reel):
    DAY = 17
    TITLE = "Every inch on a pole counts"
    TOPIC = "Utility pole clearances"
    HOOK = "One wrong height fails the permit, or worse."
    HOOK_ACCENT = "fails the permit, or worse."
    SAVE = "Save this for your next pole survey"

    def construct(self):
        self.hook()
        k = 0.05
        px = -2.8
        yp = 3.4
        yc1 = yp - 40 * k
        yc2 = yc1 - 12 * k
        yc3 = yc2 - 12 * k
        p = Rectangle(width=0.4, height=5.3, fill_color=POLE, fill_opacity=1, stroke_width=0).move_to([px, 1.05, 0])
        self.play(FadeIn(p), run_time=0.3)
        bands = [("supply space", yp + 0.3, yp - 0.05, "#F3D9C9"), ("safety zone", yp - 0.05, yc1 + 0.05, "#EFE7D6"),
                 ("comms space", yc1 + 0.05, yc3 - 0.3, "#D9E6F2")]
        bg = VGroup()
        for name, y1, y2, col in bands:
            r = Rectangle(width=6.8, height=y1 - y2, fill_color=col, fill_opacity=0.8, stroke_width=0).move_to([px + 3.6, (y1 + y2) / 2, 0])
            t = T(name, 30, MUTED, weight=BOLD).move_to(r).align_to(r, RIGHT).shift(LEFT * 0.2)
            bg.add(VGroup(r, t))
        self.play(LaggedStart(*[FadeIn(b) for b in bg], lag_ratio=0.3), run_time=0.8)
        self.bring_to_front(p)
        self.caption("Three zones, top to bottom: supply space for power, an empty safety zone, then the comms space.")
        power = Line([px, yp, 0], [px + 4.5, yp, 0], stroke_color="#C8602A", stroke_width=6)
        c1 = Line([px, yc1, 0], [px + 4.5, yc1, 0], stroke_color=INK, stroke_width=6)
        self.play(Create(power), Create(c1), run_time=0.6)
        d40 = dim_v(px - 0.45, yp, yc1, "40 in", LEFT, ACC, 30)
        self.play(Create(d40), run_time=0.4)
        self.caption("US NESC: 40 inches at the pole, from the lowest power conductor to the highest comms cable.")
        c2 = Line([px, yc2, 0], [px + 4.5, yc2, 0], stroke_color=BLUE, stroke_width=6)
        c3 = Line([px, yc3, 0], [px + 4.5, yc3, 0], stroke_color=GREEN, stroke_width=6)
        self.play(Create(c2), Create(c3), run_time=0.6)
        d12 = dim_v(px - 0.45, yc1, yc2, "12 in", LEFT, INK, 28)
        self.play(Create(d12), run_time=0.4)
        self.caption("12 inches between neighbouring comms attachments. Overlashed cables share one attachment.")
        lamp = VGroup(Line([px, yc1 + 0.8, 0], [px + 1.4, yc1 + 1.1, 0], stroke_color="#7A7A7A", stroke_width=6),
                      Ellipse(width=0.5, height=0.2, fill_color="#E8B931", fill_opacity=1, stroke_width=0).move_to([px + 1.5, yc1 + 1.05, 0]))
        self.play(FadeIn(lamp), run_time=0.4)
        self.play(Indicate(lamp, color=RED), run_time=0.8)
        self.caption("Watch the streetlights: brackets and their wiring count as supply equipment. A common reason clearances fail.")

        # mid-span
        self.wipe()
        L = 3.6
        pa, pb = pole(-L, -1.3, 3.5, w=0.3), pole(L, -1.3, 3.5, w=0.3)
        self.play(FadeIn(pa), FadeIn(pb), run_time=0.3)
        pw = ParametricFunction(lambda x: np.array([x, 3.2 - 0.9 * (1 - (x / L) ** 2), 0]), t_range=[-L, L], stroke_color="#C8602A", stroke_width=5)
        cm = ParametricFunction(lambda x: np.array([x, 1.2 - 0.4 * (1 - (x / L) ** 2), 0]), t_range=[-L, L], stroke_color=INK, stroke_width=5)
        self.play(Create(pw), Create(cm), run_time=0.8)
        dp = dim_v(-L + 0.5, 3.2 - 0.9 * (1 - ((-L + 0.5) / L) ** 2), 1.2 - 0.4 * (1 - ((-L + 0.5) / L) ** 2), "40 in", RIGHT, INK, 28)
        dm = dim_v(0, 2.3, 0.8, "30 in", RIGHT, ACC, 30)
        self.play(Create(dp), run_time=0.4)
        self.play(Create(dm), run_time=0.4)
        self.caption("Power sags more than comms, so the gap shrinks at mid-span. The rule there is 30 inches.")

        # ground clearance
        self.wipe()
        gy = -1.3
        self.play(FadeIn(ground(gy, depth=0.5)), run_time=0.3)
        q1, q2 = pole(-L, gy, 3.6, w=0.3), pole(L, gy, 3.6, w=0.3)
        cab = ParametricFunction(lambda x: np.array([x, 3.3 - 0.5 * (1 - (x / L) ** 2), 0]), t_range=[-L, L], stroke_color=INK, stroke_width=5)
        self.play(FadeIn(q1), FadeIn(q2), Create(cab), run_time=0.6)
        tr = truck(1.5).move_to([-1.0, 0, 0]).align_to([0, gy, 0], DOWN)
        self.play(FadeIn(tr), run_time=0.4)
        dg = dim_v(1.6, gy, 2.8, "15.5 ft", RIGHT, ACC, 34)
        self.play(Create(dg), run_time=0.5)
        self.caption("Comms cable over roads, alleys and driveways: at least 15.5 ft, measured at maximum sag.")
        self.caption("Over pedestrian-only areas: 9.5 ft.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Clearance checklist", "40 in below power at the pole.", "30 in at mid-span.",
                       "12 in between comms cables.", "15.5 ft over roads, at max sag."], dim=dim)
        self.endcard()
