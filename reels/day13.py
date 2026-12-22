from reel import *


class Day13(Reel):
    DAY = 13
    TITLE = "ADSS or lashed cable?"
    TOPIC = "Choosing the right aerial fiber design"
    HOOK = "Same pole line, two very different cables."
    HOOK_ACCENT = "two very different cables."
    SAVE = "Save this for your next aerial design"

    def construct(self):
        self.hook()
        # cross-sections
        ca, cl = np.array([-2.0, 1.6, 0]), np.array([2.0, 1.6, 0])
        adss = VGroup(Circle(radius=1.25, fill_color="#222222", fill_opacity=1, stroke_width=0),
                      Annulus(inner_radius=0.7, outer_radius=1.0, fill_color="#E8C547", fill_opacity=1, stroke_width=0),
                      *[Circle(radius=0.2, fill_color=c, fill_opacity=1, stroke_width=0).move_to(0.38 * np.array([np.cos(a), np.sin(a), 0]))
                        for c, a in zip([BLUE, ACC, GREEN, "#8E5BB5", "#E8B931", "#7A7A7A"], np.arange(0, 2 * PI, PI / 3))]).move_to(ca)
        strand = VGroup(*[Circle(radius=0.16, fill_color="#BFC5CC", fill_opacity=1, stroke_color=STEEL, stroke_width=2).move_to(v)
                          for v in [ORIGIN] + [0.32 * np.array([np.cos(a), np.sin(a), 0]) for a in np.arange(0, 2 * PI, PI / 3)]]).move_to(cl + UP * 0.9)
        cab = Circle(radius=0.6, fill_color="#222222", fill_opacity=1, stroke_width=0).move_to(cl + DOWN * 0.35)
        lash = Ellipse(width=1.6, height=2.6, stroke_color=STEEL, stroke_width=4).move_to(cl + UP * 0.25)
        t1 = T("ADSS", 40, INK, weight=BOLD).next_to(adss, DOWN, buff=0.35)
        t2 = T("Lashed", 40, INK, weight=BOLD).move_to([cl[0], t1.get_y(), 0])
        self.play(FadeIn(adss), FadeIn(t1), run_time=0.6)
        la = self.label(adss[1].get_top() + DOWN * 0.05, "aramid yarn", UP + RIGHT * 0.3, 0.5, "#B8941F", 30)
        self.play(Create(la), run_time=0.4)
        self.caption("ADSS: all-dielectric self-supporting. Aramid yarn inside carries the span tension. No metal at all.")
        self.play(FadeIn(strand), FadeIn(cab), Create(lash), FadeIn(t2), run_time=0.7)
        lb = self.label(strand.get_right(), "steel strand", RIGHT, 0.4, STEEL, 30)
        self.play(Create(lb), run_time=0.3)
        self.caption("Lashed: an ordinary fiber cable wrapped to a steel strand. The strand carries the load.")

        # on the pole
        self.wipe()
        gy = -1.2
        self.play(FadeIn(ground(gy, depth=0.5)), run_time=0.3)
        p = pole(-2.6, gy, 3.5, w=0.36)
        arm = Rectangle(width=2.2, height=0.14, fill_color=POLE_D, fill_opacity=1, stroke_width=0).move_to([-2.6, 3.2, 0])
        self.play(GrowFromEdge(p, DOWN), FadeIn(arm), run_time=0.5)
        pw = VGroup(*[Line([x, 3.32, 0], [4.6, 3.12, 0], stroke_color=INK, stroke_width=4) for x in (-3.6, -1.6)])
        adss_l = Line([-2.4, 2.3, 0], [4.6, 2.05, 0], stroke_color="#222222", stroke_width=7)
        strand_l = Line([-2.4, 0.9, 0], [4.6, 0.65, 0], stroke_color=STEEL, stroke_width=4)
        lashed_l = Line([-2.4, 0.75, 0], [4.6, 0.5, 0], stroke_color=ACC, stroke_width=7)
        self.play(Create(pw), run_time=0.5)
        sp = chip("supply space", "#C8602A", 28).move_to([1.3, 3.65, 0])
        self.play(FadeIn(sp), run_time=0.3)
        self.play(Create(adss_l), run_time=0.6)
        l1 = self.label(adss_l.point_from_proportion(0.55), "ADSS", DOWN, 0.4, INK, 32)
        self.play(Create(l1), run_time=0.3)
        self.caption("With a track-resistant jacket, ADSS can go in the supply space, close to power conductors.")
        cp = chip("comms space", BLUE, 28).move_to([1.3, 1.45, 0])
        self.play(Create(strand_l), Create(lashed_l), FadeIn(cp), run_time=0.6)
        l2 = self.label(lashed_l.point_from_proportion(0.55), "lashed cable", DOWN, 0.4, ACC, 32)
        self.play(Create(l2), run_time=0.3)
        self.caption("Lashed cable lives in the comms space. Its steel strand must be bonded and grounded.")
        over = Line([-2.4, 0.6, 0], [4.6, 0.35, 0], stroke_color=BLUE, stroke_width=7)
        self.play(Create(over), run_time=0.6)
        self.caption("Growth is easy on a lashed route: overlash a new cable onto the existing bundle.")

        self.wipe()
        tbl = table([["", "ADSS", "Lashed"], ["Strength", "Aramid yarn", "Steel strand"], ["Metal", "None", "Bond and ground"],
                     ["Add cables", "New hardware", "Overlash"], ["Long spans", "Yes", "Limited"]],
                    [-3.8, -0.9, 1.6], y0=3.1, dy=1.0, size=36)
        self.caption("Side by side:", hold=0.3)
        self.rows(tbl, hold=2.0)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Pick by the route", "No strand yet? ADSS.", "Long spans or power space? ADSS.",
                       "Route will keep growing? Lashed."], dim=dim)
        self.endcard()
