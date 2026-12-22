from reel import *


class Day14(Reel):
    DAY = 14
    TITLE = "Six owners, one wooden pole"
    TOPIC = "Pole attachments and joint use"
    HOOK = "The agreement usually sets your schedule."
    HOOK_ACCENT = "sets your schedule."
    SAVE = "Save this for your next attachment application"

    def construct(self):
        self.hook()
        gy = -1.3
        self.play(FadeIn(ground(gy, depth=0.5)), run_time=0.3)
        px = -2.4
        p = pole(px, gy, 3.6, w=0.4)
        self.play(GrowFromEdge(p, DOWN), run_time=0.5)
        items = [(3.3, "Electric utility: owner", "#C8602A", 5), (2.5, "City: streetlight", "#E8B931", 4),
                 (1.5, "Telephone company", INK, 4), (0.95, "Cable TV", BLUE, 4), (0.4, "Fiber provider", GREEN, 4)]
        for y, name, col, w in items:
            ln = Line([px, y, 0], [px + 1.0, y, 0], stroke_color=col, stroke_width=7)
            t = T(name, 32, col, weight=BOLD).next_to(ln, RIGHT, buff=0.2)
            self.play(Create(ln), FadeIn(t, shift=LEFT * 0.2), run_time=0.45)
        newc = DashedLine([px, -0.15, 0], [px + 1.0, -0.15, 0], stroke_color=ACC, stroke_width=7)
        nt = T("You: the new attacher", 32, ACC, weight=BOLD).next_to(newc, RIGHT, buff=0.2)
        self.play(Create(newc), FadeIn(nt), run_time=0.5)
        self.caption("One company owns the pole. Everyone else attaches under an agreement, with rules and annual rent.")

        self.wipe()
        regs = VGroup(boxed("FCC", 6.8, 40, sub="Section 224 gives it authority"), boxed("Many states", 6.8, 40, sub="regulate their own poles"),
                      boxed("Exempt", 6.8, 40, sub="co-op and municipal poles")).arrange(DOWN, buff=0.3).move_to([0, 1.2, 0])
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in regs], lag_ratio=0.3), run_time=0.9)
        self.caption("Who regulates it in the US: the FCC, unless the state certifies its own rules. Co-op and municipal poles are exempt.")

        self.wipe()
        self.caption("The attachment workflow:", hold=0.3)
        self.flow(["Apply for every pole", "Owner surveys each pole", "Make-ready estimate", "Pay, make-ready gets done",
                   "Install at the approved height", "Post-construction inspection"], size=40, chars=34)
        self.caption("You can't skip a step. The owner's queue, not your crew, usually sets the schedule.")

        self.wipe()
        rows = xlist(["Attaching to poles never applied for", "Cables at the wrong height", "Old cable left on the pole, still billed"], 42)
        self.caption("Costly mistakes:", hold=0.3)
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.45)
        self.wait(3.0)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["The rule", "Apply for every pole before you attach.", "Install at the approved height.",
                       "Remove old cable, or keep paying rent."], dim=dim)
        self.endcard()
