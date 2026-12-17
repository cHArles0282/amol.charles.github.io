from manim import *

INK = "#2b2a28"
PAPER = "#f4efe4"
POLE = "#8a6a45"
GROUND = "#6b4a32"
CONDUIT = "#9aa3ad"
CABLE = "#e0572b"
STRAND = "#3d3b38"
ACCENT = "#1f6fb2"

GY = -1.9          # ground level
PX = 1.2           # pole centre x
HX = -4.6          # handhole centre x
DY = -2.65         # buried duct centre y


def label(text, anchor, direction, color=INK, size=24, length=0.9):
    """Text with a leader line pointing at `anchor`."""
    end = anchor + direction * length
    leader = Line(anchor, end, color=color, stroke_width=2)
    dot = Dot(anchor, radius=0.05, color=color)
    t = Text(text, font_size=size, color=color)
    t.next_to(end, direction, buff=0.08)
    return VGroup(leader, dot, t)


class RiserConduit(Scene):
    def construct(self):
        self.camera.background_color = PAPER

        title = Text("Riser conduit on a utility pole", font_size=40, color=INK, weight=BOLD).to_edge(UP, buff=0.3)
        sub = Text("how buried cable gets up to the aerial line", font_size=26, color="#6b665c").next_to(title, DOWN, buff=0.12)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)
        self.play(FadeIn(sub), run_time=0.6)

        # ---- ground -------------------------------------------------------
        earth = Rectangle(width=15, height=2.6, fill_color=GROUND, fill_opacity=0.35, stroke_width=0).move_to([0, GY - 1.3, 0])
        gline = Line([-7.2, GY, 0], [7.2, GY, 0], color=INK, stroke_width=4)
        glabel = Text("ground line", font_size=20, color="#6b665c").move_to([-6.1, GY + 0.22, 0])
        self.play(FadeIn(earth), Create(gline), FadeIn(glabel), run_time=1.0)

        # ---- pole ---------------------------------------------------------
        pole = Rectangle(width=0.5, height=4.8, fill_color=POLE, fill_opacity=1, stroke_color=INK, stroke_width=2)
        pole.move_to([PX, GY + 2.4 - 0.5, 0])  # bottom sits 0.5 below ground
        pole_top = Line([PX - 0.25, GY + 5.4 - 0.5 + 0.0, 0], [PX + 0.25, GY + 5.4 - 0.5, 0], color=INK, stroke_width=2)
        self.play(GrowFromEdge(pole, DOWN), run_time=1.2)
        plabel = label("wood utility pole", np.array([PX - 0.25, GY + 1.0, 0]), LEFT, length=0.8)
        self.play(FadeIn(plabel), run_time=0.6)

        # ---- handhole + buried duct --------------------------------------
        hh = Rectangle(width=1.5, height=1.1, fill_color="#c9ccd1", fill_opacity=1, stroke_color=INK, stroke_width=2).move_to([HX, GY - 0.55, 0])
        lid = Rectangle(width=1.5, height=0.22, fill_color="#8e949c", fill_opacity=1, stroke_color=INK, stroke_width=2).move_to([HX, GY - 0.11, 0])
        lid_t = Text("AT&T", font_size=11, color=INK, weight=BOLD).move_to(lid)
        hh_g = VGroup(hh, lid, lid_t)
        self.play(FadeIn(hh_g, shift=UP * 0.2), run_time=0.8)
        hl = label("handhole", np.array([HX - 0.3, GY, 0]), UP, length=0.55)
        hl[2].shift(DOWN * 0.0)
        self.play(FadeIn(hl), run_time=0.5)

        # buried duct: handhole -> trench -> sweep -> up the pole
        sweep_r = 0.9
        duct_start = np.array([HX + 0.75, DY, 0])
        duct_end = np.array([PX + 0.0 - sweep_r + 0.28, DY, 0])
        riser_x = PX + 0.28   # conduit sits on the pole's face
        riser_top = GY + 3.4
        duct_path = VMobject(color=CONDUIT, stroke_width=16)
        duct_path.set_points_as_corners([duct_start, duct_end])
        sweep = Arc(radius=sweep_r, start_angle=-PI / 2, angle=PI / 2, color=CONDUIT, stroke_width=16).move_to([0, 0, 0])
        sweep.shift(np.array([duct_end[0], DY + sweep_r, 0]) - np.array([sweep.get_arc_center()[0], sweep.get_arc_center()[1], 0]))
        # arc centre should be at (duct_end.x, DY + r); its end point is (duct_end.x + r, DY + r)
        up_start = sweep.get_end()
        riser = Line(up_start, [up_start[0], riser_top, 0], color=CONDUIT, stroke_width=16)
        # connect pole face to riser x (small adjustment so riser hugs the pole)
        self.play(Create(duct_path), run_time=1.0)
        dl = label("buried duct in trench", np.array([-2.7, DY, 0]), DOWN, length=0.55)
        self.play(FadeIn(dl), run_time=0.5)
        self.play(Create(sweep), run_time=0.8)
        sl = label("sweep (gentle bend)", sweep.point_from_proportion(0.45), DOWN * 0.6 + RIGHT * 0.9, length=0.9)
        self.play(FadeIn(sl), run_time=0.5)

        self.play(Create(riser), run_time=1.6)
        rl = label("riser conduit (guard)", riser.point_from_proportion(0.55), RIGHT, length=0.7)
        self.play(FadeIn(rl), run_time=0.6)

        # straps
        straps = VGroup()
        for frac in (0.22, 0.42, 0.62, 0.82):
            p = riser.point_from_proportion(frac)
            straps.add(Rectangle(width=0.34, height=0.07, fill_color=INK, fill_opacity=1, stroke_width=0).move_to(p))
        self.play(LaggedStart(*[FadeIn(s, scale=1.4) for s in straps], lag_ratio=0.2), run_time=1.0)
        stl = label("straps", straps[1].get_center(), LEFT * 0.0 + UP * 0.0 + LEFT, length=0.0)
        self.remove(stl)
        stl = label("straps to the pole", straps[3].get_right(), RIGHT, length=0.7)
        # move rl label off straps' height by shifting rl down
        self.play(FadeIn(stl), run_time=0.5)

        # ---- strand --------------------------------------------------------
        top = np.array([riser_x, riser_top, 0])
        far = np.array([6.6, GY + 3.25, 0])
        strand_start = np.array([PX + 0.25, GY + 3.85, 0])
        strand = Line(strand_start, far, color=STRAND, stroke_width=4)
        far_pole = Rectangle(width=0.35, height=1.2, fill_color=POLE, fill_opacity=1, stroke_color=INK, stroke_width=2).move_to([far[0] + 0.1, far[1] - 0.45, 0])
        self.play(Create(strand), FadeIn(far_pole), run_time=1.0)
        stlabel = label("messenger strand", strand.point_from_proportion(0.6), UP, length=0.5)
        self.play(FadeIn(stlabel), run_time=0.5)

        # ---- rider cable ---------------------------------------------------
        loop_pts = [top, top + UP * 0.12, top + UP * 0.1 + RIGHT * 0.35, strand.point_from_proportion(0.06)]
        cable_main = VMobject(color=CABLE, stroke_width=6)
        # follow the duct: handhole -> trench -> sweep -> riser
        cable_main.set_points_as_corners([duct_start + LEFT * 0.7 + UP * 0.0, duct_start, duct_end])
        cable_sweep = Arc(radius=sweep_r, start_angle=-PI / 2, angle=PI / 2, color=CABLE, stroke_width=6)
        cable_sweep.shift(sweep.get_arc_center() - cable_sweep.get_arc_center())
        cable_up = Line(sweep.get_end(), [sweep.get_end()[0], riser_top + 0.3, 0], color=CABLE, stroke_width=6)
        drip = CubicBezier(cable_up.get_end(), cable_up.get_end() + UP * 0.35, cable_up.get_end() + UP * 0.1 + RIGHT * 0.1, cable_up.get_end() + RIGHT * 0.12 + DOWN * 0.1, color=CABLE, stroke_width=6)
        lash = Line(drip.get_end(), strand.point_from_proportion(0.62), color=CABLE, stroke_width=6)
        full = [cable_main, cable_sweep, cable_up, drip, lash]
        self.play(*[Create(p) for p in full[:1]], run_time=0.8)
        self.play(Create(cable_sweep), run_time=0.6)
        self.play(Create(cable_up), run_time=1.2)
        self.play(Create(drip), run_time=0.5)
        self.play(Create(lash), run_time=0.9)
        cl = label("rider cable (rides up inside)", cable_up.point_from_proportion(0.78), LEFT, color=CABLE, length=0.85)
        self.play(FadeIn(cl), run_time=0.6)

        dll = label("drip loop", drip.point_from_proportion(0.5), LEFT, length=1.3)
        self.play(FadeIn(dll), run_time=0.5)

        # ---- signal flowing along the path --------------------------------
        pulse = Dot(radius=0.11, color=ACCENT)
        full_path = VMobject()
        pts = []
        for m in full:
            pts.extend(m.get_points() if False else [])
        trace = VGroup(*full)
        pulse.move_to(cable_main.get_start())
        for seg in full:
            self.play(MoveAlongPath(pulse, seg), run_time=max(0.5, seg.get_arc_length() / 3.2), rate_func=linear)
        self.play(FadeOut(pulse), run_time=0.2)

        # ---- summary -------------------------------------------------------
        self.play(FadeOut(VGroup(hl, dl, sl, plabel, glabel, stl, stlabel, dll, rl, cl)), run_time=0.6)
        panel = RoundedRectangle(width=7.0, height=1.9, corner_radius=0.15, fill_color="#ffffff", fill_opacity=0.92, stroke_color=INK, stroke_width=2).move_to([-3.45, 0.85, 0])
        l1 = Text("Riser = the conduit fixed up the pole", font_size=22, color=INK, weight=BOLD)
        l2 = Text("Rider = the cable riding up inside it", font_size=22, color=CABLE, weight=BOLD)
        l3 = Text("terms and heights vary by utility spec", font_size=19, color="#6b665c")
        VGroup(l1, l2, l3).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(panel)
        self.play(FadeIn(panel), run_time=0.4)
        self.play(Write(l1), Indicate(riser, color=ACCENT, scale_factor=1.0), run_time=1.4)
        self.play(Write(l2), Indicate(cable_up, color=CABLE, scale_factor=1.0), run_time=1.4)
        self.play(FadeIn(l3), run_time=0.6)
        self.wait(2.2)
