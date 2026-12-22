from reel import *


def mower():
    body = RoundedRectangle(corner_radius=0.1, width=1.1, height=0.45, fill_color=GREEN, fill_opacity=1, stroke_width=0)
    wheels = VGroup(*[Circle(radius=0.15, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(body.get_bottom() + RIGHT * x) for x in (-0.35, 0.35)])
    handle = Line(body.get_left() + UP * 0.15, body.get_left() + LEFT * 0.7 + UP * 1.0, stroke_color=INK, stroke_width=5)
    return VGroup(body, wheels, handle)


class Day06(Reel):
    DAY = 6
    TITLE = "Knee-high post or fridge box?"
    TOPIC = "Fiber pedestals and cabinets"
    HOOK = "Most day-to-day fiber work happens above ground."
    HOOK_ACCENT = "above ground."
    SAVE = "Save this for your next FTTH layout"

    def construct(self):
        self.hook()
        gy = -0.6
        self.play(FadeIn(ground(gy, depth=1.8)), run_time=0.4)
        ped = RoundedRectangle(corner_radius=0.12, width=0.8, height=1.1, fill_color="#5E7F5E", fill_opacity=1, stroke_width=0).move_to([-2.4, gy + 0.55, 0])
        cab = RoundedRectangle(corner_radius=0.08, width=1.9, height=2.7, fill_color="#8C949C", fill_opacity=1, stroke_width=0).move_to([2.2, gy + 1.35 + 0.25, 0])
        plinth = Rectangle(width=2.3, height=0.25, fill_color=CONC_D, fill_opacity=1, stroke_width=0).move_to([2.2, gy + 0.125, 0])
        man = person(3.0, MUTED).move_to([-0.2, gy, 0], aligned_edge=DOWN)
        self.play(FadeIn(man), run_time=0.3)
        self.play(GrowFromEdge(ped, DOWN), run_time=0.5)
        lp = self.label(ped.get_top(), "pedestal", UP, 0.8, size=32)
        self.play(Create(lp), run_time=0.4)
        self.caption("Pedestal: a small, cheap enclosure for a splice closure, a terminal or drop slack.")
        self.play(FadeIn(plinth), GrowFromEdge(cab, DOWN), run_time=0.6)
        lc = self.label(cab.get_top(), "cabinet", UP, 0.5, size=32)
        self.play(Create(lc), run_time=0.4)
        self.caption("Cabinet: fridge-sized, and it holds the hub of the network.")

        # mower
        mw = mower().move_to([-5.6, gy + 0.3, 0], aligned_edge=DOWN).align_to([0, gy, 0], DOWN)
        self.add(mw)
        self.caption("A pedestal's enemies: mowers, trimmers, snow ploughs and reversing cars.", hold=0.2)
        self.play(mw.animate.next_to(ped, LEFT, buff=0.02).align_to([0, gy, 0], DOWN), run_time=1.6, rate_func=rush_into)
        self.play(Wiggle(ped, scale_value=1.05, rotation_angle=0.06), run_time=0.6)
        self.play(FadeOut(mw), run_time=0.3)
        self.caption("Place pedestals at property lines, clear of driveways and car doors.")

        # inside the cabinet
        self.wipe()
        self.caption("In a PON, the cabinet holds the fiber distribution hub.", hold=1.0)
        feeder = boxed("Feeder fibers", 4.6, 36, sub="from the central office").move_to([0, 2.95, 0])
        split = Polygon([-0.9, 0.45, 0], [-0.9, -0.45, 0], [0.9, -0.9, 0], [0.9, 0.9, 0], fill_color=ACC, fill_opacity=1, stroke_width=0).move_to([-0.8, 1.05, 0])
        st = T("1:32 splitter", 36, INK, weight=BOLD).next_to(split, RIGHT, buff=0.35)
        outs = VGroup(*[Line(split.get_right() + UP * (0.8 - k * 0.23), split.get_right() + RIGHT * 0.0 + UP * (0.8 - k * 0.23), stroke_width=0) for k in range(8)])
        panel = boxed("Patch panel", 4.6, 36, sub="one port per home").move_to([0, -0.9, 0])
        a1 = Arrow(feeder.get_bottom(), split.get_top() + RIGHT * 0.8, buff=0.1, color=MUTED, stroke_width=5)
        a2 = Arrow(split.get_bottom() + RIGHT * 0.8, panel.get_top(), buff=0.1, color=MUTED, stroke_width=5)
        self.play(FadeIn(feeder), run_time=0.4)
        self.play(GrowArrow(a1), FadeIn(split), FadeIn(st), run_time=0.6)
        self.caption("One feeder fiber is split 32 ways, one share for each home.")
        self.play(GrowArrow(a2), FadeIn(panel), run_time=0.6)
        self.caption("Patch panels connect each split to the fiber going out to the street.")

        # every cabinet needs
        self.wipe()
        gy2 = -0.9
        self.play(FadeIn(ground(gy2, depth=1.6)), run_time=0.3)
        plinth2 = Rectangle(width=3.4, height=0.5, fill_color=CONC_D, fill_opacity=1, stroke_width=0).move_to([-1.5, gy2 + 0.25, 0])
        cab2 = RoundedRectangle(corner_radius=0.1, width=2.8, height=3.6, fill_color="#8C949C", fill_opacity=1, stroke_width=0).move_to([-1.5, gy2 + 0.5 + 1.8, 0])
        vents = VGroup(*[Line([-2.3, cab2.get_top()[1] - 0.35 - k * 0.15, 0], [-0.7, cab2.get_top()[1] - 0.35 - k * 0.15, 0], stroke_color=INK, stroke_width=3) for k in range(3)])
        lock = Circle(radius=0.13, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(cab2.get_right() + LEFT * 0.35)
        rod = Line([-0.5, gy2, 0], [-0.5, gy2 - 1.3, 0], stroke_color="#B87333", stroke_width=7)
        self.play(FadeIn(plinth2), FadeIn(cab2), run_time=0.5)
        self.play(FadeIn(vents), FadeIn(lock), Create(rod), run_time=0.5)
        labs = VGroup(self.label(vents.get_right(), "vents", RIGHT, 0.9, size=32),
                      self.label(lock.get_center(), "lock", RIGHT, 0.9, size=32),
                      self.label(plinth2.get_right(), "raised plinth", RIGHT, 0.6, size=32),
                      self.label(rod.get_end(), "ground rod", RIGHT, 0.6, size=32))
        for l in labs:
            self.play(Create(l), run_time=0.4)
        self.caption("Every cabinet needs a ground rod, a lock, ventilation that keeps water out, and a raised plinth.")
        self.caption("India uses pole or wall-mounted FAT boxes. Australia puts hubs in footpath cabinets.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Placement rules", "A technician can park nearby.", "The door opens away from traffic.",
                       "Clear of mowers and driveways.", "Above flood and snow lines."], dim=dim)
        self.endcard()
