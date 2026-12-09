"""Every number that appears on screen is computed here, not typed into a scene.
Run `python src/physics.py` to print the table that goes into the audit."""
import math

h = 6.62607015e-34      # J s
c = 2.99792458e8        # m/s
eV = 1.602176634e-19    # J
m_e = 9.1093837015e-31  # kg
HC_EV_NM = h * c / eV * 1e9   # 1239.84 eV nm

NM_BLUE, NM_GREEN, NM_RED = 450.0, 550.0, 650.0
NM_IR = 1300.0          # example infrared photon that silicon cannot absorb
NM_UV = 380.0

PHI_NA = 2.46           # eV, sodium work function (OpenStax Univ. Physics vol. 3, table 6.1)
EG_SI = 1.12            # eV, silicon band gap at 300 K

# 1/e absorption depth in silicon at 300 K (Green 2008 optical constants, rounded), micrometres
ABS_DEPTH_UM = {450: 0.4, 550: 1.5, 650: 3.3}


def photon_eV(nm):
    return HC_EV_NM / nm


def freq_Hz(nm):
    return c / (nm * 1e-9)


def kmax_eV(nm, phi=PHI_NA):
    """Einstein: K_max = hf - phi. Negative means no emission."""
    return photon_eV(nm) - phi


def threshold_nm(phi=PHI_NA):
    return HC_EV_NM / phi


def speed_from_eV(k):
    return math.sqrt(2 * k * eV / m_e) if k > 0 else 0.0


def si_cutoff_nm():
    return HC_EV_NM / EG_SI


def absorbed_fraction(nm, depth_um):
    return 1 - math.exp(-depth_um / ABS_DEPTH_UM[int(nm)])


# ---- colour science: wavelength -> displayable sRGB (Wyman, Sloan & Shirley 2013 fit of CIE 1931) ----
def _g(x, mu, s1, s2):
    s = s1 if x < mu else s2
    return math.exp(-0.5 * ((x - mu) / s) ** 2)


def cie_xyz(nm):
    x = 1.056 * _g(nm, 599.8, 37.9, 31.0) + 0.362 * _g(nm, 442.0, 16.0, 26.7) - 0.065 * _g(nm, 501.1, 20.4, 26.2)
    y = 0.821 * _g(nm, 568.8, 46.9, 40.5) + 0.286 * _g(nm, 530.9, 16.3, 31.1)
    z = 1.217 * _g(nm, 437.0, 11.8, 36.0) + 0.681 * _g(nm, 459.0, 26.0, 13.8)
    return x, y, z


def luminous_efficiency(nm):
    """Photopic V(lambda), i.e. the CIE y-bar curve (peak ~555 nm)."""
    return cie_xyz(nm)[1]


def wavelength_rgb(nm, lighten=0.10):
    """Nearest in-gamut sRGB to a spectral colour, normalised and lightened for dark backgrounds.
    Outside the visible range we return a muted stand-in (IR: dull brick, UV: pale violet)."""
    if nm > 720:
        return (0.62, 0.36, 0.33)
    if nm < 400:
        return (0.74, 0.62, 0.98)
    X, Y, Z = cie_xyz(nm)
    r = 3.2406 * X - 1.5372 * Y - 0.4986 * Z
    g = -0.9689 * X + 1.8758 * Y + 0.0415 * Z
    b = 0.0557 * X - 0.2040 * Y + 1.0570 * Z
    # clip out-of-gamut components (keeps the hue closer than adding white), normalise,
    # then add a little white in linear light so saturated blue/red stay legible on a dark background
    r, g, b = max(r, 0.0), max(g, 0.0), max(b, 0.0)
    mx = max(r, g, b, 1e-9)
    r, g, b = (u / mx * (1 - lighten) + lighten for u in (r, g, b))
    enc = lambda u: 12.92 * u if u <= 0.0031308 else 1.055 * u ** (1 / 2.4) - 0.055
    return (enc(r), enc(g), enc(b))


if __name__ == "__main__":
    print(f"hc = {HC_EV_NM:.2f} eV nm")
    for nm in (NM_UV, NM_BLUE, NM_GREEN, NM_RED, NM_IR):
        k = kmax_eV(nm)
        print(f"{nm:6.0f} nm  E = {photon_eV(nm):.3f} eV  f = {freq_Hz(nm):.3e} Hz  "
              f"Kmax(Na) = {k:+.3f} eV  v = {speed_from_eV(k):.3e} m/s  rgb = "
              + "#%02x%02x%02x" % tuple(int(round(255 * u)) for u in wavelength_rgb(nm)))
    print(f"Na threshold = {threshold_nm():.0f} nm; Si cutoff = {si_cutoff_nm():.0f} nm")
    for nm, d in ABS_DEPTH_UM.items():
        print(f"{nm} nm: 1/e depth {d} um; absorbed within 0.5 um {absorbed_fraction(nm,0.5):.0%}, "
              f"within 3 um {absorbed_fraction(nm,3):.0%}, within 5 um {absorbed_fraction(nm,5):.0%}")
    print("V(450,550,650) =", [round(luminous_efficiency(x), 3) for x in (450, 550, 650)])
