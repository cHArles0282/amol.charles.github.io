from reel import *


class Day05(Reel):
    DAY = 5
    TITLE = "Blow fiber in, don't pull it"
    TOPIC = "Microduct and air-blown fiber"
    HOOK = "No winch. No rope. Just compressed air."
    HOOK_ACCENT = "Just compressed air."
    SAVE = "Save this for your next FTTH plan"

    def construct(self):
        self.hook()
        c = np.array([0, 1.4, 0])
        jacket = Circle(radius=2.1, fill_color="#3B3F45", fill_opacity=1, stroke_width=0).move_to(c)
        cols = ["#E4572E", "#2E6DB4", "#2E8B57", "#E8B931", "#8E5BB5", "#7A7A7A", "#F2F2F2"]
        tubes = VGroup()
        for k in range(7):
            pos = c if k == 6 else c + 1.25 * np.array([np.cos(k * PI / 3), np.sin(k * PI / 3), 0])
            tubes.add(VGroup(Circle(radius=0.6, fill_color=cols[k], fill_opacity=1, stroke_width=0).move_to(pos),
                             Circle(radius=0.45, fill_color="#FBF8F2", fill_opacity=1, stroke_width=0).move_to(pos)))
        self.play(FadeIn(jacket), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(t, scale=0.6) for t in tubes], lag_ratio=0.12), run_time=1.0)
        self.caption("A microduct bundle: small colour-coded HDPE tubes, about 5 to 16 mm across, inside one jacket.")
        sizes = VGroup(*[chip(s, INK, 32) for s in ["7/5.5", "10/8", "12/10", "14/10 mm"]]).arrange(RIGHT, buff=0.2)
        fit(sizes, 7.8).move_to([0, -1.25, 0])
        self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in sizes], lag_ratio=0.2), run_time=0.7)
        self.caption("Sizes read outside over inside, in millimetres.")

        # blowing
        self.wipe()
        ty = 1.6
        tube = VGroup(Line([-2.6, ty + 0.3, 0], [4.6, ty + 0.3, 0]), Line([-2.6, ty - 0.3, 0], [4.6, ty - 0.3, 0])).set_stroke(DUCT, 8)
        machine = RoundedRectangle(corner_radius=0.15, width=1.5, height=1.5, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([-3.4, ty, 0])
        wheels = VGroup(Circle(radius=0.32, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([-3.4, ty + 0.38, 0]),
                        Circle(radius=0.32, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([-3.4, ty - 0.38, 0]))
        m_t = T("blowing machine", 30, INK, weight=BOLD).next_to(machine, DOWN, buff=0.15).align_to(machine, LEFT)
        comp = T("air in", 30, BLUE, weight=BOLD).next_to(machine, UP, buff=0.15)
        self.play(FadeIn(machine), FadeIn(wheels), Create(tube), FadeIn(m_t), FadeIn(comp), run_time=0.6)
        cable = Line([-3.4, ty, 0], [-3.39, ty, 0], stroke_color=ACC, stroke_width=7)
        self.add(cable)
        dots = VGroup(*[Dot([-2.4 + k * 0.55, ty + (0.12 if k % 2 else -0.12), 0], radius=0.05, color=BLUE) for k in range(13)])
        self.add(dots)
        self.caption("Drive wheels push the cable. Air rushing past drags it forward along its whole length.", hold=0.2)
        def flow(m, dt):
            for d in m:
                d.shift(RIGHT * dt * 3.0)
                if d.get_x() > 4.5:
                    d.set_x(-2.4)
        dots.add_updater(flow)
        self.play(cable.animate.put_start_and_end_on([-3.4, ty, 0], [4.5, ty, 0]),
                  Rotate(wheels[0], -6 * PI), Rotate(wheels[1], 6 * PI), run_time=4.0, rate_func=linear)
        dots.clear_updaters()
        self.wait(0.6)

        # pull vs blow
        self.wipe()
        y1, y2 = 2.8, 0.3
        c1 = Line([-3.6, y1, 0], [3.0, y1, 0], stroke_color=ACC, stroke_width=7)
        a1 = Arrow([3.0, y1, 0], [4.3, y1, 0], buff=0, color=RED, stroke_width=14, max_tip_length_to_length_ratio=0.35)
        t1 = fit(T("Rope pull: all the force at the front", 34, RED, weight=BOLD), 7.4).next_to(c1, UP, buff=0.3).align_to(c1, LEFT)
        c2 = Line([-3.6, y2, 0], [3.0, y2, 0], stroke_color=ACC, stroke_width=7)
        a2 = VGroup(*[Arrow([x, y2 - 0.25, 0], [x + 0.55, y2 - 0.25, 0], buff=0, color=BLUE, stroke_width=6, max_tip_length_to_length_ratio=0.35) for x in np.arange(-3.4, 2.8, 0.75)])
        t2 = fit(T("Blowing: force spread along the cable", 34, BLUE, weight=BOLD), 7.4).next_to(c2, UP, buff=0.3).align_to(c2, LEFT)
        self.play(Create(c1), FadeIn(t1), run_time=0.5)
        self.play(GrowArrow(a1), run_time=0.4)
        self.caption("A rope pull puts all the force at the pulling eye, and every bend multiplies it.")
        self.play(Create(c2), FadeIn(t2), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in a2], lag_ratio=0.1), run_time=0.8)
        self.caption("Blowing spreads it out, so one blow can run 1 km or more. A crew can move several hundred metres in about 20 minutes.")

        # civils once
        self.wipe()
        tubes2 = tubes.copy()
        jacket2 = jacket.copy()
        self.play(FadeIn(jacket2), FadeIn(tubes2), run_time=0.5)
        self.caption("Lay the duct bundle once. Blow a cable in only when a customer signs up.", hold=0.6)
        for k in [0, 2, 4]:
            self.play(FadeIn(Dot(tubes2[k][1].get_center(), radius=0.3, color=INK), scale=0.4), run_time=0.45)
            self.wait(0.4)
        self.caption("Upgrade later by blowing one cable out and a new one in. Civils once, cable many times.")

        # duct must be perfect
        self.wipe()
        self.caption("The duct must be perfect:", hold=0.3)
        self.flow(["Clean and dry", "Continuous, no gaps", "Capped from day one", "Pressure test it", "Sponge test before each blow"],
                  y0=3.3, dy=1.1, size=40)
        self.wait(1.6)

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Microduct in 5 lines", "Small HDPE tubes in bundles.", "Air drag carries the cable.",
                       "Long blows, fewer pits.", "Pay for civils once.", "Keep every tube sealed."], dim=dim)
        self.endcard()
