from reel import *


class Day02(Reel):
    DAY = 2
    TITLE = "Handhole, manhole or vault?"
    TOPIC = "Three very different structures"
    HOOK = "The name decides the cost and the safety rules."
    HOOK_ACCENT = "the cost and the safety rules."
    SAVE = "Save this before your next route design"

    def construct(self):
        self.hook()
        gy = 1.6
        self.play(FadeIn(ground(gy, depth=4.2)), run_time=0.4)

        # handhole
        hx = -2.9
        hh = Rectangle(width=1.6, height=1.0, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3).move_to([hx, gy - 0.5, 0])
        hh_in = Rectangle(width=1.3, height=0.8, fill_color="#EDE7DC", fill_opacity=1, stroke_width=0).move_to(hh).shift(UP * 0.1)
        tech = person(1.5).move_to([hx + 1.15, gy, 0], aligned_edge=DOWN)
        self.play(GrowFromEdge(hh, UP), FadeIn(hh_in), run_time=0.5)
        self.play(FadeIn(tech, shift=DOWN * 0.2), run_time=0.4)
        hh_t = chip("Handhole", INK).move_to([hx, 3.3, 0])
        hh_d = self.label(hh.get_bottom(), "up to 36 in deep", DOWN, 0.45, size=30)
        self.play(FadeIn(hh_t), Create(hh_d), run_time=0.5)
        self.caption("Handhole: a shallow box, up to about 36 inches deep. Work from above. Nobody enters.")

        # manhole
        mx = 0.25
        mh = Rectangle(width=2.0, height=3.0, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3).move_to([mx, gy - 1.5, 0])
        mh_in = Rectangle(width=1.7, height=2.75, fill_color="#EDE7DC", fill_opacity=1, stroke_width=0).move_to(mh).shift(UP * 0.12)
        ladder = VGroup(Line([mx - 0.65, gy, 0], [mx - 0.65, gy - 2.8, 0], stroke_color=STEEL, stroke_width=4),
                        Line([mx - 0.35, gy, 0], [mx - 0.35, gy - 2.8, 0], stroke_color=STEEL, stroke_width=4),
                        *[Line([mx - 0.65, gy - 0.3 - k * 0.35, 0], [mx - 0.35, gy - 0.3 - k * 0.35, 0], stroke_color=STEEL, stroke_width=3) for k in range(7)])
        worker = person(1.6, BLUE).move_to([mx + 0.35, gy - 2.85, 0], aligned_edge=DOWN)
        bank = VGroup(*[Circle(radius=0.11, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=2).move_to([mx + 1.2 + c * 0.28, gy - 1.9 - r * 0.28, 0])
                        for r in range(3) for c in range(2)])
        self.play(GrowFromEdge(mh, UP), FadeIn(mh_in), run_time=0.6)
        self.play(Create(ladder), FadeIn(worker), FadeIn(bank), run_time=0.7)
        mh_t = chip("Manhole", INK).move_to([mx, 3.3, 0])
        self.play(FadeIn(mh_t), run_time=0.3)
        self.caption("Manhole: an underground room with a ladder, where duct banks meet. A person goes in.")
        self.play(Indicate(worker, color=RED), run_time=0.8)
        self.caption("In the US, a manhole is an OSHA permit-required confined space.")

        # the real cost
        self.wipe()
        self.caption("Before anyone climbs down:", hold=0.5)
        self.flow(["Test the air for gas", "Force fresh air in", "Attendant at the surface", "Rescue plan ready"], y0=3.2, dy=1.25, size=40)
        self.caption("That is the real cost of a manhole: time, people and equipment on every visit.")

        # vault
        self.wipe()
        gy2 = 2.2
        self.play(FadeIn(ground(gy2, depth=4.6)), run_time=0.4)
        v = Rectangle(width=6.2, height=3.4, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3).move_to([0, gy2 - 1.7, 0])
        v_in = Rectangle(width=5.8, height=3.1, fill_color="#EDE7DC", fill_opacity=1, stroke_width=0).move_to(v).shift(UP * 0.1)
        hatch = Rectangle(width=1.6, height=0.18, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([-1.6, gy2 + 0.02, 0])
        rack = VGroup(*[RoundedRectangle(corner_radius=0.05, width=1.3, height=0.42, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([1.3, gy2 - 0.8 - k * 0.55, 0]) for k in range(4)])
        ducts = VGroup(*[Circle(radius=0.14, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=2).move_to([-3.25, gy2 - 2.0 - k * 0.38, 0]) for k in range(3)])
        self.play(GrowFromEdge(v, UP), FadeIn(v_in), FadeIn(hatch), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(r) for r in rack], lag_ratio=0.2), FadeIn(ducts), run_time=0.8)
        labels = VGroup(self.label(hatch.get_top(), "access hatch", UP, 0.6),
                        self.label(rack.get_right(), "splitters", RIGHT, 0.35, size=32),
                        self.label(ducts[0].get_center(), "ducts", UP + RIGHT * 0.001, 0.0))
        labels[2] = self.label(ducts[1].get_right(), "duct entry", RIGHT, 0.8, size=32)
        v_t = chip("Vault", INK).move_to([1.8, 3.4, 0])
        self.play(FadeIn(v_t), *[Create(l) for l in labels], run_time=0.6)
        self.caption("Vault: a larger chamber for equipment such as splitters, or for building entrances.")
        self.caption("Common where above-ground cabinets are not allowed. India says chamber, Australia says pit.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Use the smallest that works", "Handholes everywhere by default.", "Manholes where duct banks meet.",
                       "Vaults only for underground equipment."], dim=dim)
        self.endcard()
