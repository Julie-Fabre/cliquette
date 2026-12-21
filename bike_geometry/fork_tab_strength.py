"""
cliquette - strength check of the custom fork brake tab (fork_tab_custom.dxf) and of the left blade around it.

    python3 fork_tab_strength.py

Hand calculation (beam / plate formulas), not FEA. Geometry comes from fork_unicrown.py, so re-run after changing that.
Units: N, mm, MPa. Frame (b, h): b = behind the left blade's axis, h = up the blade from the axle. Flat part frame (x, y):
x along the brazing edge (top -> bottom), y = away from the blade, y = 0 is the edge as cut.
"""
import contextlib
import io
import math
import os

os.environ["FORK_NO_OUTPUT"] = "1"
with contextlib.redirect_stdout(io.StringIO()):
    import fork_unicrown as fk

# ============================== ASSUMPTIONS ==============================
g = 9.81
tyre_r = fk.tyre_radius                # 351
pad_radius = 71.0                      # ASSUMED effective pad radius on a 160 rotor (80 - half of a ~17 mm pad track)
total_mass = 75.0                      # rider + bike + luggage, kg (owner figure, 21/12)
iso_arm = 368.0                        # ISO 4210-6 5.6: torque arm for 700c (read from the TBIS 4210-6 adoption, not the ISO text itself)
CASES = [                              # (name, braking force at the tyre N, vertical load on the front wheel N)
    ("ISO 4210-6 static brake torque test: 1000 N on a 368 mm arm, 1 min, no cracks", 1000.0 * iso_arm / tyre_r, 0.0),
    ("ISO 4210-6 brake mount fatigue: 600 N on the arm x 12000 cycles (about one hard stop each)", 600.0 * iso_arm / tyre_r, 0.0),
    ("hard stop 0.6 g, %.0f kg (about where a bike pitches over)" % total_mass, 0.6 * total_mass * g, total_mass * g),
    ("hard stop 0.7 g, %.0f kg (upper end of measured pitch-over)" % total_mass, 0.7 * total_mass * g, total_mass * g),
    ("extreme: 1.0 g, %.0f kg, all weight on the front" % total_mass, 1.0 * total_mass * g, total_mass * g),
]
MATERIALS = {                          # typical yield / tensile after brazing heat, MPa (handbook values, not a certificate)
    "mild steel S235": (235.0, 360.0),
    "stainless 304": (210.0, 520.0),
    "4130 / 25CrMo4, normalised": (435.0, 670.0),
}
blade_yield = 700.0                    # Columbus catalogue, Cromor (25CrMo4 cold drawn) as supplied. The "Disc" blade family's steel is NOT confirmed
blade_yield_brazed = 430.0             # ASSUMED next to a brass braze (normalised 4130 handbook range 360-460). Less loss with silver
braze_shear = 200.0                    # ASSUMED brass or 56 % silver fillet, shear strength (handbook order of magnitude)
boss_radius = 6.5                      # adapter / bolt head clamps the ear inside this radius: no section checked closer to a hole
wall_at_tab = 0.9                      # blade wall where the tab sits (1.2 only in the top ~64 mm of the leg)
wall_at_bend = 1.2

t = fk.tab_thickness
ex = fk._ex
ey = (-ex[1], ex[0])
vec = lambda v: (v[0] * ex[0] + v[1] * ex[1], v[0] * ey[0] + v[1] * ey[1])      # (b, h) vector -> (x, y)
cross = lambda a, c: a[0] * c[1] - a[1] * c[0]

# ============================== GEOMETRY ==============================
poly = [fk.ctab_xy(q) for q in fk.ctab_poly]
holes = [fk.ctab_xy(q) for q in fk.is_holes]            # lower, upper
hole_r = fk.ctab_hole_dia / 2.0
# pad centre: mid-height between the post mount bolts, on the pad radius, then swung with the mount
_h = fk.pm_low + fk.pm_spacing / 2.0
pad_bh = fk.swing(math.sqrt(pad_radius ** 2 - _h ** 2), _h)
pad_xy = fk.ctab_xy(pad_bh)
_r = math.hypot(*pad_bh)
dir_bh = (-pad_bh[1] / _r, pad_bh[0] / _r)             # force on the caliper: the way the rotor moves there (wheel rolling forward)
dir_xy = vec(dir_bh)
rotor_mid_x = fk.rotor_mid_x
e_out = (fk.tab_face_x + t / 2.0) - rotor_mid_x         # pad force acts in the rotor plane, this far inboard of the tab's mid-plane
share_left = (fk.s_drop + rotor_mid_x) / (2 * fk.s_drop)   # part of the pad force's axle reaction taken by the left dropout
gamma = math.radians(90.0 - fk.head_angle) + fk.alpha   # blade axis to vertical, side view


def intervals(y, cut_holes=True):                                       # material along the cut line at height y: [(x0, x1), ...], holes removed
    xs = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    out = list(zip(xs[0::2], xs[1::2]))
    if not cut_holes:
        return out
    for hx, hy in holes:
        if abs(y - hy) < hole_r:
            c = math.sqrt(hole_r ** 2 - (y - hy) ** 2)
            nxt = []
            for a, b in out:
                if a < hx - c and hx + c < b:
                    nxt += [(a, hx - c), (hx + c, b)]
                else:
                    nxt.append((a, b))
            out = nxt
    return out


def tube_Z(D, wall):
    return math.pi * (D ** 4 - (D - 2 * wall) ** 4) / (32.0 * D)


def analyse(F_brake, N_front):
    R = {}
    T = F_brake * tyre_r                                # brake torque, N mm
    F = T / pad_radius                                  # force on the caliper
    Fv = (F * dir_xy[0], F * dir_xy[1])
    # ---- two bolts: half each + a couple for the moment about the middle of the bolts ----
    G = ((holes[0][0] + holes[1][0]) / 2.0, (holes[0][1] + holes[1][1]) / 2.0)
    M_G = cross((pad_xy[0] - G[0], pad_xy[1] - G[1]), Fv)
    J = sum((q[0] - G[0]) ** 2 + (q[1] - G[1]) ** 2 for q in holes)
    bolts = [(Fv[0] / 2 - M_G * (q[1] - G[1]) / J, Fv[1] / 2 + M_G * (q[0] - G[0]) / J) for q in holes]
    assert abs(sum(b[0] for b in bolts) - Fv[0]) < 1e-6 and abs(sum(cross(q, b) for q, b in zip(holes, bolts)) - cross(pad_xy, Fv)) < 1e-3
    R.update(T=T, F=F, bolts=bolts, bolt_mag=[math.hypot(*b) for b in bolts])
    Fmax = max(R["bolt_mag"])
    R["bearing"] = Fmax / (6.0 * t)                     # M6 shank on the hole wall
    R["ear_net"] = Fmax / (2 * (fk.ctab_ear_radius - hole_r) * t)   # tension across the ear either side of the hole
    # ---- sections through the plate, parallel to the brazing edge ----
    worst = None
    rows = []
    y = fk.ctab_file_margin
    while y < max(q[1] for q in holes):
        iv = intervals(y, cut_holes=False)
        for a, b in iv:
            w = b - a
            if w < 1.0:
                continue
            xc = (a + b) / 2.0
            if len(iv) == 1:
                mine = [k for k in (0, 1) if holes[k][1] > y]
            else:                                       # two legs: each carries the bolt above it
                mine = [k for k in (0, 1) if holes[k][1] > y and min(iv, key=lambda q: abs((q[0] + q[1]) / 2 - holes[k][0])) == (a, b)]
            if not mine or any(holes[k][1] - y < boss_radius for k in ((0, 1) if len(iv) == 1 else mine)):
                continue
            Nf = sum(bolts[k][1] for k in mine)
            Vf = sum(bolts[k][0] for k in mine)
            Mi = sum((holes[k][0] - xc) * bolts[k][1] - (holes[k][1] - y) * bolts[k][0] for k in mine)
            Mo = e_out * abs(Nf)                         # plate bending: in-plane force acting e_out away from the plate's mid-plane
            A = w * t
            s_in = abs(Nf) / A + 6 * abs(Mi) / (t * w * w)
            s_out = 6 * Mo / (w * t * t)
            tau = 1.5 * abs(Vf) / A
            vm = math.sqrt((s_in + s_out) ** 2 + 3 * tau ** 2)
            hinge = Mo / (w * t * t / 4.0)              # stress at which the whole thickness yields in plate bending (plastic hinge)
            row = dict(y=y, w=w, legs=len(iv), bolts=mine, N=Nf, V=Vf, Mi=Mi, s_in=s_in, s_out=s_out, tau=tau, vm=vm, hinge=hinge)
            rows.append(row)
            if worst is None or vm > worst["vm"]:
                worst = row
        y += 0.5
    R.update(worst=worst, rows=rows)
    # ---- each ear on its own: the bolt's load spreads at 45 degrees from the clamped boss towards the blade ----
    P_twist = e_out * abs(Fv[0]) / abs(holes[0][0] - holes[1][0])      # along-edge force x offset, reacted as -+ out-of-plane force at the two bolts
    ears = []
    for k in (0, 1):
        best = None
        d = boss_radius
        while holes[k][1] - d >= fk.ctab_file_margin + 2.0:
            yy = holes[k][1] - d
            a, b = min(intervals(yy, cut_holes=False), key=lambda q: abs((q[0] + q[1]) / 2 - holes[k][0]))
            w = min(b, holes[k][0] + d) - max(a, holes[k][0] - d)
            M = e_out * abs(bolts[k][1]) + P_twist * d
            s = 6 * M / (w * t * t) + abs(bolts[k][1]) / (w * t)
            if best is None or s > best["s"]:
                best = dict(s=s, w=w, d=d, hinge=M / (w * t * t / 4.0))
            d += 0.5
        ears.append(best)
    R.update(ears=ears, P_twist=P_twist)
    # ---- joint to the blade: plate section at the filed line, mid-way through the bevel ----
    yj = fk.ctab_file_margin + 2.0
    (a, b), = intervals(yj)
    L = b - a
    xc = (a + b) / 2.0
    Nf, Vf = Fv[1], Fv[0]
    Mi = (pad_xy[0] - xc) * Fv[1] - (pad_xy[1] - yj) * Fv[0]
    R["joint"] = dict(L=L, N=Nf, V=Vf, Mi=Mi, sigma=abs(Nf) / (L * t) + 6 * abs(Mi) / (t * L * L), s_out=6 * e_out * abs(Nf) / (L * t * t), tau=abs(Vf) / (L * t),
                      punch=F / ((2 * L + 2 * t) * wall_at_tab), twist_tau=3 * e_out * abs(Vf) / (L * t * t),
                      torsion=(fk.s + pad_bh[1] * math.tan(fk.sg) - rotor_mid_x) * abs(Nf))
    # ---- left blade as a beam, side view ----
    Gb = (F_brake * math.cos(gamma) - N_front * math.sin(gamma), F_brake * math.sin(gamma) + N_front * math.cos(gamma))   # ground force in (b, h)
    Fc = (F * dir_bh[0], F * dir_bh[1])
    FL = (0.5 * Gb[0] - share_left * Fc[0], 0.5 * Gb[1] - share_left * Fc[1])
    FR = (0.5 * Gb[0] - (1 - share_left) * Fc[0], 0.5 * Gb[1] - (1 - share_left) * Fc[1])
    contact = (tyre_r * math.sin(gamma), -tyre_r * math.cos(gamma))
    assert abs(cross(pad_bh, Fc) - cross(contact, Gb)) < 1e-3 * max(T, 1)     # wheel in balance: pad torque = tyre torque, same sense
    out = []
    for name, hs in (("just above the tab", fk.ctab_h[1]), ("mid leg, full diameter", fk.v_tangent - 70.0), ("start of the bend", fk.v_tangent)):
        ML = cross((0.0, -hs), FL) + (cross((pad_bh[0], pad_bh[1] - hs), Fc) if hs > fk.ctab_h[0] + 1 else 0.0)
        MR = cross((0.0, -hs), FR)
        assert abs(ML + MR - cross((contact[0], contact[1] - hs), Gb)) < 1e-3 * max(T, 1) or hs <= fk.ctab_h[0] + 1
        D = fk.blade_dia(hs / math.cos(fk.sg))
        wall = wall_at_bend if hs > fk.v_tangent - 60 else wall_at_tab     # 1.2 only in the top ~64 mm of the leg (200 from the bend end)
        Z = tube_Z(D, wall)
        out.append(dict(name=name, h=hs, D=D, wall=wall, ML=ML, MR=MR, sL=abs(ML) / Z, sR=abs(MR) / Z))
    R.update(blade=out, FL=FL, FR=FR)
    return R


if __name__ == "__main__":
    print("=== custom brake tab strength, %s, %.0f mm plate ===" % (fk.blade, t))
    print("pad force acts at radius %.0f, at (%.1f behind, %.1f up) from the axle, pushing %.2f towards the blade / %.2f up the blade per unit" % (
        pad_radius, pad_bh[0], pad_bh[1], -dir_bh[0], dir_bh[1]))
    print("rotor plane is %.2f mm inboard of the tab's mid-plane; left dropout takes %.0f %% of the pad force's axle reaction; blade leans %.1f deg from vertical" % (
        e_out, 100 * share_left, math.degrees(gamma)))
    iv0 = intervals(fk.ctab_file_margin + 2.0)[0]
    necks = {}
    for row in analyse(1000.0, 0.0)["rows"]:
        if row["legs"] == 2:
            k = row["bolts"][0]
            necks[k] = min(necks.get(k, 1e9), row["w"])
    print("plate: joint line %.1f mm long; leg under the lower ear %.1f mm wide where the clamped boss starts; the upper ear is a stub on the full-width base (no separate leg)" % (iv0[1] - iv0[0], necks.get(0, float("nan"))))
    for name, Fb, Nf in CASES:
        R = analyse(Fb, Nf)
        w, j = R["worst"], R["joint"]
        print("\n--- %s ---" % name)
        print("brake torque %.0f N m -> %.0f N on the caliper. bolts: lower %.0f N, upper %.0f N" % (R["T"] / 1000, R["F"], R["bolt_mag"][0], R["bolt_mag"][1]))
        print("holes: bearing %.0f MPa, ear either side of the hole %.0f MPa (if the clamp friction carried nothing)" % (R["bearing"], R["ear_net"]))
        print("worst plate section: %.1f mm from the cut edge, %.1f mm wide (%s), under the %s" % (
            w["y"], w["w"], "one of two legs" if w["legs"] == 2 else "full width", " + ".join(("lower", "upper")[k] for k in w["bolts"]) + " bolt"))
        print("    in-plane %.0f MPa + plate bending from the rotor offset %.0f MPa, shear %.0f MPa -> combined %.0f MPa. Full-thickness yield needs %.0f MPa" % (
            w["s_in"], w["s_out"], w["tau"], w["vm"], w["hinge"]))
        for m, (fy, fu) in MATERIALS.items():
            print("    %-28s yield %3.0f: factor %.2f at first yield, %.2f against a permanent bend" % (m, fy, fy / w["vm"], fy / max(w["hinge"], 1e-9)))
        for k, nm in ((0, "lower"), (1, "upper")):
            e = R["ears"][k]
            print("%s ear on its own (45 deg load spread): %.0f MPa, %.1f mm from the hole centre over %.1f mm width. Full-thickness yield needs %.0f MPa -> S235 %.2f, 304 %.2f, 4130 %.2f against a permanent bend" % (
                nm, e["s"], e["d"], e["w"], e["hinge"], 235 / e["hinge"], 210 / e["hinge"], 435 / e["hinge"]))
        print("joint to the blade (%.0f mm, plate section only, fillets ignored): %.0f MPa along the plate + %.0f MPa plate bending; shear %.0f + %.0f MPa from twist. Indicative: fillet shear strength is ~%.0f" % (
            j["L"], j["sigma"], j["s_out"], j["tau"], j["twist_tau"], braze_shear))
        print("blade wall around the tab: %.0f MPa average shear in the %.1f mm wall; %.0f N m twisting the blade. NOT calculated: local bending of the thin wall along the joint line" % (j["punch"], wall_at_tab, j["torsion"] / 1000))
        for bl in R["blade"]:
            print("blade bending %-24s (dia %.1f x %.1f): left %4.0f MPa (%.0f N m), right %4.0f MPa. Yield %.0f as supplied (factor %.2f), ~%.0f next to a brass braze (factor %.2f)" % (
                bl["name"], bl["D"], bl["wall"], bl["sL"], bl["ML"] / 1000, bl["sR"], blade_yield, blade_yield / bl["sL"], blade_yield_brazed, blade_yield_brazed / bl["sL"]))
