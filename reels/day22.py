from reel import *


class Day22(Reel):
    DAY = 22
    TITLE = "Under the driveway, not through it"
    TOPIC = "Horizontal directional drilling (HDD)"
    HOOK = "An hour later, the driveway is untouched."
    HOOK_ACCENT = "untouched."
    SAVE = "Save this for your next bore plan"

    def construct(self):
        self.hook()
        gy = 1.9
        self.play(FadeIn(ground(gy, depth=3.4)), run_time=0.3)
        road = Rectangle(width=3.4, height=0.3, fill_color="#4A4A4A", fill_opacity=1, stroke_width=0).move_to([0.6, gy - 0.15, 0])
        rig = Polygon([-4.4, gy, 0], [-2.9, gy, 0], [-2.9, gy + 0.55, 0], fill_color="#E8B931", fill_opacity=1, stroke_width=0)
        car = truck(0.9).move_to([0.6, 0, 0]).align_to([0, gy, 0], DOWN)
        self.play(FadeIn(road), FadeIn(rig), FadeIn(car), run_time=0.5)
        lr = self.label(rig.get_top(), "drill rig", UP, 0.3, INK, 30)
        self.play(Create(lr), run_time=0.3)
        gas = Circle(radius=0.18, fill_color="#F2C200", fill_opacity=1, stroke_color=INK, stroke_width=2).move_to([0.6, gy - 1.1, 0])
        pot = Rectangle(width=0.5, height=1.25, fill_color=BG, fill_opacity=1, stroke_width=0).move_to([0.6 - 2.0, gy - 0.6, 0])
        gas2 = gas.copy()
        self.play(FadeIn(gas), run_time=0.3)
        lg = self.label(gas.get_right(), "gas main", RIGHT, 0.6, INK, 30)
        self.play(Create(lg), run_time=0.3)
        self.caption("The plan beats the rig: entry, exit, depth profile, and every utility crossing with its depth. Pothole them first.")

        path = VMobject(stroke_color=STEEL, stroke_width=5)
        path.set_points_smoothly([[-3.0, gy, 0], [-1.8, gy - 1.3, 0], [0.6, gy - 2.0, 0], [2.8, gy - 1.3, 0], [3.9, gy, 0]])
        sonde = Dot(path.get_start(), radius=0.12, color=ACC)
        walker = person(1.4, BLUE).move_to([-3.0, gy + 0.0, 0], aligned_edge=DOWN)
        self.add(sonde, walker)
        walker.add_updater(lambda m: m.set_x(sonde.get_x()))
        self.caption("Step 1, pilot bore: a steerable head follows the plan. A sonde reports depth and pitch to a walkover locator above.", hold=0.3)
        self.play(Create(path), MoveAlongPath(sonde, path), run_time=4.0, rate_func=linear)
        walker.clear_updaters()
        self.wait(1.2)

        thick = path.copy().set_stroke("#9C8C74", 14)
        reamer = Dot(path.get_end(), radius=0.2, color=INK)
        self.add(reamer)
        self.caption("Step 2, backream: a bigger tool enlarges the hole on the way back.", hold=0.3)
        self.play(Create(thick.reverse_points()), MoveAlongPath(reamer, path.copy().reverse_points()), run_time=3.0, rate_func=linear)
        self.bring_to_front(gas)
        conduit = path.copy().set_stroke("#E87A3B", 9)
        self.caption("Step 3, pullback: HDPE conduit follows the reamer through a swivel.", hold=0.3)
        self.play(Create(conduit.reverse_points()), run_time=2.4, rate_func=linear)
        self.bring_to_front(gas)
        self.wait(1.0)

        self.wipe()
        self.caption("Three classic failures:", hold=0.3)
        rows = xlist(["A utility strike", "A frac-out: drilling fluid comes up to the surface", "A cross bore through a sewer lateral, found months later"], 38, 26)
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.45)
        self.wait(2.6)

        self.wipe()
        yes = VGroup(T("HDD is the answer", 40, GREEN, weight=BOLD), *[T("• " + s, 36, INK) for s in ["Road and driveway crossings", "Tree lines", "Costly restoration"]]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        no = VGroup(T("Think again", 40, RED, weight=BOLD), *[T("• " + s, 36, INK) for s in ["Loose fill", "Unsuitable rock", "No room for the rig"]]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        VGroup(yes, no).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([0, 0.7, 0])
        self.play(FadeIn(yes, shift=RIGHT * 0.2), run_time=0.5)
        self.wait(1.0)
        self.play(FadeIn(no, shift=RIGHT * 0.2), run_time=0.5)
        self.wait(2.2)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["HDD checklist", "Bore plan with depth profile.", "Pothole every crossing.", "Respect rod and duct bend radius.",
                       "Watch for frac-outs.", "Check for cross bores."], dim=dim)
        self.endcard()
