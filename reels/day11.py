from reel import *


class Day11(Reel):
    DAY = 11
    TITLE = "Read a pole before you design"
    TOPIC = "Class, height, material and owner"
    HOOK = "A pole is a structure, not a coat hook."
    HOOK_ACCENT = "not a coat hook."
    SAVE = "Save this for your next aerial survey"

    def construct(self):
        self.hook()
        k = 0.13                      # units per foot
        gy = -0.75
        top = gy + 34 * k
        bottom = gy - 6 * k
        self.play(FadeIn(ground(gy, depth=1.2)), run_time=0.3)
        p = Rectangle(width=0.4, height=top - bottom, fill_color=POLE, fill_opacity=1, stroke_width=0).move_to([-1.0, (top + bottom) / 2, 0])
        self.play(GrowFromEdge(p, DOWN), run_time=0.7)
        d1 = dim_v(-0.45, gy, top, "34 ft above grade", RIGHT, INK, 32)
        d2 = dim_v(-0.45, bottom, gy, "6 ft in the ground", RIGHT, ACC, 30)
        self.play(Create(d1), run_time=0.4)
        self.play(Create(d2), run_time=0.4)
        self.caption("A 40 ft pole: setting depth is about 10% of length plus 2 ft. So roughly 34 ft is above ground.")

        # zones
        self.play(FadeOut(d1), FadeOut(d2), run_time=0.3)
        arm = Rectangle(width=2.4, height=0.14, fill_color=POLE_D, fill_opacity=1, stroke_width=0).move_to([-1.0, top - 0.35, 0])
        ins = VGroup(*[Dot([x, top - 0.2, 0], radius=0.07, color=INK) for x in (-2.0, -0.4, 0.0)])
        comm = VGroup(*[Line([-3.9, y, 0], [-1.2, y, 0], stroke_color=ACC if i == 0 else INK, stroke_width=4) for i, y in enumerate((gy + 2.0, gy + 2.4))])
        self.play(FadeIn(arm), FadeIn(ins), run_time=0.4)
        self.play(Create(comm), run_time=0.5)
        zx = 0.0
        bands = [("supply space", top, top - 0.75, "#F3D9C9"), ("safety zone", top - 0.75, top - 1.35, "#EFE7D6"), ("comms space", top - 1.35, gy + 1.6, "#D9E6F2")]
        zg = VGroup()
        for name, y1, y2, col in bands:
            r = Rectangle(width=0.45, height=y1 - y2, fill_color=col, fill_opacity=1, stroke_color=INK, stroke_width=1.5).move_to([zx, (y1 + y2) / 2, 0])
            t = T(name, 32, INK, weight=BOLD).next_to(r, RIGHT, buff=0.2)
            zg.add(VGroup(r, t))
        self.play(LaggedStart(*[FadeIn(z, shift=RIGHT * 0.2) for z in zg], lag_ratio=0.3), run_time=0.9)
        self.caption("Power on top, then an empty safety zone, then the comms space where fiber goes.")
        tagm = Rectangle(width=0.28, height=0.18, fill_color="#C9CED3", fill_opacity=1, stroke_color=INK, stroke_width=1.5).move_to([-1.0, gy + 0.7, 0])
        self.play(FadeIn(tagm, scale=0.5), run_time=0.3)
        lt = self.label(tagm.get_center(), "owner tag", RIGHT, 1.0, ACC, 32)
        self.play(Create(lt), run_time=0.4)
        self.caption("Check the metal tag at eye level. It names the owner, who sets the rules, runs the application and charges annual rent.")

        # classes
        self.wipe()
        tbl = table([["Class", "Min. top", "Typical use"], ["1", "27 in", "Heavy junctions"], ["3", "23 in", "With transformers"],
                     ["4", "21 in", "Common distribution"], ["5", "19 in", "Comms-only lines"]], [-3.7, -2.0, 0.2], y0=3.2, dy=0.95, size=36)
        self.caption("US wood pole classes (ANSI O5.1), set by minimum circumference:", hold=1.0)
        self.rows(tbl, hold=1.2)
        self.caption("Lower class number, stronger pole. Most telecom work meets Class 4 or Class 5.")
        self.caption("Material depends on where: treated pine and cedar in the US, concrete or steel in India.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Survey notes, every pole", "Class.", "Height.", "Material.", "Owner and pole number."], dim=dim)
        self.endcard()
