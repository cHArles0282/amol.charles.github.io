from reel import *


class Day15(Reel):
    DAY = 15
    TITLE = "No room left on the pole"
    TOPIC = "Make-ready engineering"
    HOOK = "Before new fiber goes up, something has to move."
    HOOK_ACCENT = "something has to move."
    SAVE = "Save this for your next aerial design"

    def construct(self):
        self.hook()
        k = 0.05                     # units per inch
        px = -1.9
        yp = 3.4                     # lowest power conductor
        ya = yp - 40 * k
        yb = ya - 14 * k
        ylow = yb - 10 * k
        p = Rectangle(width=0.4, height=5.2, fill_color=POLE, fill_opacity=1, stroke_width=0).move_to([px, 1.1, 0])
        self.play(FadeIn(p), run_time=0.4)
        power = Line([px, yp, 0], [px + 2.6, yp, 0], stroke_color="#C8602A", stroke_width=6)
        a = Line([px, ya, 0], [px + 2.6, ya, 0], stroke_color=INK, stroke_width=6)
        b = Line([px, yb, 0], [px + 2.6, yb, 0], stroke_color=BLUE, stroke_width=6)
        low = DashedLine([px - 0.6, ylow, 0], [px + 2.6, ylow, 0], stroke_color=RED, stroke_width=4)
        self.play(Create(power), Create(a), Create(b), run_time=0.6)
        tp = T("lowest power", 30, "#C8602A", weight=BOLD).next_to(power, RIGHT, buff=0.15)
        ta = T("comms A", 30, INK, weight=BOLD).next_to(a, RIGHT, buff=0.15)
        tb = T("comms B", 30, BLUE, weight=BOLD).next_to(b, RIGHT, buff=0.15)
        self.play(FadeIn(tp), FadeIn(ta), FadeIn(tb), run_time=0.4)
        d1 = dim_v(px - 0.45, yp, ya, "40 in", LEFT, INK, 28)
        d2 = dim_v(px - 0.45, ya, yb, "14 in", LEFT, INK, 28)
        self.play(Create(d1), Create(d2), run_time=0.5)
        self.caption("NESC slots: 40 inches below the lowest power conductor, then 12 inches between comms cables.")
        self.play(Create(low), run_time=0.4)
        tl = T("minimum height", 28, RED, weight=BOLD).next_to(low, RIGHT, buff=0.15)
        self.play(FadeIn(tl), run_time=0.3)
        self.caption("The new cable needs 12 inches below cable B. That lands below the lowest allowed height.")
        ghost = DashedLine([px, yb - 12 * k, 0], [px + 2.6, yb - 12 * k, 0], stroke_color=ACC, stroke_width=6)
        self.play(Create(ghost), run_time=0.5)
        self.play(Wiggle(ghost), run_time=0.6)
        self.caption("No room. Unless something moves.", hold=1.2)

        # simple make-ready
        self.play(FadeOut(ghost), FadeOut(d2), run_time=0.3)
        nb = yb + 2 * k
        self.play(b.animate.shift(UP * 2 * k), tb.animate.shift(UP * 2 * k), run_time=0.8)
        d2n = dim_v(px - 0.45, ya, nb, "12 in", LEFT, GREEN, 28)
        newc = Line([px, nb - 12 * k, 0], [px + 2.6, nb - 12 * k, 0], stroke_color=ACC, stroke_width=6)
        tn = T("new fiber", 30, ACC, weight=BOLD).next_to(newc, RIGHT, buff=0.15)
        self.play(Create(d2n), run_time=0.4)
        self.play(Create(newc), FadeIn(tn), FadeOut(tl), run_time=0.6)
        self.caption("Simple make-ready: raise cable B by 2 inches. Now the new fiber fits, 12 inches below it.")
        self.caption("Simple means moving comms cables on the same pole, with no splicing or cutting.")

        # complex
        self.wipe()
        gy = -1.3
        self.play(FadeIn(ground(gy, depth=0.5)), run_time=0.3)
        old = pole(-0.6, gy, 2.4, w=0.36)
        new = pole(0.4, gy, 3.6, w=0.42, color=POLE_D)
        self.play(FadeIn(old), run_time=0.3)
        self.play(GrowFromEdge(new, DOWN), run_time=0.7)
        lo = self.label(old.get_left() + UP * 1.0, "old pole", LEFT, 0.6, INK, 32)
        ln = self.label(new.get_right() + UP * 1.6, "taller new pole", RIGHT, 0.6, INK, 32)
        self.play(Create(lo), Create(ln), run_time=0.4)
        self.caption("Complex make-ready: moving power equipment, splicing a moved cable, or replacing the pole.")
        self.caption("Until everyone moves over, two poles stand side by side. That is called double wood.")

        self.wipe()
        self.caption("Order of work matters:", hold=0.3)
        self.flow(["Power moves first", "Then each comms attacher, top down", "Nobody moves into occupied space"], dy=1.3, size=40)
        self.caption("Who pays? The new attacher, almost everywhere. In the US, the FCC sets time limits for each stage.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["A make-ready design shows", "Pole profile with measured heights.", "Every move, with new heights.",
                       "Guying, bonding and pole changes.", "Cost by attacher."], dim=dim)
        self.endcard()
