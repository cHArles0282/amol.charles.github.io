from reel import *


def house(x, base, color=CONC_D):
    body = Rectangle(width=1.3, height=1.0, fill_color=color, fill_opacity=1, stroke_width=0)
    body.move_to([x, base + 0.5, 0])
    roof = Polygon([x - 0.8, base + 1.0, 0], [x + 0.8, base + 1.0, 0], [x, base + 1.65, 0],
                   fill_color=color, fill_opacity=1, stroke_width=0)
    door = Rectangle(width=0.3, height=0.5, fill_color=BG, fill_opacity=1, stroke_width=0).move_to([x, base + 0.25, 0])
    return VGroup(body, roof, door)


def bundle(c, r_tube=0.55, gap=1.15, inner=0.4):
    cols = ["#E4572E", "#2E6DB4", "#2E8B57", "#E8B931", "#8E5BB5", "#7A7A7A", "#F2F2F2"]
    jacket = Circle(radius=gap + r_tube + 0.3, fill_color="#3B3F45", fill_opacity=1, stroke_width=0).move_to(c)
    tubes = VGroup()
    for k in range(7):
        pos = c if k == 6 else c + gap * np.array([np.cos(k * PI / 3 + PI / 6), np.sin(k * PI / 3 + PI / 6), 0])
        tubes.add(VGroup(Circle(radius=r_tube, fill_color=cols[k], fill_opacity=1, stroke_width=0).move_to(pos),
                         Circle(radius=inner, fill_color="#FBF8F2", fill_opacity=1, stroke_width=0).move_to(pos)))
    return jacket, tubes


class Day05v2(Reel):
    DAY = 5
    TITLE = "Blow fiber in, don't pull it"
    TOPIC = "Microduct and air-blown fiber, made simple"
    HOOK = "Pulling fiber is hard work. Air can do it for you."
    HOOK_ACCENT = "Air can do it"
    SAVE = "Save this for your next FTTH plan"

    def construct(self):
        self.hook(hold=2.2)

        # ---------- 1. the old way ----------
        gy = 3.0
        g = ground(y=gy, depth=4.4)
        pits = VGroup(*[Rectangle(width=0.9, height=1.9, fill_color=BG, fill_opacity=1, stroke_color=CONC_D, stroke_width=5)
                        .move_to([x, gy - 0.95, 0]) for x in (-3.7, 3.7)])
        dy = 1.6
        duct_path = VMobject().set_points_smoothly([[x, dy - 0.85 * np.exp(-(x / 1.1) ** 2), 0] for x in np.linspace(-3.25, 3.25, 40)])
        duct = duct_path.copy().set_stroke(DUCT, 26)
        winch = VGroup(RoundedRectangle(corner_radius=0.1, width=1.2, height=0.7, fill_color=INK, fill_opacity=1, stroke_width=0),
                       Circle(radius=0.22, fill_color=STEEL, fill_opacity=1, stroke_width=0)).move_to([3.7, gy + 0.4, 0])
        w_t = T("winch", 30, INK, weight=BOLD).next_to(winch, LEFT, buff=0.2)
        self.play(FadeIn(g), FadeIn(pits), Create(duct), run_time=0.7)
        self.play(FadeIn(winch), FadeIn(w_t), run_time=0.4)
        self.caption("The old way: a winch and a rope pull the cable through a big duct.", hold=0.3)
        cable = duct_path.copy().set_stroke(ACC, 8)
        strain = Arrow([3.25, dy + 0.55, 0], [3.9, dy + 0.55, 0], buff=0, color=RED, stroke_width=6, max_tip_length_to_length_ratio=0.3)
        self.play(Create(cable), run_time=2.0, rate_func=linear)
        s_t = T("strain", 32, RED, weight=BOLD).next_to(strain, UP, buff=0.1).shift(LEFT * 0.3)
        self.play(GrowArrow(strain), FadeIn(s_t), run_time=0.4)
        big = Arrow([3.0, dy + 0.55, 0], [4.4, dy + 0.55, 0], buff=0, color=RED, stroke_width=16, max_tip_length_to_length_ratio=0.35)
        self.caption("All the force is at the front, and every bend adds more. The cable can get hurt.", hold=0.2)
        self.play(Transform(strain, big), Indicate(duct, color=RED, scale_factor=1.0), run_time=0.8)
        self.wait(0.6)
        extra = VGroup(*[Rectangle(width=0.6, height=1.3, fill_color=BG, fill_opacity=1, stroke_color=CONC_D, stroke_width=4)
                         .move_to([x, gy - 0.65, 0]) for x in (-1.6, 1.6)])
        self.play(FadeIn(extra, shift=DOWN * 0.2), run_time=0.5)
        self.caption("So crews must dig many pits close together, just to pull in stages.")

        # ---------- 2. the new way ----------
        self.wipe()
        c = np.array([0, 1.95, 0])
        old = Circle(radius=2.0, fill_color=DUCT, fill_opacity=1, stroke_width=0).move_to(c)
        old_in = Circle(radius=1.7, fill_color="#FBF8F2", fill_opacity=1, stroke_width=0).move_to(c)
        old_t = T("one big duct", 34, MUTED, weight=BOLD).next_to(old, DOWN, buff=0.25)
        self.play(FadeIn(old), FadeIn(old_in), FadeIn(old_t), run_time=0.5)
        jacket, tubes = bundle(c, r_tube=0.5, gap=1.05, inner=0.36)
        new_t = T("many small tubes", 34, ACC, weight=BOLD).next_to(jacket, DOWN, buff=0.25)
        self.caption("The new way: a bundle of small plastic tubes, called microducts. Each is about as thin as a pencil.", hold=0.2)
        self.play(ReplacementTransform(VGroup(old, old_in), jacket), ReplacementTransform(old_t, new_t), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(t, scale=0.5) for t in tubes], lag_ratio=0.1), run_time=0.9)
        self.wait(0.4)
        tag = chip("about 5 to 16 mm each", INK, 30).next_to(new_t, DOWN, buff=0.2)
        self.play(FadeIn(tag, shift=UP * 0.2), Indicate(tubes[0], scale_factor=1.15), run_time=0.6)
        self.wait(1.4)

        # ---------- 3. how blowing works ----------
        self.wipe()
        ty = 1.9
        tube = VGroup(Line([-2.4, ty + 0.3, 0], [3.9, ty + 0.3, 0]), Line([-2.4, ty - 0.3, 0], [3.9, ty - 0.3, 0])).set_stroke(DUCT, 8)
        machine = RoundedRectangle(corner_radius=0.15, width=1.5, height=1.5, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([-3.3, ty, 0])
        wheels = VGroup(*[Circle(radius=0.32, fill_color=STEEL, fill_opacity=1, stroke_width=0).move_to([-3.3, ty + s * 0.38, 0]) for s in (1, -1)])
        m_t = T("blowing machine", 30, INK, weight=BOLD).next_to(machine, DOWN, buff=0.15).align_to(machine, LEFT)
        air = T("air in", 32, BLUE, weight=BOLD).next_to(machine, UP, buff=0.15)
        self.play(FadeIn(machine), FadeIn(wheels), Create(tube), FadeIn(m_t), FadeIn(air), run_time=0.6)
        cable = Line([-3.3, ty, 0], [-3.29, ty, 0], stroke_color=ACC, stroke_width=7)
        dots = VGroup(*[Dot([-2.3 + k * 0.52, ty + (0.13 if k % 2 else -0.13), 0], radius=0.055, color=BLUE) for k in range(12)])
        self.add(cable, dots)
        self.caption("A machine pushes the cable in, and air rushes into the tube with it.", hold=0.1)

        def flow(m, dt):
            for d in m:
                d.shift(RIGHT * dt * 3.2)
                if d.get_x() > 3.8:
                    d.set_x(-2.3)
        dots.add_updater(flow)
        self.play(cable.animate.put_start_and_end_on([-3.3, ty, 0], [3.8, ty, 0]),
                  Rotate(wheels[0], -6 * PI), Rotate(wheels[1], 6 * PI), run_time=3.6, rate_func=linear)
        dots.clear_updaters()
        dist = dim_h(ty - 1.3, -2.4, 3.9, "1 km or more in one go", side=DOWN, color=ACC, size=36)
        self.play(FadeIn(dist), run_time=0.5)
        self.caption("Like blowing a thread through a straw. No hard pull at the front, so one blow can go 1 km or more.")

        # ---------- 4. dig once ----------
        self.wipe()
        sy = 1.4
        street = ground(y=sy, depth=3.0)
        xs = [-3.0, -1.0, 1.0, 3.0]
        homes = VGroup(*[house(x, sy) for x in xs])
        tys = [0.75, 0.45, 0.15, -0.15]
        tlines = VGroup(*[Line([-4.5, y, 0], [4.5, y, 0], stroke_color="#FBF8F2", stroke_width=9) for y in tys])
        tlines_o = VGroup(*[Line([-4.5, y, 0], [4.5, y, 0], stroke_color=DUCT, stroke_width=15) for y in tys])
        self.play(FadeIn(street), FadeIn(homes), run_time=0.5)
        self.play(Create(tlines_o), Create(tlines), run_time=0.8)
        self.caption("Dig the street one time. Later, blow in a cable only when a customer signs up.", hold=0.3)
        for i in (1, 3, 0):
            y = tys[i]
            cab = Line([-4.5, y, 0], [xs[i], y, 0], stroke_color=ACC, stroke_width=6)
            drop = Line([xs[i], y, 0], [xs[i], sy, 0], stroke_color=ACC, stroke_width=6)
            self.play(Create(cab), run_time=0.5, rate_func=linear)
            self.play(Create(drop), homes[i].animate.set_color(GREEN), run_time=0.4)
        self.wait(0.6)
        self.caption("No new digging. Need a bigger cable later? Blow the old one out and a new one in.")

        # ---------- 5. the catch ----------
        self.wipe()
        cy = 2.4
        top = VMobject().set_points_as_corners([[-3.8, cy + 0.3, 0], [0.4, cy + 0.3, 0], [0.9, cy + 0.08, 0], [1.4, cy + 0.3, 0], [3.8, cy + 0.3, 0]])
        bot = VMobject().set_points_as_corners([[-3.8, cy - 0.3, 0], [0.4, cy - 0.3, 0], [0.9, cy - 0.08, 0], [1.4, cy - 0.3, 0], [3.8, cy - 0.3, 0]])
        t2 = VGroup(top, bot).set_stroke(DUCT, 8)
        self.play(Create(t2), run_time=0.5)
        crush = T("crushed spot", 32, RED, weight=BOLD).next_to([0.9, cy + 0.3, 0], UP, buff=0.3)
        self.play(FadeIn(crush), run_time=0.3)
        cab = Line([-3.8, cy, 0], [-3.79, cy, 0], stroke_color=ACC, stroke_width=7)
        self.add(cab)
        self.caption("One catch: the tube must stay perfect. A dent, dirt or water can stop the cable.", hold=0.1)
        self.play(cab.animate.put_start_and_end_on([-3.8, cy, 0], [0.45, cy, 0]), run_time=1.4, rate_func=linear)
        x = VGroup(Line([-0.35, -0.35, 0], [0.35, 0.35, 0]), Line([-0.35, 0.35, 0], [0.35, -0.35, 0])).set_stroke(RED, 10).move_to([0.9, cy - 0.9, 0])
        stuck = T("stuck", 34, RED, weight=BOLD).next_to(x, RIGHT, buff=0.25)
        self.play(FadeIn(x, scale=0.5), FadeIn(stuck), run_time=0.4)
        self.wait(1.0)
        self.wipe()
        self.caption("Three simple rules:", hold=0.2)
        self.flow(["Cap both ends from day one",
                   "No gaps, no crushed spots",
                   "Test with air and a sponge before you blow"],
                  size=38, chars=30)
        self.wait(2.2)

        # ---------- takeaway ----------
        dim = [m for m in self.mobjects if m is not self.cap and m not in self.header]
        self.takeaway(["Remember", "Lay small tubes once.", "Air carries the cable.",
                       "Fewer pits to dig.", "Keep every tube sealed."], dim=dim)
        self.endcard()
