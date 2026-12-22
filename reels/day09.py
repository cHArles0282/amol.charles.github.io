from reel import *


def waves(center, n=3, color=GREEN):
    return VGroup(*[Arc(radius=0.35 + 0.35 * k, start_angle=PI / 4, angle=PI / 2, stroke_color=color, stroke_width=5).move_arc_center_to(center) for k in range(n)])


class Day09(Reel):
    DAY = 9
    TITLE = "Glass can't be found. Wire can."
    TOPIC = "Tracer wire, warning tape and markers"
    HOOK = "No metal, no signal, no locate."
    HOOK_ACCENT = "no locate."
    SAVE = "Save this for your next underground design"

    def construct(self):
        self.hook()
        gy = 1.6
        self.play(FadeIn(ground(gy, depth=3.6)), run_time=0.4)
        duct = Circle(radius=0.32, fill_color=DUCT, fill_opacity=1, stroke_color=STEEL, stroke_width=3).move_to([0, gy - 2.6, 0])
        fib = Dot(duct.get_center(), radius=0.12, color=ACC)
        self.play(FadeIn(duct), FadeIn(fib), run_time=0.4)
        loc = VGroup(person(2.0, INK), Line([0.25, 1.0, 0], [0.55, 0.1, 0], stroke_color=STEEL, stroke_width=6),
                     RoundedRectangle(corner_radius=0.05, width=0.4, height=0.2, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([0.6, 0.05, 0]))
        loc.move_to([0.2, gy, 0], aligned_edge=DOWN)
        self.play(FadeIn(loc), run_time=0.4)
        no = chip("No signal", RED).move_to([2.4, 3.3, 0])
        self.play(FadeIn(no, scale=0.8), run_time=0.4)
        self.caption("All-dielectric fiber has no metal, so a locator can't find it.")

        wire = Dot(duct.get_center() + RIGHT * 0.55 + DOWN * 0.15, radius=0.09, color="#E87A3B")
        lw = self.label(wire.get_center(), "tracer wire", RIGHT, 0.8, "#C8602A", 32)
        self.play(FadeIn(wire, scale=0.3), Create(lw), run_time=0.5)
        ws = waves(wire.get_center(), 5)
        yes = chip("Signal", GREEN).move_to(no)
        self.play(LaggedStart(*[Create(w) for w in ws], lag_ratio=0.2), FadeTransform(no, yes), run_time=1.0)
        self.caption("Tracer wire rides along: insulated copper or copper-clad steel, orange for communications.")

        tape = DashedLine([-2.5, gy - 1.6, 0], [2.5, gy - 1.6, 0], stroke_color=ACC, stroke_width=9, dash_length=0.25)
        self.play(FadeOut(ws), Create(tape), run_time=0.6)
        lt = self.label(tape.get_start() + RIGHT * 0.2, "warning tape", UP, 0.5, ACC, 32)
        self.play(Create(lt), run_time=0.3)
        self.caption("Warning tape about a foot above the duct warns diggers. Detectable tape adds a foil core a locator can trace.")

        # continuous
        self.wipe()
        gy2 = 2.1
        self.play(FadeIn(ground(gy2, depth=4.6)), run_time=0.3)
        hh = [Rectangle(width=1.1, height=0.8, fill_color=CONC, fill_opacity=1, stroke_color=CONC_D, stroke_width=3).move_to([x, gy2 - 0.4, 0]) for x in (-3.3, 2.9)]
        ts = RoundedRectangle(corner_radius=0.05, width=0.35, height=0.9, fill_color="#E87A3B", fill_opacity=1, stroke_width=0).move_to([-0.2, gy2 + 0.35, 0])
        dl = Line([-2.75, gy2 - 0.6, 0], [2.35, gy2 - 0.6, 0], stroke_color=DUCT, stroke_width=14)
        wl = VGroup(Line([-2.75, gy2 - 0.85, 0], [-0.2, gy2 - 0.85, 0]), Line([-0.2, gy2 - 0.85, 0], [-0.2, gy2, 0]),
                    Line([-0.2, gy2 - 0.85, 0], [2.35, gy2 - 0.85, 0])).set_stroke("#E87A3B", 5)
        self.play(*[FadeIn(h) for h in hh], Create(dl), run_time=0.5)
        self.play(Create(wl), FadeIn(ts), run_time=0.8)
        conn = VGroup(Dot([1.2, gy2 - 0.85, 0], radius=0.12, color=INK))
        labs = VGroup(self.label(ts.get_top(), "test station", UP, 0.4, size=32),
                      self.label(conn[0].get_center(), "waterproof connector", DOWN, 0.7, size=30))
        self.play(FadeIn(conn), *[Create(l) for l in labs], run_time=0.5)
        self.caption("Keep it continuous with waterproof connectors, and bring it up at handholes, pedestals and test stations.")

        # APWA
        self.wipe()
        cols = [("Red", "Electric power", "#D7261E"), ("Yellow", "Gas, oil, steam", "#F2C200"), ("Orange", "Communications", "#F08A24"),
                ("Blue", "Drinking water", "#1F63C6"), ("Green", "Sewer and drains", "#2E8B3E")]
        self.caption("APWA colour code, used on marks, tape and markers:", hold=1.0)
        rows = VGroup()
        for j, (c, m, hx) in enumerate(cols):
            y = 3.1 - j * 0.95
            sw = RoundedRectangle(corner_radius=0.08, width=0.8, height=0.55, fill_color=hx, fill_opacity=1, stroke_width=0).move_to([-3.4, y, 0])
            a = T(c, 38, INK, weight=BOLD).move_to([0, y, 0]).align_to([-2.7, 0, 0], LEFT)
            b = T(m, 38, INK).move_to([0, y, 0]).align_to([-0.6, 0, 0], LEFT)
            rows.add(VGroup(sw, a, b))
        self.rows(rows, hold=0.3)
        self.play(Indicate(rows[2], color="#F08A24", scale_factor=1.06), run_time=0.8)
        self.caption("Orange means communications. That is your fiber.", hold=1.6)

        self.wipe()
        calls = VGroup(boxed("US", 2.2, 40, sub="call 811"), boxed("Australia", 3.6, 40, sub="Before You Dig"),
                       boxed("India", 3.0, 40, sub="marker posts")).arrange(DOWN, buff=0.4).move_to([0, 1.6, 0])
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in calls], lag_ratio=0.3), run_time=0.9)
        self.caption("Then people must ask before they dig. India has no national one-call service yet, so marker posts matter.")

        dim = [m for m in self.mobjects if m is not self.cap]
        self.takeaway(["Make buried fiber findable", "Tracer wire beside the duct.", "Access at handholes and test stations.",
                       "Tape a foot above the duct.", "Marker balls at bends and splices."], dim=dim)
        self.endcard()
