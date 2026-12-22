from reel import *


class Day08(Reel):
    DAY = 8
    TITLE = "How deep should fiber go?"
    TOPIC = "Depth of cover, and why it matters"
    HOOK = "Ten inches down, a lawn trencher found the fiber."
    HOOK_ACCENT = "found the fiber."
    SAVE = "Save this for your next underground spec"

    def construct(self):
        self.hook()
        gy = 3.0
        u = 1.0                      # 1 unit = 12 inches
        self.play(FadeIn(ground(gy, depth=5.0)), run_time=0.4)
        duct = Circle(radius=0.22, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([0.8, gy - 10 / 12 * u, 0])
        self.play(FadeIn(duct, scale=0.5), run_time=0.4)
        d10 = dim_v(1.5, gy, duct.get_center()[1], "10 in", RIGHT, RED, 32)
        self.play(Create(d10), run_time=0.4)
        blade = Rectangle(width=0.12, height=1.4, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([0.8, gy + 1.0, 0])
        self.play(FadeIn(blade), run_time=0.2)
        self.play(blade.animate.shift(DOWN * 1.15), run_time=0.8, rate_func=rush_into)
        self.play(duct.animate.set_fill(RED), Flash(duct, color=RED), run_time=0.6)
        self.caption("Ten inches down, a lawn trencher cut the duct. The street lost internet for the afternoon.")
        self.play(FadeOut(blade), FadeOut(d10), FadeOut(duct), run_time=0.3)

        self.wipe()
        self.caption("Depth does four jobs:", hold=0.3)
        self.flow(["Below casual digging", "Spreads vehicle loads", "Below frost heave", "Room for crossing utilities"], y0=3.2, dy=1.25, size=40)
        self.wait(1.4)

        # depth table
        self.wipe()
        self.play(FadeIn(ground(gy, depth=5.0)), run_time=0.3)
        ticks = VGroup(*[VGroup(Line([-3.9, gy - k * u, 0], [-3.6, gy - k * u, 0], stroke_color=INK, stroke_width=3),
                                T(f"{12 * k} in", 32, INK).move_to([-3.3, gy - k * u, 0], aligned_edge=LEFT))
                         for k in range(1, 5)])
        self.play(FadeIn(ticks), run_time=0.4)
        rows = [("Lawn drop", "12 in", 1), ("Sidewalk or grass strip", "24 in", 2), ("Under a road", "36 in", 3), ("Highway or rail", "48 in or more", 4)]
        duct = Circle(radius=0.22, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([0.6, gy, 0])
        self.add(duct)
        tag = None
        self.caption("Commonly seen US minimum cover, from grade to the top of the duct:", hold=1.2)
        for name, val, k in rows:
            target = [0.6, gy - k * u - 0.22, 0]
            new = VGroup(T(name, 36, INK, weight=BOLD), T(val, 40, ACC, weight=BOLD)).arrange(DOWN, buff=0.1)
            new.move_to([2.4, gy - k * u + 0.1, 0])
            fit(new, 3.6)
            if tag is None:
                self.play(duct.animate.move_to(target), FadeIn(new), run_time=0.7)
            else:
                self.play(duct.animate.move_to(target), FadeTransform(tag, new), run_time=0.7)
            tag = new
            self.wait(1.2)

        # road reconstruction
        self.wipe()
        asphalt = Rectangle(width=9.4, height=0.5, fill_color="#4A4A4A", fill_opacity=1, stroke_width=0).move_to([0, gy - 0.25, 0])
        earth = ground(gy - 0.5, depth=4.5)
        duct2 = Circle(radius=0.22, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([0.6, gy - 2 * u - 0.22, 0])
        self.play(FadeIn(earth), FadeIn(asphalt), FadeIn(duct2), run_time=0.5)
        dd = dim_v(1.4, gy, gy - 2 * u, "24 in", RIGHT, INK, 32)
        self.play(Create(dd), run_time=0.4)
        self.caption("Road owners mill, resurface and widen. A crossing laid at 24 inches...")
        self.play(asphalt.animate.shift(DOWN * 1.0), dd.animate.become(dim_v(1.4, gy - 1.0, gy - 2 * u, "12 in", RIGHT, RED, 32)), run_time=1.2)
        self.caption("...can end up 12 inches under the new surface. That is why India's highway rules often ask for about 1.65 m.")

        # tape and encasement
        self.wipe()
        self.play(FadeIn(ground(gy, depth=5.0)), run_time=0.3)
        duct3 = Circle(radius=0.22, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([-1.6, gy - 3 * u, 0])
        tape = DashedLine([-3.0, gy - 2 * u, 0], [-0.2, gy - 2 * u, 0], stroke_color=ACC, stroke_width=8, dash_length=0.2)
        self.play(FadeIn(duct3), Create(tape), run_time=0.5)
        lt = self.label(tape.get_start() + RIGHT * 0.3, "warning tape, a foot above", UP + RIGHT * 0.3, 0.6, ACC, 30)
        self.play(Create(lt), run_time=0.4)
        rock = Polygon([1.0, gy - 2.6, 0], [3.6, gy - 2.4, 0], [3.9, gy - 4.3, 0], [0.8, gy - 4.4, 0], fill_color="#8C8273", fill_opacity=1, stroke_width=0)
        enc = Rectangle(width=1.4, height=0.9, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3).move_to([2.3, gy - 1.9, 0])
        duct4 = Circle(radius=0.22, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to(enc)
        self.play(FadeIn(rock), run_time=0.4)
        self.play(FadeIn(enc), FadeIn(duct4), run_time=0.5)
        le = self.label(enc.get_top(), "concrete encasement", UP, 0.5, INK, 30)
        self.play(Create(le), run_time=0.4)
        self.caption("Rock or another utility in the way? Agree a protection method, like concrete encasement, and write it down.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Depth checklist", "Measure grade to top of duct.", "Record depth at every crossing.",
                       "Warning tape about a foot above.", "Never go shallow quietly."], dim=dim)
        self.endcard()
