"""1:03.5-1:30  Einstein's photons, the token analogy, and K = hf - phi as 'token minus fee'."""
from scivid.core import *
from . import vocab as kit
from .common import *
from . import rig, s03_surprises as s03
import physics as P

S0 = 63.5
M = rig.MAIN
EV_PX = 150.0
BX = RC_X + 100
ROWS = [(650, 440), (550, 540), (450, 640)]


def bars(g, t):
    fee_x = BX + P.PHI_NA * EV_PX
    for i, (nm, y) in enumerate(ROWS):
        a = ramp(t, 11.7 + 0.35 * i, 12.3 + 0.35 * i)
        if a <= 0.003:
            continue
        E = P.photon_eV(nm)
        c = kit.photon_color(nm)
        kit.photon(g, RC_X + 38, y, nm, 0, a, s=0.62, token=1.0, glow=False)
        w = E * EV_PX * ramp(t, 11.9 + 0.35 * i, 12.8 + 0.35 * i, ease_out)
        g.rect(BX, y - 22, w, 44, fill=c, r=6, a=a * 0.9)
        if nm == 450:
            # the part of the blue token left over after the fee: the electron's kinetic energy
            k = ramp(t, 20.6, 21.3)
            if k > 0:
                g.rect(fee_x, y - 22, (E - P.PHI_NA) * EV_PX, 44, fill="electron", r=6, a=k)
        g.text(f"{E:.2f} eV", BX + 16, y + 13, 36, "bg", a=a * ramp(t, 12.4 + 0.35 * i, 12.9 + 0.35 * i), align="l", kind="b")
        # verdicts
        if nm == 450:
            g.check(RC_X - 30, y, 30, "fg", ramp(t, 20.7, 21.1), 6, grow=ramp(t, 20.7, 21.1))
        else:
            kx = ramp(t, 22.6, 23.0)
            g.cross(RC_X - 30, y, 24, "bad", kx, 6, grow=kx)
    # the fee
    fa = ramp(t, 15.8, 16.5)
    if fa > 0.003:
        g.line(fee_x, 395, fee_x, 395 + 300 * ramp(t, 15.8, 16.6), "fg", 4, fa, dash=[12, 9], cap="butt")
        g.text([S("escape fee  "), I("φ"), S(" = %.2f eV" % P.PHI_NA)], fee_x + 60, 368, 36, "fg", a=fa, align="r", kind="b")
        
    # E = hf tag
    ea = ramp(t, 11.3, 12.0)
    g.text([I("E"), R(" = "), I("hf")], RC_X + 520, 315, 76, "fg", a=ea * (1 - ramp(t, 15.5, 16.0)), align="c", rev=ramp(t, 11.3, 12.1))
    # token minus fee
    ka = ramp(t, 21.3, 21.9)
    if ka > 0.003:
        y = 790
        g.text([I("K"), SUB("max"), R(" = "), I("hf"), R(" − "), I("φ")], RC_X, y, 72, "fg", a=ka, align="l", rev=ramp(t, 21.3, 22.2))
        g.text([R("= %.2f − %.2f = " % (P.photon_eV(450), P.PHI_NA)), R("%.2f eV" % P.kmax_eV(450), c="electron")],
               RC_X, y + 78, 52, "fg", a=ramp(t, 22.0, 22.6), align="l")
        g.text("left over: its kinetic energy", RC_X, y + 140, 36, "dim", a=ramp(t, 22.4, 23.0), align="l")


def draw(g, t):
    ta = t + S0
    wave_a = 1 - ramp(t, 2.6, 4.4)
    pack_a = ramp(t, 2.6, 4.4)
    token = ramp(t, 8.5, 9.6)
    M.draw_beam(g, ta, wave_a=wave_a, packet_a=pack_a, token=token)
    M.draw_plate(g, label="sodium plate")
    M.draw_lamp(g, ta)
    M.draw_electrons(g, ta)
    controls(g, M, ta)
    # leftovers from s04 leave
    out = 1 - ramp(t, 0.6, 1.3)
    if out > 0.003:
        from . import s04_wavefail as s04
        with g.fade(out):
            g.text("What a wave predicts", RC_X, 235, 46, "fg", align="l", kind="b")
            s04.row(g, 330, "bright red light works", "no electrons", 99, 4.4, 5.6)
            s04.row(g, 590, "dim light needs time", "instant", 99, 6.2, 7.9)
            kit.stopwatch(g, 1085, 600, 62, 0.0)
            g.text("delay", 1085, 705, 30, "dim")
            g.text("0.00 s", 1085, 750, 40, "fg", kind="b")
    # headings in the right column
    heading(g, "Light comes in packets", t, 1.4, 8.4, x=RC_X, y=235, size=50, align="l")
    heading(g, "One photon = one token", t, 8.6, 24.6, x=RC_X, y=235, size=50, align="l")
    heading(g, "Brighter = more tokens", t, 24.8, 99, x=RC_X, y=235, size=50, align="l")
    # 'photon' pointer onto the beam
    pa = span(t, 5.0, 8.3, 0.4, 0.4)
    if pa > 0.003:
        g.line(236, 590, 330, 560, "fg", 3, pa)
        g.text("photon", 226, 590, 44, "fg", a=pa, align="r", kind="b")
        g.text("one packet", 226, 634, 30, "dim", a=pa, align="r")
        g.text("of light", 226, 670, 30, "dim", a=pa, align="r")
    ta_ = span(t, 9.0, 11.6, 0.4, 0.4)
    if ta_ > 0.003:
        g.line(236, 590, 330, 560, "fg", 3, ta_)
        g.text("token", 226, 590, 44, "fg", a=ta_, align="r", kind="b")
    # red pile verdict
    ra = span(ta, 87.2, 88.5, 0.3, 0.3)
    if ra > 0.003:
        g.cross(770, 690, 54, "bad", ra, 9)
        g.text("turned away", 770, 780, 40, "fg", a=ra, kind="b")
    bars(g, t)
    kit.lower_third(g, "Einstein, A. (1905)", "Annalen der Physik 17, 132–148", t, 0.3, 8.3)
