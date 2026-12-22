from reel import *


class Day20(Reel):
    DAY = 20
    TITLE = "Will the pole hold one more?"
    TOPIC = "Pole loading analysis"
    HOOK = "Poles fail on the worst day of the year."
    HOOK_ACCENT = "the worst day of the year."
    SAVE = "Save this for your next pole survey"

    def meter(self, frac, label):
        bg = RoundedRectangle(corner_radius=0.1, width=0.6, height=3.4, fill_color="#E6DFD2", fill_opacity=1, stroke_width=0).move_to([2.6, 1.3, 0])
        col = RED if frac > 1 else GREEN
        h = 3.4 * min(frac, 1.12) / 1.12
        bar = RoundedRectangle(corner_radius=0.1, width=0.6, height=max(h, 0.05), fill_color=col, fill_opacity=1, stroke_width=0)
        bar.align_to(bg, DOWN).set_x(2.6)
        cap_y = bg.get_bottom()[1] + 3.4 / 1.12
        cap = DashedLine([2.1, cap_y, 0], [3.1, cap_y, 0], stroke_color=INK, stroke_width=4)
        ct = T("pole strength", 26, INK, weight=BOLD).next_to(cap, UP, buff=0.05)
        t = T(label, 28, col, weight=BOLD).next_to(bg, DOWN, buff=0.12)
        fit(t, 2.6).set_x(2.6)
        return VGroup(bg, bar, cap, ct, t)

    def construct(self):
        self.hook()
        gy = -1.0
        self.play(FadeIn(ground(gy, depth=0.8)), run_time=0.3)
        px = -1.2
        p = pole(px, gy, 3.5, w=0.42)
        self.play(GrowFromEdge(p, DOWN), run_time=0.5)
        ys = [2.9, 2.4, 1.9]
        cabs = VGroup(*[Line([px, y, 0], [-4.6, y - 0.05, 0], stroke_color=INK, stroke_width=5) for y in ys])
        self.play(Create(cabs), run_time=0.6)
        m = self.meter(0.62, "summer, 3 cables")
        self.play(FadeIn(m), run_time=0.4)
        self.caption("Wind, ice and cable tension bend the pole. The bending is largest at the ground line.")
        gl = self.label([px - 0.21, gy + 0.05, 0], "largest bending here", LEFT, 0.4, RED, 30)
        self.play(Create(gl), run_time=0.4)
        self.wait(0.6)

        # storm
        winds = VGroup(*[Arrow([-4.4, y, 0], [-3.4, y, 0], buff=0, color=BLUE, stroke_width=6, max_tip_length_to_length_ratio=0.3) for y in (3.4, 2.65, 1.2, 0.2)])
        self.play(LaggedStart(*[GrowArrow(w) for w in winds], lag_ratio=0.15), run_time=0.6)
        ice = VGroup(*[Line([px, y, 0], [-4.6, y - 0.05, 0], stroke_color="#BFD9EA", stroke_width=16) for y in ys])
        self.add(ice); self.bring_to_front(cabs)
        self.play(FadeIn(ice), Transform(m, self.meter(0.9, "ice storm, 3 cables")), run_time=0.8)
        new = Line([px, 1.4, 0], [-4.6, 1.35, 0], stroke_color=ACC, stroke_width=6)
        newi = Line([px, 1.4, 0], [-4.6, 1.35, 0], stroke_color="#BFD9EA", stroke_width=16)
        self.add(newi)
        self.play(Create(new), FadeIn(newi), Transform(m, self.meter(1.08, "ice storm, 4 cables")), run_time=0.8)
        self.caption("A pole fine with three cables in summer can fail with four in an ice storm. (Bar heights are illustrative.)")

        self.wipe()
        tbl = table([["District", "Ice", "Wind", "Temp"], ["Heavy", "0.5 in", "4 psf", "0 °F"], ["Medium", "0.25 in", "4 psf", "15 °F"],
                     ["Light", "None", "9 psf", "30 °F"]], y0=2.8, dy=1.05, size=40)
        self.caption("The NESC sets the weather to design for, by loading district:", hold=1.0)
        self.rows(tbl, hold=1.0)
        self.caption("Grade B is stricter, used at rail and major road crossings. Grade C covers much ordinary distribution.")

        self.wipe()
        self.caption("Software does the maths. Garbage in, garbage out. It needs:", hold=1.0)
        self.flow(["Pole species, class and length", "Every attachment and its height", "Span lengths and line angle", "Existing guys",
                   "The new cable and its tension"], size=40, chars=34)
        self.wait(1.4)

        self.wipe()
        self.caption("Failed the check? It is not the end:", hold=0.3)
        self.flow(["Add a guy", "Use a lighter cable", "Add an intermediate pole", "Replace with a stronger class"], size=40, color=GREEN)
        self.wait(1.6)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["The rule", "Check the pole for the worst weather, not today's.",
                       "Every attachment counts, including yours."], dim=dim)
        self.endcard()
