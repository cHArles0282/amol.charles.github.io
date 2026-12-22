from reel import *


class Day21(Reel):
    DAY = 21
    TITLE = "Is open trenching outdated?"
    TOPIC = "When dig-and-lay still makes sense"
    HOOK = "Newer methods were built to replace it. It's still here."
    HOOK_ACCENT = "It's still here."
    SAVE = "Save this for your next construction plan"

    def construct(self):
        self.hook()
        gy = 1.9
        earth = ground(gy, depth=3.4)
        top = Rectangle(width=9.4, height=0.35, fill_color="#7A5C3E", fill_opacity=1, stroke_width=0).move_to([0, gy - 0.175, 0])
        grass = Line([-4.7, gy, 0], [4.7, gy, 0], stroke_color=GREEN, stroke_width=8)
        self.play(FadeIn(earth), FadeIn(top), Create(grass), run_time=0.5)
        self.caption("Step 1: locate, mark and pothole existing utilities before anyone digs.", hold=2.0)
        w, d = 1.6, 3.0
        hole = Rectangle(width=w, height=d, fill_color=BG, fill_opacity=1, stroke_width=0).move_to([0, gy - d / 2, 0])
        topsoil = Polygon([-3.9, gy, 0], [-2.1, gy, 0], [-3.0, gy + 0.6, 0], fill_color="#7A5C3E", fill_opacity=1, stroke_width=0)
        spoil = Polygon([2.1, gy, 0], [4.1, gy, 0], [3.1, gy + 0.9, 0], fill_color=EARTH_D, fill_opacity=1, stroke_width=0)
        self.play(FadeIn(hole), FadeIn(topsoil, shift=LEFT * 0.4), FadeIn(spoil, shift=RIGHT * 0.4), run_time=0.9)
        lab = VGroup(self.label(topsoil.get_top(), "topsoil", UP, 0.3, INK, 30), self.label(spoil.get_top(), "spoil", UP, 0.3, INK, 30))
        self.play(*[Create(l) for l in lab], run_time=0.3)
        self.caption("Dig to depth. Keep topsoil apart from the rest, so it goes back on top.")
        bed = Rectangle(width=w, height=0.4, fill_color="#E9D9A6", fill_opacity=1, stroke_width=0).move_to([0, gy - d + 0.2, 0])
        self.play(FadeIn(bed, shift=DOWN * 0.2), run_time=0.4)
        ducts = VGroup(*[Circle(radius=0.22, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([x, gy - d + 0.62, 0]) for x in (-0.45, 0, 0.45)])
        self.play(LaggedStart(*[FadeIn(dd, shift=DOWN * 0.3) for dd in ducts], lag_ratio=0.2), run_time=0.6)
        lb = VGroup(self.label(bed.get_right(), "bedding sand", RIGHT, 0.8, INK, 30), self.label(ducts[2].get_right(), "ducts", RIGHT, 0.9, INK, 30))
        self.play(*[Create(l) for l in lb], run_time=0.4)
        self.caption("Lay bedding, then the ducts on top of it.")
        lifts = VGroup(*[Rectangle(width=w, height=0.55, fill_color=EARTH if i % 2 else "#CDBB9B", fill_opacity=1, stroke_width=0)
                         .move_to([0, gy - d + 1.12 + i * 0.55, 0]) for i in range(4)])
        tape = DashedLine([-w / 2, gy - d + 1.95, 0], [w / 2, gy - d + 1.95, 0], stroke_color=ACC, stroke_width=8, dash_length=0.15)
        for i, l in enumerate(lifts):
            self.play(FadeIn(l, shift=DOWN * 0.2), run_time=0.35)
            if i == 1:
                self.add(tape)
        self.bring_to_front(tape)
        lt = self.label(tape.get_left(), "warning tape", LEFT, 0.8, ACC, 30)
        self.play(Create(lt), FadeOut(spoil), run_time=0.4)
        self.caption("Backfill in compacted lifts, with warning tape above the ducts.")
        cap_ = Rectangle(width=w, height=0.35, fill_color="#7A5C3E", fill_opacity=1, stroke_width=0).move_to([0, gy - 0.175, 0])
        self.play(FadeOut(topsoil), FadeIn(cap_, shift=DOWN * 0.2), run_time=0.5)
        self.caption("Restore the surface and record the as-built. Every step was visible, so inspection is easy.")

        self.wipe()
        wins = VGroup(T("Where it wins", 38, GREEN, weight=BOLD), *[T("• " + s, 34, INK) for s in ["Multi-duct banks", "Greenfield sites", "Crowded, unknown corridors"]]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        hurts = VGroup(T("Where it hurts", 38, RED, weight=BOLD), *[T("• " + s, 34, INK) for s in ["Asphalt and concrete patches", "Blocked driveways", "Tree root zones"]]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        VGroup(wins, hurts).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, 1.0, 0])
        self.play(FadeIn(wins, shift=RIGHT * 0.2), run_time=0.5)
        self.wait(1.2)
        self.play(FadeIn(hurts, shift=RIGHT * 0.2), run_time=0.5)
        self.caption("It is about the surface, not the distance. Soft and roomy? Trench. Hard or busy? Drill.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Open trench in 6 steps", "Locate, mark and pothole.", "Saw-cut hard surfaces.", "Dig, keep topsoil apart.",
                       "Bedding, then the duct.", "Tape, backfill in lifts.", "Restore and record."], dim=dim)
        self.endcard()
