from reel import *


class Day04(Reel):
    DAY = 4
    TITLE = "Which pipe carries your fiber?"
    TOPIC = "PVC, HDPE and innerduct compared"
    HOOK = "The pathway outlives the cable by decades."
    HOOK_ACCENT = "outlives the cable"
    SAVE = "Save this for your next route design"

    def construct(self):
        self.hook()
        # rigid PVC
        gy = 1.2
        self.play(FadeIn(ground(gy, depth=3.0)), run_time=0.4)
        trench = Rectangle(width=8.6, height=1.4, fill_color="#C4B091", fill_opacity=1, stroke_width=0).move_to([0, gy - 0.7, 0])
        self.play(FadeIn(trench), run_time=0.3)
        sticks = VGroup(*[Rectangle(width=2.75, height=0.32, fill_color="#E9E9E6", fill_opacity=1, stroke_color=STEEL, stroke_width=2)
                          .move_to([-2.9 + k * 2.9, gy - 1.0, 0]) for k in range(3)])
        joints = VGroup(*[Rectangle(width=0.22, height=0.42, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([-1.45 + k * 2.9, gy - 1.0, 0]) for k in range(2)])
        p_t = chip("Rigid PVC", INK).move_to([0, 3.3, 0])
        self.play(FadeIn(p_t), LaggedStart(*[FadeIn(s, shift=DOWN * 0.3) for s in sticks], lag_ratio=0.3), run_time=0.9)
        self.play(FadeIn(joints, scale=0.5), run_time=0.3)
        lj = self.label(joints[0].get_bottom(), "solvent-cemented joint", DOWN, 0.6, size=32)
        self.play(Create(lj), run_time=0.4)
        self.caption("Rigid PVC: 10 or 20 foot sticks, cemented together. Made for open trenches and concrete duct banks.")
        self.caption("Straight and stiff, so it is too stiff to pull through a drilled bore.", hold=1.8)

        # HDPE
        self.wipe()
        gy = 1.7
        self.play(FadeIn(ground(gy, depth=4.1)), run_time=0.4)
        reel_ = VGroup(Circle(radius=0.9, stroke_color=POLE_D, stroke_width=8),
                       *[Circle(radius=0.3 + k * 0.12, stroke_color=ORANGE if False else "#E87A3B", stroke_width=6) for k in range(5)])
        reel_.move_to([-3.4, gy + 0.95, 0])
        h_t = chip("HDPE", INK).move_to([0.8, 3.3, 0])
        self.play(FadeIn(reel_), FadeIn(h_t), run_time=0.5)
        path = VMobject(stroke_color="#E87A3B", stroke_width=12)
        path.set_points_smoothly([[-2.6, gy + 0.3, 0], [-1.8, gy - 0.9, 0], [0, gy - 1.8, 0], [1.8, gy - 0.9, 0], [3.0, gy + 0.1, 0]])
        self.play(Create(path), Rotate(reel_, -2 * PI, about_point=reel_.get_center()), run_time=2.0)
        self.caption("HDPE comes on reels in long lengths that bend. It is the pipe behind drills, ploughs and micro-trenchers.")
        self.play(FadeOut(path), FadeOut(reel_), run_time=0.4)
        R = 1.0
        s11 = VGroup(Annulus(inner_radius=R - R * 2 / 11, outer_radius=R, fill_color="#E87A3B", fill_opacity=1, stroke_width=0),
                     T("SDR 11", 34, INK, weight=BOLD).shift(DOWN * 1.4)).move_to([-1.8, gy - 1.35, 0])
        s17 = VGroup(Annulus(inner_radius=R - R * 2 / 17, outer_radius=R, fill_color="#E87A3B", fill_opacity=1, stroke_width=0),
                     T("SDR 17", 34, INK, weight=BOLD).shift(DOWN * 1.4)).move_to([1.8, gy - 1.35, 0])
        self.play(FadeIn(s11), FadeIn(s17), run_time=0.5)
        self.caption("SDR = outside diameter ÷ wall thickness. A lower SDR means a thicker, stronger wall.")

        # innerduct
        self.wipe()
        c = np.array([0, 1.4, 0])
        big = Annulus(inner_radius=2.0, outer_radius=2.25, fill_color=DUCT, fill_opacity=1, stroke_width=0).move_to(c)
        bigin = Circle(radius=2.0, fill_color="#FBF8F2", fill_opacity=1, stroke_width=0).move_to(c)
        cols = [ACC, BLUE, GREEN]
        inn = VGroup(*[Annulus(inner_radius=0.52, outer_radius=0.625, fill_color=cols[k], fill_opacity=1, stroke_width=0)
                       .move_to(c + 0.95 * np.array([np.cos(PI / 2 + k * 2 * PI / 3), np.sin(PI / 2 + k * 2 * PI / 3), 0])) for k in range(3)])
        i_t = chip("Innerduct", INK).move_to([2.7, 3.4, 0])
        self.play(FadeIn(bigin), FadeIn(big), FadeIn(i_t), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(i, scale=0.6) for i in inn], lag_ratio=0.3), run_time=0.8)
        self.caption("Three 1.25 inch innerducts in a 4 inch duct give you three separate pathways.")
        cab1 = Dot(inn[0].get_center(), radius=0.25, color=INK)
        cab2 = Dot(inn[1].get_center(), radius=0.25, color=INK)
        self.play(FadeIn(cab1, scale=0.5), run_time=0.4)
        self.play(FadeIn(cab2, scale=0.5), run_time=0.4)
        self.caption("A new cable goes in its own innerduct and never rubs against the old one.")

        # India
        self.wipe()
        def duct(od, idd, x, lbl):
            k = 2.6 / 50
            ring = Annulus(inner_radius=idd * k / 2, outer_radius=od * k / 2, fill_color="#E87A3B", fill_opacity=1, stroke_width=0)
            lube = Annulus(inner_radius=idd * k / 2 - 0.07, outer_radius=idd * k / 2, fill_color="#5A3A22", fill_opacity=1, stroke_width=0)
            t = T(lbl, 40, INK, weight=BOLD).next_to(ring, DOWN, buff=0.3)
            return VGroup(ring, lube, t).move_to([x, 1.6, 0])
        d1, d2 = duct(40, 33, -2.0, "40/33 mm"), duct(50, 42, 2.0, "50/42 mm")
        self.play(FadeIn(d1), FadeIn(d2), run_time=0.6)
        self.caption("India's standard: permanently lubricated HDPE. Sizes read outside/inside. Most cable is blown in, not pulled.")

        self.wipe()
        tbl = table([["Situation", "Pipe"], ["Trenching straight", "Rigid PVC"], ["Drilling or ploughing", "HDPE"],
                     ["Big pipe, one cable", "Innerduct"], ["Bridges, impact zones", "Steel"]],
                    [-3.8, 1.5], y0=3.0, dy=1.0, size=34)
        self.caption("Quick pick:", hold=0.3)
        self.rows(tbl, hold=1.8)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["The rule", "Pick the pipe for how it goes in the ground.",
                       "The pathway outlives every cable inside it."], dim=dim)
        self.endcard()
