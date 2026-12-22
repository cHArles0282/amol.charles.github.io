from reel import *
import math


class Day18(Reel):
    DAY = 18
    TITLE = "Why corner poles have wires"
    TOPIC = "Down guys and anchors"
    HOOK = "Without the guy, the pole slowly leans in."
    HOOK_ACCENT = "slowly leans in."
    SAVE = "Save this for your next aerial design"

    def construct(self):
        self.hook()
        gy = -1.0
        g = ground(gy, depth=2.0)
        px, top = -0.6, 3.1
        att = 2.7                      # attachment height (y)
        pole = Rectangle(width=0.34, height=top - gy + 1.2, fill_color=POLE, fill_opacity=1, stroke_width=0)
        pole.move_to([px, (top + gy - 1.2) / 2, 0])
        cable = Line([-4.8, att - 0.25, 0], [px, att, 0], stroke_color=INK, stroke_width=4)
        self.play(FadeIn(g), run_time=0.4)
        self.play(GrowFromEdge(pole, DOWN), run_time=0.6)
        self.play(Create(cable), run_time=0.6)
        self.caption("At a dead-end, the cable pulls one way only.")

        pull = Arrow([px, att, 0], [px - 2.0, att, 0], buff=0, color=RED, stroke_width=10, max_tip_length_to_length_ratio=0.2)
        pull_t = T("cable pull", 32, RED, weight=BOLD).next_to(pull, DOWN, buff=0.12).shift(LEFT * 0.35)
        self.play(GrowArrow(pull), FadeIn(pull_t), run_time=0.5)
        base = np.array([px, gy, 0])
        lean = VGroup(pole, cable, pull, pull_t)
        self.play(Rotate(lean, angle=0.12, about_point=base), run_time=1.6, rate_func=there_and_back_with_pause)
        self.caption("Nothing holds it back, so the pole bends and leans.")
        self.play(Rotate(lean, angle=0.12, about_point=base), run_time=1.6, rate_func=there_and_back_with_pause)

        # down guy and anchor
        self.caption("A down guy carries that pull to an anchor in the ground.")
        h = att - 0.2 - gy
        lead = h
        ax = px + lead
        guy = Line([px, att - 0.2, 0], [ax, gy, 0], stroke_color=STEEL, stroke_width=6)
        rod = Line([ax, gy, 0], [ax + 0.4, gy - 1.0, 0], stroke_color=STEEL, stroke_width=7)
        plate = Ellipse(width=0.7, height=0.22, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to(rod.get_end()).rotate(-0.33)
        self.play(Create(guy), run_time=0.8)
        self.play(Create(rod), FadeIn(plate), run_time=0.5)
        labels = VGroup(self.label(guy.point_from_proportion(0.45), "down guy", RIGHT, 0.6, dy=0.4),
                        self.label(plate.get_center(), "anchor", LEFT, 0.9, dy=0.0))
        self.play(*[Create(l) for l in labels], run_time=0.6)
        self.wait(0.8)

        # forces
        self.play(FadeOut(labels), run_time=0.3)
        self.caption("The guy turns bending into compression. Poles are strong in compression.")
        d = np.array([ax - px, gy - (att - 0.2), 0]); d = d / np.linalg.norm(d)
        gt = Arrow([px, att - 0.2, 0], np.array([px, att - 0.2, 0]) + d * 2.4, buff=0, color=BLUE, stroke_width=10,
                   max_tip_length_to_length_ratio=0.2)
        comp = Arrow([px - 0.45, att - 0.4, 0], [px - 0.45, att - 2.4, 0], buff=0, color=GREEN, stroke_width=10,
                     max_tip_length_to_length_ratio=0.2)
        gt_t = T("guy tension", 32, BLUE, weight=BOLD).next_to(gt.get_end(), RIGHT, buff=0.12)
        comp_t = T("compression", 32, GREEN, weight=BOLD).next_to(comp, LEFT, buff=0.12)
        self.play(GrowArrow(gt), FadeIn(gt_t), run_time=0.5)
        self.play(GrowArrow(comp), FadeIn(comp_t), run_time=0.5)
        self.wait(1.4)
        self.play(FadeOut(VGroup(gt, gt_t, comp, comp_t)), run_time=0.3)

        # lead
        lead_line = DoubleArrow([px, gy - 0.35, 0], [ax, gy - 0.35, 0], buff=0, stroke_width=3, color=INK, tip_length=0.16)
        lead_t = T("lead", 32, INK, weight=BOLD).next_to(lead_line, DOWN, buff=0.08)
        ht_line = DoubleArrow([px - 0.55, gy, 0], [px - 0.55, att - 0.2, 0], buff=0, stroke_width=3, color=INK, tip_length=0.16)
        ht_t = T("height", 32, INK, weight=BOLD).next_to(ht_line, LEFT, buff=0.1)
        self.caption("Lead about equal to attachment height is comfortable.")
        self.play(GrowFromCenter(lead_line), FadeIn(lead_t), GrowFromCenter(ht_line), FadeIn(ht_t), run_time=0.6)
        ratio = lambda L: math.hypot(h, L) / L
        tens = T(f"Guy tension ≈ {ratio(lead):.1f} × cable pull", 40, BLUE, weight=BOLD)
        fit(tens, 7.6).move_to(UP * 4.3 + RIGHT * 0.3)
        tens.move_to([0.4, 3.45, 0])
        self.play(FadeIn(tens), run_time=0.4)
        self.wait(1.4)

        short = lead / 2
        ax2 = px + short
        guy2 = Line([px, att - 0.2, 0], [ax2, gy, 0], stroke_color=STEEL, stroke_width=6)
        rod2 = Line([ax2, gy, 0], [ax2 + 0.4, gy - 1.0, 0], stroke_color=STEEL, stroke_width=7)
        plate2 = plate.copy().move_to(rod2.get_end())
        lead2 = DoubleArrow([px, gy - 0.35, 0], [ax2, gy - 0.35, 0], buff=0, stroke_width=3, color=INK, tip_length=0.16)
        tens2 = T(f"Guy tension ≈ {ratio(short):.1f} × cable pull", 40, RED, weight=BOLD)
        fit(tens2, 7.6).move_to(tens)
        self.caption("Halve the lead and the guy works much harder.")
        self.play(Transform(guy, guy2), Transform(rod, rod2), Transform(plate, plate2), Transform(lead_line, lead2),
                  lead_t.animate.next_to(lead2, DOWN, buff=0.08), Transform(tens, tens2), run_time=1.4)
        self.wait(1.2)

        # three kinds of guy, then anchor types
        self.play(*[FadeOut(m) for m in self.mobjects if m not in self.header and m is not self.cap], run_time=0.5)
        self.caption("Three kinds of guy you will see:", hold=0.8)
        panels = VGroup()
        names = ["Down guy", "Sidewalk guy", "Span guy"]
        for i, nm in enumerate(names):
            x0 = -3.0 + i * 3.0
            gl = Line([x0 - 1.2, -0.2, 0], [x0 + 1.2, -0.2, 0], stroke_color=INK, stroke_width=3)
            p1 = Rectangle(width=0.18, height=3.0, fill_color=POLE, fill_opacity=1, stroke_width=0).move_to([x0 - 0.6, 1.3, 0])
            parts = VGroup(gl, p1)
            topp = np.array([x0 - 0.6, 2.5, 0])
            if i == 0:
                parts.add(Line(topp, [x0 + 0.9, -0.2, 0], stroke_color=STEEL, stroke_width=4))
            elif i == 1:
                strut_end = np.array([x0 + 0.5, 1.2, 0])
                parts.add(Line([x0 - 0.6, 1.2, 0], strut_end, stroke_color=STEEL, stroke_width=6),
                          Line(topp, strut_end, stroke_color=STEEL, stroke_width=4),
                          Line(strut_end, [x0 + 0.5, -0.2, 0], stroke_color=STEEL, stroke_width=4))
            else:
                p2 = Rectangle(width=0.18, height=3.0, fill_color=POLE, fill_opacity=1, stroke_width=0).move_to([x0 + 0.9, 1.3, 0])
                parts.add(p2, Line(topp, [x0 + 0.9, 2.2, 0], stroke_color=STEEL, stroke_width=4))
            lbl = T(nm, 32, INK, weight=BOLD).move_to([x0, -0.65, 0])
            panels.add(VGroup(parts, lbl))
        for pnl in panels:
            self.play(FadeIn(pnl, shift=UP * 0.2), run_time=0.5)
        self.caption("Down guy: straight to an anchor. Sidewalk guy: a strut over the footpath. Span guy: to another pole.")
        self.play(FadeOut(panels), run_time=0.4)

        rows = [("Screw or helix", "Most soils"), ("Expanding", "Firm soils"), ("Plate", "Soft or sandy soils"), ("Rock", "Rock")]
        head = VGroup(T("Anchor", 34, MUTED, weight=BOLD), T("Soil", 34, MUTED, weight=BOLD))
        table = VGroup()
        for j, (a, b) in enumerate([("Anchor", "Soil")] + rows):
            ta = T(a, 36, MUTED if j == 0 else INK, weight=BOLD)
            tb = T(b, 36, MUTED if j == 0 else INK)
            ta.move_to([-1.6, 3.0 - j * 0.95, 0]).align_to([-3.7, 0, 0], LEFT)
            tb.move_to([1.2, 3.0 - j * 0.95, 0]).align_to([0.25, 0, 0], LEFT)
            line = Line([-3.7, 2.55 - j * 0.95, 0], [3.7, 2.55 - j * 0.95, 0], stroke_color="#E2DACB", stroke_width=2)
            table.add(VGroup(ta, tb, line))
        self.caption("Match the anchor to the soil.", hold=0.4)
        for rw in table:
            self.play(FadeIn(rw, shift=RIGHT * 0.2), run_time=0.4)
        self.wait(1.5)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Guy checklist", "Guy every corner and dead-end.", "Match the anchor to the soil.",
                       "Lead close to attachment height."], dim=dim)
        self.endcard()
