from reel import *


class Day03(Reel):
    DAY = 3
    TITLE = "Where fiber climbs the pole"
    TOPIC = "Pole risers, U-guards and building risers"
    HOOK = "The first 8 feet up a pole is where cables get hit."
    HOOK_ACCENT = "where cables get hit."
    SAVE = "Save this for your next pole survey"

    def construct(self):
        self.hook()
        gy = -1.2
        self.play(FadeIn(ground(gy, depth=1.3)), run_time=0.4)
        px, top = 1.4, 3.0
        p = pole(px, gy, top, w=0.36)
        hx = -3.1
        hh = Rectangle(width=1.4, height=0.75, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3).move_to([hx, gy - 0.375, 0])
        self.play(GrowFromEdge(p, DOWN), FadeIn(hh), run_time=0.6)
        self.caption("Underground feeder cables meet aerial side streets at a pole.")

        dy = gy - 0.5
        rx = px + 0.28
        r = 0.7
        duct = VGroup(Line([hx + 0.7, dy, 0], [rx - r, dy, 0]),
                      ArcBetweenPoints([rx - r, dy, 0], [rx, dy + r, 0], angle=PI / 2),
                      Line([rx, dy + r, 0], [rx, gy + 2.6, 0])).set_stroke(DUCT, 16)
        self.play(Create(duct[0]), run_time=0.5)
        self.play(Create(duct[1]), run_time=0.4)
        lab_s = self.label(duct[1].point_from_proportion(0.5), "long sweep", DOWN + RIGHT * 0.5, 0.45, size=32)
        self.play(Create(lab_s), run_time=0.3)
        self.caption("The cable leaves the duct through a long sweep, a gentle bend, and rises up the pole.")
        self.play(Create(duct[2]), run_time=0.6)
        straps = VGroup(*[Line([rx - 0.18, gy + 0.4 + k * 0.55, 0], [rx + 0.18, gy + 0.4 + k * 0.55, 0], stroke_color=INK, stroke_width=5) for k in range(4)])
        self.play(LaggedStart(*[Create(s) for s in straps], lag_ratio=0.2), run_time=0.5)
        d8 = dim_v(rx + 0.55, gy, gy + 2.6, "about 8 ft", RIGHT, ACC, 32)
        self.play(Create(d8), run_time=0.5)
        self.caption("Mowers, vehicles and people reach the lowest 8 feet. The NESC wants that part protected.")

        strand = Line([px, top - 0.4, 0], [4.8, top - 0.7, 0], stroke_color=INK, stroke_width=3)
        cable = VGroup(Line([hx + 0.2, dy, 0], [rx - r, dy, 0]),
                       ArcBetweenPoints([rx - r, dy, 0], [rx, dy + r, 0], angle=PI / 2),
                       Line([rx, dy + r, 0], [rx, top - 0.55, 0]),
                       ArcBetweenPoints([rx, top - 0.55, 0], [rx + 0.5, top - 0.6, 0], angle=-PI * 0.8),
                       Line([rx + 0.5, top - 0.6, 0], [4.8, top - 0.82, 0])).set_stroke(ACC, 5)
        self.play(Create(strand), run_time=0.4)
        self.play(Create(cable), run_time=1.6, rate_func=linear)
        labs = VGroup(self.label(duct[2].point_from_proportion(0.6), "riser conduit", LEFT, 1.2, size=32),
                      self.label(cable[3].point_from_proportion(0.5), "drip loop", UP + LEFT * 0.6, 0.4, size=32),
                      self.label(strand.point_from_proportion(0.75), "strand", UP, 0.4, size=32))
        self.play(*[Create(l) for l in labs], FadeOut(lab_s), run_time=0.6)
        self.caption("Above the guard, the cable climbs to the comms space and joins the aerial strand.")

        # U-guard vs conduit
        self.wipe()
        cy = 3.0
        u = VGroup(Arc(radius=0.75, start_angle=0, angle=PI, stroke_color=STEEL, stroke_width=10),
                   Line([-0.75, 0, 0], [-0.75, -0.55, 0], stroke_color=STEEL, stroke_width=10),
                   Line([0.75, 0, 0], [0.75, -0.55, 0], stroke_color=STEEL, stroke_width=10))
        u.rotate(-PI / 2)
        wood1 = Rectangle(width=0.35, height=2.0, fill_color=POLE, fill_opacity=1, stroke_width=0)
        g1 = VGroup(wood1, u.next_to(wood1, RIGHT, buff=-0.02), Dot(color=ACC, radius=0.18).move_to(u.get_center() + LEFT * 0.1))
        wood2 = wood1.copy()
        ring = Annulus(inner_radius=0.55, outer_radius=0.72, fill_color=STEEL, fill_opacity=1, stroke_width=0)
        g2 = VGroup(wood2, ring.next_to(wood2, RIGHT, buff=0.0), Dot(color=ACC, radius=0.18))
        g2[2].move_to(ring)
        g1.scale(0.8).move_to([-1.9, cy, 0]); g2.scale(0.8).move_to([1.9, cy, 0])
        t1 = T("U-guard", 38, INK, weight=BOLD).next_to(g1, DOWN, buff=0.2)
        t2 = T("Riser conduit", 38, INK, weight=BOLD).next_to(g2, DOWN, buff=0.2)
        self.play(FadeIn(g1), FadeIn(t1), FadeIn(g2), FadeIn(t2), run_time=0.6)
        self.caption("Seen from above: a U-guard covers three sides. A conduit closes all the way round.", hold=2.4)
        tbl = table([["", "U-guard", "Conduit"], ["Add cable later", "Lay in", "Pull through"],
                     ["Vehicle impact", "Fair", "Good"], ["Water", "Gets in", "Capped"]],
                    [-3.8, -0.2, 1.9], y0=1.2, dy=0.75, size=34)
        self.rows(tbl, hold=0.6)
        self.caption("Pulling through a conduit later is harder, so size it for future cables from day one.")

        # building riser
        self.wipe()
        floors = VGroup(*[Rectangle(width=5.0, height=0.22, fill_color=CONC_D, fill_opacity=1, stroke_width=0).move_to([0, 3.3 - k * 1.6, 0]) for k in range(4)])
        rcab = Line([-0.7, 3.6, 0], [-0.7, -1.9, 0], stroke_color=ACC, stroke_width=6)
        stops = VGroup(*[Rectangle(width=0.55, height=0.3, fill_color=RED, fill_opacity=1, stroke_width=0).move_to([-0.7, f.get_y(), 0]) for f in floors])
        self.play(LaggedStart(*[FadeIn(f) for f in floors], lag_ratio=0.15), run_time=0.6)
        self.play(Create(rcab), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(s, scale=0.6) for s in stops], lag_ratio=0.2), run_time=0.6)
        bl = VGroup(self.label(rcab.point_from_proportion(0.42), "OFNR riser cable", RIGHT, 0.7, ACC, 32),
                    self.label(stops[2].get_left(), "fire-stop", LEFT, 0.9, RED, 32))
        self.play(*[Create(l) for l in bl], run_time=0.5)
        self.caption("Inside buildings: riser-rated OFNR cable, or plenum OFNP in air-handling space. Fire-stop every floor.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Riser checklist", "Protect the lowest 8 feet.", "U-guard: quick, open to water.",
                       "Conduit: sealed, plan spare space.", "Fire-stop every floor."], dim=dim)
        self.endcard()
