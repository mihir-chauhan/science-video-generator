"""The starter pendulum video (templates/starter) written for Manim Community, for the README benchmark.
Same three scenes, same durations (5 s, 12 s, 5 s), same content, 1080p60:  manim -qh -a pendulum_manim.py"""
import math
from manim import *

G_ACC, THETA0, M = 9.81, math.radians(14), 3.2          # M = scene units per metre
SHORT, LONG = "#ffd84d", "#39c5bb"
config.background_color = "#0d0f14"


def period(L):
    return 2 * math.pi * math.sqrt(L / G_ACC)


def angle(L, t):
    return THETA0 * math.cos(2 * math.pi * max(t, 0.0) / period(L))


def pendulum(x, L, theta, colour, r=0.2):
    pivot = np.array([x, 2.6, 0])
    bob = pivot + L * M * np.array([math.sin(theta), -math.cos(theta), 0])
    return VGroup(Line(pivot + LEFT * 0.5, pivot + RIGHT * 0.5, color="#77839a", stroke_width=6),
                  Line(pivot, bob, color="#77839a", stroke_width=4),
                  Dot(bob, radius=r, color=colour))


class S01Title(Scene):
    def construct(self):
        q = Text("Which swings faster?", weight=BOLD, font_size=72).to_edge(UP, buff=1.0)
        a, b = pendulum(-2.0, 0.25, THETA0, SHORT), pendulum(2.0, 1.0, THETA0, LONG)
        self.wait(0.3)
        self.play(Write(q), run_time=1.3)
        self.play(FadeIn(a), FadeIn(b), run_time=0.8)
        self.wait(2.1)
        self.play(FadeOut(q), run_time=0.5)


class S02Pendulum(Scene):
    def construct(self):
        t = ValueTracker(0.0)
        heavy = ValueTracker(0.0)
        short = always_redraw(lambda: pendulum(-2.0, 0.25, angle(0.25, t.get_value() - 0.4), SHORT))
        long_ = always_redraw(lambda: pendulum(2.0, 1.0, angle(1.0, t.get_value() - 0.4), LONG, 0.2 + 0.14 * heavy.get_value()))
        n1 = always_redraw(lambda: Text(str(int(max(t.get_value() - 0.4, 0) / period(0.25))), color=SHORT, weight=BOLD, font_size=64).move_to([-2.0, -3.0, 0]))
        n2 = always_redraw(lambda: Text(str(int(max(t.get_value() - 0.4, 0) / period(1.0))), color=LONG, weight=BOLD, font_size=64).move_to([2.0, -3.0, 0]))
        l1 = Text("0.25 m", color=SHORT, font_size=30).move_to([-2.0, 3.0, 0])
        l2 = Text("1 m", color=LONG, font_size=30).move_to([2.0, 3.0, 0])
        h1 = Text("4× the length, 2× the time per swing", weight=BOLD, font_size=40).to_edge(UP, buff=0.3)
        h2 = Text("Heavier weight, same timing", weight=BOLD, font_size=40).to_edge(UP, buff=0.3)
        tag = Text("mass ×5", font_size=30).move_to([3.6, -0.4, 0])
        self.add(short, long_, n1, n2, l1, l2)
        run = lambda dt, *anims: self.play(t.animate(rate_func=linear).increment_value(dt), *anims, run_time=dt, rate_func=linear)
        run(1.0)
        run(0.45, FadeIn(h1))
        run(3.55)
        run(0.4, FadeOut(h1))
        run(0.4, FadeIn(h2))
        run(0.8, heavy.animate.set_value(1.0), FadeIn(tag))
        run(5.0)
        run(0.4, FadeOut(h2), FadeOut(tag))


class S03Recap(Scene):
    def construct(self):
        a = Text("Length sets the beat", weight=BOLD, font_size=72).shift(UP * 0.5)
        f = Text("T = 2π √(L / g)", color="#9aa1ad", font_size=48).shift(DOWN * 0.8)
        box = RoundedRectangle(width=6.2, height=1.1, corner_radius=0.08, fill_color="#1a1f29", fill_opacity=0.96, stroke_width=0).to_corner(DL, buff=0.5)
        c1 = Text("Small-angle approximation", weight=BOLD, font_size=28).move_to(box).shift(UP * 0.22)
        c2 = Text("good to about 1% below 20° of swing", color="#9aa1ad", font_size=22).move_to(box).shift(DOWN * 0.25)
        lt = VGroup(box, c1, c2)
        self.wait(0.2)
        self.play(FadeIn(a), run_time=0.7)
        self.wait(0.3)
        self.play(FadeIn(f), run_time=0.7)
        self.play(FadeIn(lt, shift=RIGHT * 0.4), run_time=0.5)
        self.wait(2.0)
        self.play(FadeOut(lt), run_time=0.4)
        self.wait(0.2)
