from reel import *


class Day16(Reel):
    DAY = 16
    TITLE = "One crew, one visit, one pole"
    TOPIC = "One-touch make-ready (OTMR)"
    HOOK = "Three attachers can mean three truck visits."
    HOOK_ACCENT = "three truck visits."
    SAVE = "Save this for your next attachment plan"

    def bar(self, x0, x1, y, col, label):
        r = RoundedRectangle(corner_radius=0.08, width=x1 - x0, height=0.62, fill_color=col, fill_opacity=1, stroke_width=0)
        r.move_to([(x0 + x1) / 2, y, 0])
        t = T(label, 30, "#FFFFFF", weight=BOLD)
        fit(t, max(x1 - x0 - 0.15, 0.3)).move_to(r)
        return VGroup(r, t)

    def construct(self):
        self.hook()
        head1 = T("Traditional", 38, INK, weight=BOLD).move_to([-1.8, 3.45, 0])
        self.play(FadeIn(head1), run_time=0.3)
        rows = [("A moves", -3.8, -2.3, 2.75), ("B moves", -1.7, -0.3, 2.0), ("C moves", 0.3, 1.8, 1.25)]
        self.caption("Traditionally, each existing attacher sends its own crew to move its own cable.", hold=0.4)
        for name, x0, x1, y in rows:
            b = self.bar(x0, x1, y, INK, name)
            self.play(GrowFromEdge(b, LEFT), run_time=0.6)
        inst = self.bar(2.3, 3.9, 0.5, ACC, "Install")
        self.play(GrowFromEdge(inst, LEFT), run_time=0.5)
        self.caption("The new attacher waits for the slowest one, then installs.")

        head2 = T("One-touch make-ready", 38, INK, weight=BOLD).move_to([-0.6, -0.35, 0]).align_to(head1, LEFT)
        ob = self.bar(-3.8, -2.0, -1.1, GREEN, "One crew")
        oi = self.bar(-1.8, -0.2, -1.1, ACC, "Install")
        self.play(FadeIn(head2), run_time=0.3)
        self.play(GrowFromEdge(ob, LEFT), run_time=0.6)
        self.play(GrowFromEdge(oi, LEFT), run_time=0.5)
        saved = Arrow([-0.1, -1.1, 0], [3.9, -1.1, 0], buff=0, color=GREEN, stroke_width=5, max_tip_length_to_length_ratio=0.08)
        st = T("time saved", 30, GREEN, weight=BOLD).next_to(saved, UP, buff=0.08)
        self.play(GrowArrow(saved), FadeIn(st), run_time=0.6)
        self.caption("OTMR: the new attacher hires one owner-approved contractor who does all simple comms-space moves in one visit.")

        self.wipe()
        self.caption("It is built around notice:", hold=0.3)
        self.flow(["Existing attachers hear about the survey", "They get the plan and can object", "One visit does the work", "They can inspect afterwards"], size=40)
        self.wait(1.4)

        self.wipe()
        outs = xlist(["Nothing in the power space", "No pole replacements", "No moves likely to cause an outage"], 42)
        self.caption("What OTMR leaves out:", hold=0.3)
        for o in outs:
            self.play(FadeIn(o, shift=RIGHT * 0.2), run_time=0.45)
        self.wait(2.4)

        self.wipe()
        tbl = table([["", "Old way", "OTMR"], ["Crews", "One per attacher", "One"], ["Visits", "Several", "One"],
                     ["Scope", "All moves", "Simple comms"], ["Pace", "Slowest attacher", "New attacher"]],
                    [-3.8, -1.3, 1.5], y0=3.1, dy=0.9, size=34)
        self.caption("Side by side:", hold=0.3)
        self.rows(tbl, hold=2.0)
        self.caption("Started in Louisville and Nashville in 2016. FCC rules since 2018. Co-op and municipal poles are not covered.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["OTMR in 4 lines", "One approved contractor.", "One visit per pole.", "Simple comms-space work only.",
                       "Notice, inspection, liability."], dim=dim)
        self.endcard()
