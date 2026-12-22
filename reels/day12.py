from reel import *


class Day12(Reel):
    DAY = 12
    TITLE = "Why aerial fiber doesn't fall"
    TOPIC = "Strand and lashing, explained"
    HOOK = "Fiber can't hold its own weight."
    HOOK_ACCENT = "its own weight."
    SAVE = "Save this for your next pole-line review"

    def construct(self):
        self.hook()
        gy = -1.3
        L = 3.4
        y0, sag = 2.6, 0.55
        sy = lambda x: y0 - sag * (1 - (x / L) ** 2)
        self.play(FadeIn(ground(gy, depth=0.6)), run_time=0.3)
        p1, p2 = pole(-L, gy, 3.3, w=0.3), pole(L, gy, 3.3, w=0.3)
        self.play(GrowFromEdge(p1, DOWN), GrowFromEdge(p2, DOWN), run_time=0.5)
        strand = ParametricFunction(lambda x: np.array([x, sy(x), 0]), t_range=[-L, L], stroke_color=STEEL, stroke_width=6)
        self.play(Create(strand), run_time=0.8)
        ls = self.label(strand.point_from_proportion(0.25), "strand", UP, 0.5, STEEL, 32)
        self.play(Create(ls), run_time=0.3)
        self.caption("A steel strand is tensioned pole to pole to a designed sag. It carries the load.")
        cable = ParametricFunction(lambda x: np.array([x, sy(x) - 0.22, 0]), t_range=[-L, L], stroke_color=ACC, stroke_width=6)
        self.play(Create(cable), run_time=0.8)
        lc = self.label(cable.point_from_proportion(0.72), "fiber cable", DOWN, 0.6, ACC, 32)
        self.play(Create(lc), run_time=0.3)
        self.caption("The fiber cable hangs just below it. On its own, it has very little strength.")

        lasher = RoundedRectangle(corner_radius=0.08, width=0.6, height=0.45, fill_color=INK, fill_opacity=1, stroke_width=0)
        lasher.move_to([-L + 0.3, sy(-L + 0.3) - 0.1, 0])
        wrap_ = ParametricFunction(lambda x: np.array([x, sy(x) - 0.11 + 0.15 * np.sin(18 * x), 0]), t_range=[-L + 0.3, L - 0.3],
                                   stroke_color="#BFC5CC", stroke_width=3)
        self.play(FadeIn(lasher), run_time=0.3)
        self.caption("A lashing machine rides the strand and spirals thin stainless wire around both.", hold=0.3)
        self.play(Create(wrap_), MoveAlongPath(lasher, ParametricFunction(lambda x: np.array([x, sy(x) - 0.1, 0]), t_range=[-L + 0.3, L - 0.3])),
                  run_time=3.0, rate_func=linear)
        self.play(FadeOut(lasher), run_time=0.3)
        ll = self.label(wrap_.point_from_proportion(0.5), "lashing wire", DOWN, 1.2, INK, 32)
        clamps = VGroup(*[Rectangle(width=0.3, height=0.32, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([x, y0 - 0.1, 0]) for x in (-L + 0.25, L - 0.25)])
        self.play(Create(ll), FadeIn(clamps), run_time=0.4)
        self.caption("Heavier bundles get two wires: double lashing. At each pole, the strand is clamped and the cable dressed.")

        # strand cross-section
        self.wipe()
        c = np.array([-1.8, 1.8, 0])
        r = 0.45
        wires = VGroup(Circle(radius=r, fill_color="#BFC5CC", fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to(c),
                       *[Circle(radius=r, fill_color="#BFC5CC", fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to(c + 2 * r * np.array([np.cos(a), np.sin(a), 0]))
                         for a in np.arange(0, 2 * PI, PI / 3)])
        self.play(LaggedStart(*[FadeIn(w, scale=0.5) for w in wires], lag_ratio=0.1), run_time=0.8)
        st = VGroup(T("7-wire galvanized steel", 34, INK, weight=BOLD), T("US sizes: 6.6M and 10M", 32, MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        st.next_to(wires, RIGHT, buff=0.4)
        fit(st, 3.9)
        self.play(FadeIn(st), run_time=0.4)
        self.caption("The strand: usually 7 steel wires twisted together.")

        # overlash
        self.wipe()
        self.play(FadeIn(ground(gy, depth=0.6)), FadeIn(p1), FadeIn(p2), FadeIn(strand), FadeIn(cable), FadeIn(wrap_), run_time=0.5)
        cable2 = ParametricFunction(lambda x: np.array([x, sy(x) - 0.36, 0]), t_range=[-L, L], stroke_color=BLUE, stroke_width=6)
        self.play(Create(cable2), run_time=0.8)
        lc2 = self.label(cable2.point_from_proportion(0.3), "new cable, overlashed", DOWN, 0.8, BLUE, 32)
        self.play(Create(lc2), run_time=0.3)
        self.caption("Overlashing: lash new fiber onto the existing bundle. No new strand, often a simpler permit.")

        # figure 8
        self.wipe()
        f8 = VGroup(Circle(radius=0.35, fill_color="#BFC5CC", fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([-1.5, 2.6, 0]),
                    Rectangle(width=0.18, height=0.6, fill_color="#222222", fill_opacity=1, stroke_width=0).move_to([-1.5, 1.95, 0]),
                    Circle(radius=0.75, fill_color="#222222", fill_opacity=1, stroke_width=0).move_to([-1.5, 0.95, 0]))
        lab = VGroup(self.label(f8[0].get_right(), "built-in steel messenger", RIGHT, 0.6, INK, 30),
                     self.label(f8[2].get_right(), "fiber cable", RIGHT, 0.6, INK, 30))
        self.play(FadeIn(f8), *[Create(l) for l in lab], run_time=0.6)
        self.caption("Strand and lash is the US default. India leans on figure-8 cable with a built-in steel messenger.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Remember", "The strand carries the load.", "Lashing ties the cable to it.",
                       "Overlash to add cables.", "Bond and ground the strand."], dim=dim)
        self.endcard()
