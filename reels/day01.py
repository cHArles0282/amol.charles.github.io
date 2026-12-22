from reel import *


class Day01(Reel):
    DAY = 1
    TITLE = "Not every sidewalk lid is equal"
    TOPIC = "Handhole materials and load tiers"
    HOOK = "Pick the wrong handhole and a truck cracks it."
    HOOK_ACCENT = "a truck cracks it."
    SAVE = "Save this for your next underground design"

    def construct(self):
        self.hook()
        gy = 1.9
        g = ground(gy, depth=5.0)
        self.play(FadeIn(g), run_time=0.5)
        self.caption("A handhole is a buried box where fiber cables meet.")

        outer = Rectangle(width=5.0, height=3.6, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3)
        outer.move_to([0, gy - 1.8, 0])
        inner = Rectangle(width=4.4, height=3.2, fill_color="#EDE7DC", fill_opacity=1, stroke_width=0)
        inner.move_to(outer).shift(UP * 0.2)
        lid = Rectangle(width=5.3, height=0.28, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([0, gy + 0.04, 0])
        self.play(GrowFromEdge(outer, UP), FadeIn(inner), run_time=0.7)
        self.play(FadeIn(lid, shift=DOWN * 0.3), run_time=0.4)
        lid_lbl = self.label(lid.get_left() + RIGHT * 0.4, "lid", UP, 0.9)
        self.play(Create(lid_lbl), run_time=0.4)

        dy = gy - 2.75
        dl = Line([-4.8, dy, 0], [-2.2, dy, 0], stroke_color=DUCT, stroke_width=24)
        dr = Line([2.2, dy, 0], [4.8, dy, 0], stroke_color=DUCT, stroke_width=24)
        self.caption("Inside: a splice closure, slack loops and pull points.")
        self.play(Create(dl), Create(dr), run_time=0.6)
        cl = Line([-4.8, dy, 0], [-1.05, dy, 0], stroke_color=ACC, stroke_width=7)
        cr = Line([1.05, dy, 0], [4.8, dy, 0], stroke_color=ACC, stroke_width=7)
        closure = RoundedRectangle(corner_radius=0.15, width=2.1, height=0.6, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([0, dy, 0])
        loop = Ellipse(width=3.2, height=1.2, stroke_color=ACC, stroke_width=7).move_to([0, dy + 1.4, 0])
        self.play(Create(cl), Create(cr), run_time=0.7)
        self.play(FadeIn(closure, scale=0.8), Create(loop), run_time=0.7)
        labels = VGroup(
            self.label(closure.get_top(), "splice closure", UP, 0.3).shift(LEFT * 0),
            self.label(loop.get_top(), "slack loop", UP, 0.35),
            self.label([-3.4, dy - 0.15, 0], "duct", DOWN, 0.5),
        )
        labels[0].become(self.label(closure.get_right() + LEFT * 0.1, "closure", DOWN + RIGHT * 0.3, 0.5))
        for l in labels:
            self.play(Create(l), run_time=0.45)
        self.wait(1.2)
        self.play(FadeOut(labels), FadeOut(lid_lbl), run_time=0.4)

        mats = [("Polymer concrete", "Sidewalks", "#B7B0A4"), ("Fiberglass", "Corrosive soil", "#7FA6A0"),
                ("HDPE", "Lawns only", "#3F4A55"), ("Precast concrete", "Under roadways", CONC_D)]
        tag = None
        for name, where, col in mats:
            t = VGroup(T(name, 40, INK, weight=BOLD), T(where, 32, MUTED)).arrange(DOWN, buff=0.1)
            box = RoundedRectangle(corner_radius=0.15, width=max(4.2, t.width + 0.6), height=t.height + 0.4,
                                   fill_color="#FFFFFF", fill_opacity=1, stroke_color=col, stroke_width=5)
            new = VGroup(box, t.move_to(box)).move_to([0, 3.05, 0])
            if tag is None:
                self.caption("Four materials you will meet:", hold=0.6)
                self.play(FadeIn(new), outer.animate.set_fill(col), run_time=0.5)
            else:
                self.play(FadeTransform(tag, new), outer.animate.set_fill(col), run_time=0.5)
            tag = new
            self.wait(1.2)
        self.play(FadeOut(tag), outer.animate.set_fill(CONC), run_time=0.4)
        self.caption("Every lid has a load tier (ANSI/SCTE 77).")
        tiers = [("Tier 5  ·  5,000 lb", "Lawns, foot traffic", 0.5),
                 ("Tier 8  ·  8,000 lb", "Sidewalks", 0.75),
                 ("Tier 15  ·  15,000 lb", "Occasional vehicles", 1.05),
                 ("Tier 22  ·  22,500 lb", "Driveways, parking", 1.4)]
        arrow = None
        for head, where, w in tiers:
            a = Arrow([0, 4.0, 0], [0, gy + 0.2, 0], buff=0, stroke_width=8 + 16 * w, color=ACC,
                      max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=60)
            if arrow is None:
                self.play(GrowArrow(a), run_time=0.5)
            else:
                self.play(Transform(arrow, a), run_time=0.4)
                a = arrow
            arrow = a
            self.caption(head, sub=where, run_time=0.4)
            self.wait(0.5)

        self.play(FadeOut(arrow), run_time=0.3)
        self.caption("In a road lane, use precast concrete with an H-20 frame and cover.")
        lid2 = Rectangle(width=5.3, height=0.42, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(lid)
        h20 = T("H-20", 32, "#FFFFFF", weight=BOLD).move_to(lid2)
        self.play(Transform(lid, lid2), FadeIn(h20), outer.animate.set_fill(CONC_D), run_time=0.6)
        tr = truck(1.9)
        tr.move_to([-7.5, 0, 0]).align_to([0, gy + 0.25, 0], DOWN)
        self.add(tr)
        self.play(tr.animate.shift(RIGHT * 15), run_time=3.0, rate_func=linear)
        self.remove(tr)
        self.caption("Same box, other names: India often builds RCC or brick chambers. Australia calls it a pit.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["The rule", "Match the tier to the heaviest vehicle that could drive over it.",
                       "Road lane? H-20 precast."], dim=dim)
        self.endcard()
