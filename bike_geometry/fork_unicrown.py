"""
cliquette - unicrown fork with straight blades: parametric check model.

Two ways to run it, same numbers either way:

  1. plain python:   python3 fork_unicrown.py
       prints the cut list + clearances, writes fork_unicrown.png (front + side view)

  2. FreeCAD:        Macro > Macros... > (this file) > Execute   (or File > Open the .py and press the green arrow)
       builds the 3D model (steerer, blades mitered to it, dropouts, wheel, mudguard, rotor),
       prints the same numbers + measured 3D clearances in the Report view,
       saves fork_unicrown.FCStd next to this file

Change the numbers in the PARAMETERS block and run again.

Coordinates: z = steerer axis, up. z = 0 at the crown race seat. y = forward. x = bike left / right.
The front axle is at (0, rake, -axle_to_crown).
"""
import math
import os
import sys

# ============================== PARAMETERS ==============================

# --- fixed by the frame ---
axle_to_crown = 405.0      # crown race seat to axle, along the steerer
rake = 45.0                # axle offset forward of the steerer axis
head_angle = 71.8          # only used for trail
hub_old = 100.0            # front hub over locknut
tyre_width = 40.0
tyre_radius = 351.0        # axle to top of tyre (622 / 2 + 40)

# --- steerer: Paragon MS2024, total length 279 mm (measured) ---
steerer_total = 279.0
steerer_below_seat = 50.8  # ASSUMED (2", from the MS2025 description) -> MEASURE: bottom end to crown race seat step
steerer_base_od = 38.1     # ASSUMED (1.5" stock) -> MEASURE: outside diameter below the crown race seat
steerer_above_needed = 187.0   # 12 lower cup + 130 head tube + 8 upper + 40 stem - 3

# --- blades: Columbus unicrown, 90 degree bend, 80 mm centreline radius ---
# Columbus drawing FBRN16U410DSK001: the 410 runs from the tip to the CENTRELINE of the 10 mm stub after the bend
# (check: 330 leg + 125.7 arc + 10 stub = 465.7 = the 465 straight length on the same drawing).
# 28.6x440 assumed to be dimensioned the same way (not re-checked).
BLADES = {
    #            OD    length  tip OD  straight bit at tip  taper length
    "25.4x410": (25.4, 410.0,  18.0,   0.0,                 140.0),
    "28.6x440": (28.6, 440.0,  18.3,   15.0,                275.0),
}
blade = "25.4x410"
bend_radius = 80.0
blade_offset = 0.0         # blade centreline outboard of the dropout centre plane (slot the tip off-centre)
blade_splay = 2.0          # deg, front view: legs lean outward going up (0 = parallel legs)

# --- dropouts: SON SL, 6 mm thick ---
dropout_thickness = 6.0
axle_beyond_tip = 23.0     # ESTIMATE from the SJS photo (33 axle to tab end - 10 of tab in the blade) -> MEASURE

# --- choices ---
fillet_margin = 4.0        # gap between the crown race seat and the top of the blade joint
steerer_trim_margin = 3.0  # steerer left below the bottom of the blade joint
mudguard_gap = 15.0        # tyre to inside of mudguard
mudguard_width = 50.0
mudguard_thickness = 1.0
mudguard_section_radius = 30.0   # cross-section radius of the mudguard (Berthoud 50 is roughly this)
rotor_diameter = 160.0
rotor_thickness = 2.0
rotor_seat = 10.35         # dropout inner face to the hub's rotor seat (SRAM: 10.5 +-0.3). The rotor sits OUTBOARD of the seat.
min_rotor_gap = 2.0        # wanted between rotor and blade

# --- brake tab: IS (international standard) front, 160 native. Shimano / SRAM numbers via forkcad.app ---
is_r_low, is_r_high = 49.7, 87.3   # hole radii from the axle; holes 51 apart, 6.2 through
is_face = 4.0              # tab face the caliper sits on: inboard of the dropout inner face (+1.3 / -0.3)
tab_thickness = 5.0        # Paragon BK1017
is_rotation = -12.0         # deg. 0 = hole line parallel to the blade. + = caliper swings back, - = towards the blade. max 24
tab_reach = (21.0, 32.0)   # BK1017, brazing edge to hole centre for (short ear, tall ear). SCALED FROM A PHOTO, +-2 mm

# Paragon BK1017 outline, traced from the Firsthand product photo (pixels, y down), scaled by the 51 mm hole spacing. +-2 mm
TAB_PHOTO = dict(tall_hole=(378, 290), short_hole=(152, 340), base=[(442, 437), (100, 437)],
                 outline=[(100, 437), (442, 437), (432, 350), (412, 285), (395, 265), (378, 260), (360, 270), (356, 300), (345, 345),
                          (215, 382), (192, 357), (175, 322), (152, 312), (130, 322), (120, 350)])

# --- custom laser-cut tab (written to fork_tab_custom.dxf): same holes as above, brazing edge made for THIS fork ---
tab_kind = "custom"        # which tab the drawing + 3D model show: "custom" or "BK1017"
ctab_ear_radius = 8.0      # material around each hole
ctab_hole_dia = 6.2        # plain through holes (the M6 bolts thread into the adapter / caliper)
ctab_below, ctab_above = 8.0, 12.0   # brazing edge: from this far below the lower hole to this far above the upper hole
ctab_scallop_radius = 22.0  # concave cut-out between the two ears, tangent to both (lighter). 0 = straight edge. min 17.5 + a bit
ctab_tail_len = 30.0       # feathered top end: the tab runs on up the blade this far past ctab_above, in one straight taper from the upper ear
ctab_tail_root = 1.0       # 1 = tail on, 0 = square top end (no tail)
ctab_file_margin = 4.0     # extra material on the brazing edge, beyond the deepest point of the blade surface -> file to fit.
                           # 4 covers a real splay of 1 to ~2.7 deg (the dropout / steerer unknowns do not move this edge)

# --- caliper: Hope RX4+ post mount on an IS -> post mount adapter. Post mount 160 front: Shimano / SRAM via forkcad.app ---
pm_face, pm_low, pm_spacing = 55.9, 6.8, 74.2   # post face plane behind the axle; lower bolt up from the axle; bolt spacing
caliper_depth = 34.0       # ROUGH: body, from the post faces away from the axle
caliper_inboard = 19.6     # ROUGH, scaled from Hope's RX4+ drawing (+-3): rotor mid-plane to the spoke side of the body
caliper_outboard = 25.8    # ROUGH, same drawing: rotor mid-plane to the fork side of the body

# --- front wheel: SON 28 6-bolt disc, 100 mm (kstoerz.com freespoke / retailer data, not SON's own drawing) ---
flange_left_offset = 22.5  # disc side flange, from the hub centre
flange_left_pcd = 59.0
rim_erd = 597.0            # Ryde Andra (from wheels/spoke_calc.py, unverified)
spoke_allowance = 2.0      # spoke thickness + heads-out spokes standing proud of the flange

# --- lamp + mudguard on a fork with no crown ---
lamp_hole_below_seat = 18.0   # M6 hole front to back through the steerer, between the blade shoulders
lamp_boss_proud = 4.0         # flat boss brazed on the front of the steerer
LAMP_MOUNTS = {"short": (37.0, 40.0), "long": (45.0, 52.0)}   # SON crown mount: crown screw to lamp screw, forward x up
lamp_mount = "short"
lamp_dia, lamp_len, lamp_axis_above_screw = 54.0, 60.0, 35.0  # ASSUMED Ladelux envelope -> MEASURE the lamp
cup_radius, cup_bottom, cup_height = 26.0, 3.0, 12.0          # EC44/40 lower cup, rough
steerer_base_wall = 1.6       # ASSUMED -> MEASURE (sets the plug diameter)
plug_thickness = 4.0          # disc brazed into the steerer end, M5 in the middle for the mudguard

# --- toe overlap (frame numbers from the README table) ---
front_centre = 617.8       # BB to front axle, assumed to be the straight-line distance
bb_drop = 76.0
crank = 170.0
toe_ahead = 100.0          # ASSUMED -> MEASURE: pedal axle to the front of the shoe
toe_lateral = 100.0        # ASSUMED -> MEASURE: bike centreline to the inner front corner of the shoe

# ============================== GEOMETRY ==============================

D, blade_len, d_tip, tip_straight, taper_len = BLADES[blade]
R = bend_radius
r_base = steerer_base_od / 2.0
s_drop = hub_old / 2.0 + dropout_thickness / 2.0     # dropout centre plane, x
s = s_drop + blade_offset                             # blade centreline at axle height, x
sg = math.radians(blade_splay)

# The blades lie in a plane through the axle, tilted forward by alpha. In that plane: u = x, w = distance from the axle.
# Leg: straight line from (s, 0) leaning out by the splay. Bend: radius R, turning in until the centreline meets the
# steerer surface (u = r_base) at w = v_joint. psi = angle between blade and steerer at the joint, theta = bend used.
psi = math.radians(55)
for _ in range(30):
    half_foot = (D / 2.0) / math.sin(psi)             # half height of the blade footprint on the steerer
    z_joint = -(fillet_margin + half_foot)            # blade centreline meets the steerer surface here
    v_joint = math.hypot(rake, axle_to_crown + z_joint)
    f = lambda q: s + (v_joint - R * math.sin(sg) - R * math.sin(q)) * math.tan(sg) - R * math.cos(sg) + R * math.cos(q) - r_base
    lo, hi = 0.05, math.pi / 2
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    psi = (lo + hi) / 2
theta = psi + sg                                      # rad, how much of the 90 degree bend is used
z_joint_bottom = z_joint - half_foot
z_steerer_cut = z_joint_bottom - steerer_trim_margin  # trim the steerer here
alpha = math.atan2(rake, axle_to_crown + z_joint)     # rad, blade angle to the steerer (side view)
v_tangent = (v_joint - R * math.sin(sg) - R * math.sin(psi)) / math.cos(sg)   # along the leg: axle level to start of bend
leg_needed = v_tangent - axle_beyond_tip              # blade tip to start of bend
leg_supplied = blade_len - R
tip_cut = leg_supplied - leg_needed
cut_taper = max(0.0, tip_cut - tip_straight)
d_tip_cut = d_tip + cut_taper * (D - d_tip) / taper_len
tip_straight_left = max(0.0, tip_straight - max(tip_cut, 0.0))
taper_left = taper_len - cut_taper

# clearances (analytic; FreeCAD measures the real 3D ones)
h_cut = axle_to_crown + z_steerer_cut
y_near = min(r_base, rake)
tyre_to_steerer = math.hypot(rake - y_near, h_cut) - tyre_radius
guard_outer = tyre_radius + mudguard_gap + mudguard_thickness
trail = (tyre_radius * math.cos(math.radians(head_angle)) - rake) / math.sin(math.radians(head_angle))
steerer_above = steerer_total - steerer_below_seat


def blade_dia(tl):                                    # blade OD at distance tl along the leg from axle level
    q = tl - axle_beyond_tip
    if q < tip_straight_left:
        return d_tip_cut
    if q < tip_straight_left + taper_left:
        return d_tip_cut + (q - tip_straight_left) * (D - d_tip_cut) / taper_left
    return D


def splay_uw(x, tl):                                  # upright blade coordinates -> blade plane, after the splay
    return (s + (x - s) * math.cos(sg) + tl * math.sin(sg), -(x - s) * math.sin(sg) + tl * math.cos(sg))


# rotor: outer face, and the blade's inner surface where the rotor rim passes it
rotor_outer_x = hub_old / 2.0 - rotor_seat + rotor_thickness
_t = rotor_diameter / 2.0
rotor_gap = s + _t * math.sin(sg) - blade_dia(_t) / 2.0 / math.cos(sg) - rotor_outer_x

# IS tab holes in the blade plane frame: b = behind the blade axis, h = up the blade from the axle
_c = (is_r_low ** 2 + is_r_high ** 2 - 51.0 ** 2) / (2 * is_r_low * is_r_high)
_b0 = is_r_low * is_r_high * math.sqrt(1 - _c * _c) / 51.0      # 42.95: both holes this far behind the axle at rotation 0
_a_low = math.asin(_b0 / is_r_low) + math.radians(is_rotation)
_a_high = math.asin(_b0 / is_r_high) + math.radians(is_rotation)
is_holes = [(is_r_low * math.sin(_a_low), is_r_low * math.cos(_a_low)), (is_r_high * math.sin(_a_high), is_r_high * math.cos(_a_high))]
is_reach = [b - blade_dia(h) / 2.0 for b, h in is_holes]          # blade back surface to hole centre
tab_face_x = hub_old / 2.0 - is_face                              # caliper side of the tab
tab_mid_to_blade = s - (tab_face_x + tab_thickness / 2.0)         # tab mid-plane inboard of the blade centreline


def swing(b, h):                                      # (behind, up) at rotation 0 -> with the mount rotated by is_rotation
    r, a = math.hypot(b, h), math.atan2(b, h) + math.radians(is_rotation)
    return (r * math.sin(a), r * math.cos(a))


def tab_outline():                                    # BK1017 photo outline, laid on the IS holes: tall ear low, short ear high
    A, B = TAB_PHOTO["tall_hole"], TAB_PHOTO["short_hole"]
    k = 51.0 / math.hypot(B[0] - A[0], B[1] - A[1])
    e1 = ((B[0] - A[0]) * k / 51.0, (B[1] - A[1]) * k / 51.0)
    e2 = (-e1[1], e1[0])
    (b1, h1), (b2, h2) = is_holes
    f1 = ((b2 - b1) / 51.0, (h2 - h1) / 51.0)
    out = []
    for sign in (1, -1):
        f2 = (-f1[1] * sign, f1[0] * sign)

        def m(q, f2=f2):
            c1 = ((q[0] - A[0]) * e1[0] + (q[1] - A[1]) * e1[1]) * k
            c2 = ((q[0] - A[0]) * e2[0] + (q[1] - A[1]) * e2[1]) * k
            return (b1 + c1 * f1[0] + c2 * f2[0], h1 + c1 * f1[1] + c2 * f2[1])
        out.append(([m(q) for q in TAB_PHOTO["outline"]], [m(q) for q in TAB_PHOTO["base"]]))
    return min(out, key=lambda o: sum(q[0] for q in o[1]))   # the way round that puts the brazing edge at the blade


tab_pts, tab_base = tab_outline()
# how far the brazing edge is inside (+) or short of (-) the blade's back surface, at each end
tab_edge_in = [blade_dia(h) / 2.0 - b for b, h in tab_base]

bk_pts = tab_pts


def blade_back(h, x_face):                            # blade's back surface, mm behind the blade axis line, in the plane x = x_face
    r = blade_dia(h / math.cos(sg)) / 2.0
    e = (s + h * math.tan(sg) - x_face) * math.cos(sg)
    return math.sqrt(r * r - e * e) if abs(e) < r else 0.0


# custom tab: convex outline around the two ears and a straight brazing edge. (b, h) = (behind the blade axis, up the blade)
ctab_h = (max(is_holes[0][1] - ctab_below, axle_beyond_tip + 3.0), is_holes[1][1] + ctab_above + (ctab_tail_len if ctab_tail_root > 0 else 0.0))        # bottom, top of the brazing edge
ctab_blade = [(blade_back(h, tab_face_x), blade_back(h, tab_face_x + tab_thickness)) for h in ctab_h]  # blade surface at the (caliper face, outer face)
ctab_base = [(min(q) - ctab_file_margin, h) for q, h in zip(ctab_blade, ctab_h)]
ctab_cover = [tab_face_x - (s + h * math.tan(sg) - blade_dia(h / math.cos(sg)) / 2.0 / math.cos(sg)) for h in ctab_h]   # blade's inner edge inboard of the caliper face


def custom_tab():
    P_bot, P_top = ctab_base
    C1, C2 = is_holes
    r = ctab_ear_radius

    def tangent(P, C, left):                          # tangent point on the ear from P; left = ear centre on the left of P -> T
        d, a = math.hypot(C[0] - P[0], C[1] - P[1]), math.atan2(P[1] - C[1], P[0] - C[0])
        f = math.acos(r / d)
        for sgn in (1, -1):
            T = (C[0] + r * math.cos(a + sgn * f), C[1] + r * math.sin(a + sgn * f))
            if (((T[0] - P[0]) * (C[1] - P[1]) - (T[1] - P[1]) * (C[0] - P[0])) > 0) == left:
                return T
    tail = []
    Q = P_top
    if ctab_tail_root > 0:                            # tail: from Q (where the old square end was) down to a thin tip at the top of the edge
        le = math.hypot(P_top[0] - P_bot[0], P_top[1] - P_bot[1])
        u = ((P_top[0] - P_bot[0]) / le, (P_top[1] - P_bot[1]) / le)
        no = (u[1], -u[0])                            # away from the blade
        Q = (P_top[0] + ctab_file_margin * no[0], P_top[1] + ctab_file_margin * no[1])   # blunt tip: just the filing margin high
        tail = [("line", Q, P_top)]
    T1a, T2b = tangent(P_bot, C1, True), tangent(Q, C2, False)
    L = math.hypot(C2[0] - C1[0], C2[1] - C1[1])
    n = ((C2[1] - C1[1]) / L, -(C2[0] - C1[0]) / L)   # outward normal of the edge joining the two ears
    T1b, T2a = (C1[0] + r * n[0], C1[1] + r * n[1]), (C2[0] + r * n[0], C2[1] + r * n[1])
    # counter-clockwise, seen from the left side of the bike (behind = right, up = up)
    segs = [("line", P_top, P_bot), ("line", P_bot, T1a), ("arc", C1, T1a, T1b), ("line", T1b, T2a), ("arc", C2, T2a, T2b), ("line", T2b, Q)] + tail
    Rs = ctab_scallop_radius
    if Rs > 0:                                        # scallop circle touches both ear circles from outside: smooth S-curve, no corner
        w = math.sqrt((Rs + r) ** 2 - (L / 2.0) ** 2)
        Cs = ((C1[0] + C2[0]) / 2.0 + n[0] * w, (C1[1] + C2[1]) / 2.0 + n[1] * w)
        S1 = (C1[0] + r * (Cs[0] - C1[0]) / (Rs + r), C1[1] + r * (Cs[1] - C1[1]) / (Rs + r))
        S2 = (C2[0] + r * (Cs[0] - C2[0]) / (Rs + r), C2[1] + r * (Cs[1] - C2[1]) / (Rs + r))
        segs = [("line", P_top, P_bot), ("line", P_bot, T1a), ("arc", C1, T1a, S1), ("scallop", Cs, S1, S2), ("arc", C2, S2, T2b), ("line", T2b, Q)] + tail
    poly = []
    for sg_ in segs:
        if sg_[0] == "line":
            poly.append(sg_[1])
        elif sg_[0] == "scallop":                     # runs clockwise about its own centre
            c, a0, a1 = sg_[1], math.atan2(sg_[2][1] - sg_[1][1], sg_[2][0] - sg_[1][0]), math.atan2(sg_[3][1] - sg_[1][1], sg_[3][0] - sg_[1][0])
            if a1 > a0:
                a1 -= 2 * math.pi
            poly += [(c[0] + Rs * math.cos(a0 + (a1 - a0) * i / 24.0), c[1] + Rs * math.sin(a0 + (a1 - a0) * i / 24.0)) for i in range(1, 24)]
        else:
            c, a0, a1 = sg_[1], math.atan2(sg_[2][1] - sg_[1][1], sg_[2][0] - sg_[1][0]), math.atan2(sg_[3][1] - sg_[1][1], sg_[3][0] - sg_[1][0])
            if a1 < a0:
                a1 += 2 * math.pi
            poly += [(c[0] + r * math.cos(a0 + (a1 - a0) * i / 24.0), c[1] + r * math.sin(a0 + (a1 - a0) * i / 24.0)) for i in range(25)]
    return segs, poly


ctab_segs, ctab_poly = custom_tab()
_n = len(ctab_poly)
ctab_convex = all(((ctab_poly[(i + 1) % _n][0] - ctab_poly[i][0]) * (ctab_poly[(i + 2) % _n][1] - ctab_poly[(i + 1) % _n][1])
                   - (ctab_poly[(i + 1) % _n][1] - ctab_poly[i][1]) * (ctab_poly[(i + 2) % _n][0] - ctab_poly[(i + 1) % _n][0])) > -1e-6 for i in range(_n))
ctab_web = min(q[0] - blade_back(q[1], tab_face_x + tab_thickness) for q in ctab_poly if is_holes[0][1] + 4 < q[1] < is_holes[1][1] - 4 and q[0] > 12)   # narrowest tab left between the cut-out and the blade
ctab_edge_len = math.hypot(ctab_base[1][0] - ctab_base[0][0], ctab_base[1][1] - ctab_base[0][1])
_ex = ((ctab_base[0][0] - ctab_base[1][0]) / ctab_edge_len, (ctab_base[0][1] - ctab_base[1][1]) / ctab_edge_len)   # along the edge, top -> bottom


def ctab_xy(p):                                       # (b, h) -> flat part coordinates: origin = top of the brazing edge, x along the edge
    d = (p[0] - ctab_base[1][0], p[1] - ctab_base[1][1])
    return (d[0] * _ex[0] + d[1] * _ex[1], -d[0] * _ex[1] + d[1] * _ex[0])


ctab_hole_off = [ctab_xy(q)[1] for q in is_holes]                      # hole centre to the brazing edge as cut (lower, upper)
ctab_area = abs(sum(ctab_poly[i][0] * ctab_poly[(i + 1) % _n][1] - ctab_poly[(i + 1) % _n][0] * ctab_poly[i][1] for i in range(_n))) / 2.0
ctab_mass = (ctab_area - 2 * math.pi * (ctab_hole_dia / 2) ** 2) * tab_thickness * 7.85e-3
# straight cut edge against the real (slightly curved) blade surface line, worst case over the length
ctab_edge_dev = max(abs((ctab_base[0][0] + (ctab_base[1][0] - ctab_base[0][0]) * i / 20.0) + ctab_file_margin
                        - min(blade_back(ctab_h[0] + (ctab_h[1] - ctab_h[0]) * i / 20.0, tab_face_x), blade_back(ctab_h[0] + (ctab_h[1] - ctab_h[0]) * i / 20.0, tab_face_x + tab_thickness))) for i in range(21))
if tab_kind == "custom":
    tab_pts = ctab_poly

# caliper body (box) and post mount bolts, in (behind, up), before the swing
cal_box = [(pm_face, pm_low + 5), (pm_face + caliper_depth, pm_low + 5), (pm_face + caliper_depth, pm_low + pm_spacing - 5), (pm_face, pm_low + pm_spacing - 5)]
pm_bolts = [(pm_face, pm_low), (pm_face, pm_low + pm_spacing)]
rotor_mid_x = rotor_outer_x - rotor_thickness / 2.0
cal_r_min = min(math.hypot(b, h) for b, h in cal_box + [(pm_face, pm_low + pm_spacing / 2)])
r_fl, r_rim = flange_left_pcd / 2.0, rim_erd / 2.0
spoke_x = lambda r: flange_left_offset * (1 - (r - r_fl) / (r_rim - r_fl))      # disc side spokes, distance from the wheel centre plane
spoke_gap = (rotor_mid_x - caliper_inboard) - (spoke_x(cal_r_min) + spoke_allowance)
caliper_to_blade = min(b for b, h in [swing(*q) for q in cal_box]) - D / 2.0

# lamp + mudguard
lamp_fwd, lamp_up = LAMP_MOUNTS[lamp_mount]
lamp_hole_z = -lamp_hole_below_seat
lamp_screw = (r_base + lamp_boss_proud + lamp_fwd, lamp_hole_z + lamp_up)     # (y, z)
lamp_axis_z = lamp_screw[1] + lamp_axis_above_screw
lamp_back_y = lamp_screw[0] - lamp_len / 2.0
lamp_to_headtube = lamp_back_y - 23.5
guard_top_at_steerer = math.sqrt(guard_outer ** 2 - rake ** 2) - axle_to_crown   # z of the mudguard's outer skin under the steerer axis
guard_spacer = z_steerer_cut - guard_top_at_steerer
guard_boss_from_axle_deg = math.degrees(math.atan2(rake, axle_to_crown + z_steerer_cut))

# toe overlap, in the horizontal plane at pedal height with the crank forward. Wheel swings about the steering axis.
ha = math.radians(head_angle)
fc_h = math.sqrt(front_centre ** 2 - bb_drop ** 2)                    # BB to front axle, horizontal
pivot_behind_axle = rake / math.sin(ha) - bb_drop / math.tan(ha)      # steering axis at pedal height
toe_from_pivot = math.hypot(fc_h - pivot_behind_axle - crank - toe_ahead, toe_lateral)


def _reach(radius, half_width):
    return math.hypot(math.sqrt(radius ** 2 - bb_drop ** 2) - pivot_behind_axle, half_width)


toe_to_tyre = toe_from_pivot - _reach(tyre_radius, tyre_width / 2.0)
toe_to_guard = toe_from_pivot - _reach(guard_outer, mudguard_width / 2.0)


def report():
    L = []
    L.append("=== unicrown fork, blade %s ===" % blade)
    L.append("blade centres at the dropouts      %.1f mm (%.0f hub + %.0f dropout + 2 x %.1f offset), splay %.1f deg" % (2 * s, hub_old, dropout_thickness, blade_offset, blade_splay))
    L.append("bend used                          %.1f of 90 deg  (arc length %.1f mm from the start of the bend)" % (math.degrees(theta), R * theta))
    L.append("blade angle to steerer (side view) %.2f deg  -> rake %.0f" % (math.degrees(alpha), rake))
    L.append("straight leg, tip to start of bend %.1f mm  (supplied %.1f)" % (leg_needed, leg_supplied))
    if tip_cut >= 0:
        L.append("CUT OFF THE TIP                    %.1f mm  -> tip OD %.1f mm (SON tab is 16)" % (tip_cut, d_tip_cut))
    else:
        L.append("!! BLADE TOO SHORT by %.1f mm" % (-tip_cut))
    L.append("blade joint on steerer             z = %.1f to %.1f mm below the crown race seat" % (-(z_joint + half_foot), -z_joint_bottom))
    L.append("TRIM STEERER BOTTOM to             %.1f mm below the seat (cut off %.1f of the %.1f)" % (-z_steerer_cut, steerer_below_seat + z_steerer_cut, steerer_below_seat))
    if -z_steerer_cut > steerer_below_seat:
        L.append("!! joint needs more steerer below the seat than there is")
    L.append("steerer above the seat             %.1f mm, needed %.0f -> %.1f spare" % (steerer_above, steerer_above_needed, steerer_above - steerer_above_needed))
    L.append("tyre to steerer bottom             %.1f mm  (mudguard needs %.1f: gap %.0f + %.0f thick)" % (tyre_to_steerer, mudguard_gap + mudguard_thickness, mudguard_gap, mudguard_thickness))
    L.append("trail                              %.1f mm (head angle %.1f)" % (trail, head_angle))
    L.append("rotor to left blade                %.1f mm  (want %.0f)%s" % (rotor_gap, min_rotor_gap, "" if rotor_gap >= min_rotor_gap else "   !! TOO CLOSE"))
    L.append("IS tab holes (rotation %+.0f deg)    lower %.1f behind / %.1f up, upper %.1f behind / %.1f up the blade axis" % (is_rotation, is_holes[0][0], is_holes[0][1], is_holes[1][0], is_holes[1][1]))
    L.append("tab must reach, blade to hole      lower %.1f, upper %.1f mm  (BK1017: tall ear ~%.0f at the bottom, short ear ~%.0f at the top -> file off ~%.0f)" % (is_reach[0], is_reach[1], tab_reach[1], tab_reach[0], min(tab_reach[1] - is_reach[0], tab_reach[0] - is_reach[1])))
    L.append("BK1017 outline on those holes      brazing edge is %.1f mm (bottom) and %.1f mm (top) inside the blade surface = what to file off" % (tab_edge_in[0], tab_edge_in[1]))
    L.append("CUSTOM TAB (fork_tab_custom.dxf)   %.0f mm steel, 2 holes %.1f at 51.0 centres, ears R%.0f, brazing edge %.1f mm long, %.0f x %.0f mm overall, ~%.0f g, narrowest web between the ears' cut-out and the blade %.1f mm%s" % (
        tab_thickness, ctab_hole_dia, ctab_ear_radius, ctab_edge_len, max(ctab_xy(q)[0] for q in ctab_poly) - min(ctab_xy(q)[0] for q in ctab_poly), max(ctab_xy(q)[1] for q in ctab_poly), ctab_mass, ctab_web, "" if (ctab_convex or ctab_scallop_radius > 0) else "  !! outline check failed"))
    L.append("  hole centre to the edge as cut   lower %.1f, upper %.1f mm. Edge runs from %.1f to %.1f mm up the blade from the axle" % (ctab_hole_off[0], ctab_hole_off[1], ctab_h[0], ctab_h[1]))
    L.append("  to file off the edge             caliper face side %.1f mm (= the margin), outer face side %.1f (bottom) to %.1f (top): the edge ends up bevelled to the blade. straight cut vs blade: within %.1f mm" % (
        ctab_file_margin, ctab_blade[0][1] - ctab_blade[0][0] + ctab_file_margin, ctab_blade[1][1] - ctab_blade[1][0] + ctab_file_margin, ctab_edge_dev))
    L.append("  blade behind the tab             blade's inner edge is %.1f (bottom) / %.1f (top) mm inboard of the caliper face: must stay > 0 or the tab hangs off the blade%s" % (
        ctab_cover[0], ctab_cover[1], "" if min(ctab_cover) > 1 else "  !! CHECK"))
    L.append("caliper (RX4+ PM, rough box)       %.1f mm to the blade, %.1f mm to the disc side spokes (+-3, drawing-scaled)%s" % (caliper_to_blade, spoke_gap, "" if spoke_gap > 0 else "  !! CHECK"))
    L.append("lamp: M6 hole through the steerer  %.0f mm below the seat, front to back. SON %s mount (%.0f x %.0f): lamp %.1f mm in front of the lower cup, %.1f of the head tube" % (lamp_hole_below_seat, lamp_mount, lamp_fwd, lamp_up, lamp_back_y - cup_radius, lamp_to_headtube))
    L.append("mudguard: plug in the steerer end  M5 in the middle, %.1f mm spacer to the mudguard, hole in the mudguard %.1f deg behind the top of the wheel" % (guard_spacer, guard_boss_from_axle_deg))
    L.append("toe (shoe %.0f ahead of pedal, %.0f out) %.1f mm to the tyre, %.1f mm to the mudguard%s" % (toe_ahead, toe_lateral, toe_to_tyre, toe_to_guard, "" if toe_to_guard > 0 else "  -> toe overlap with the mudguard"))
    L.append("tab %.0f thick, mid-plane             %.1f mm inboard of the blade centreline (blade radius there ~%.0f)" % (tab_thickness, tab_mid_to_blade, blade_dia(50) / 2))
    return L


for line in report():
    print(line)

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = os.getcwd()

try:
    import FreeCAD as App
    import Part
    from FreeCAD import Base
    IN_FREECAD = True
except ImportError:
    IN_FREECAD = False


# ============================== 2D DRAWING (plain python) ==============================

def draw_png(path):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Polygon

    ca, sa = math.cos(alpha), math.sin(alpha)
    zf = lambda v: -axle_to_crown + v * ca            # blade-plane v -> z
    yf = lambda v: rake - v * sa                      # blade-plane v -> y

    dia = blade_dia

    vs = np.linspace(axle_beyond_tip, v_tangent, 60)
    ph = np.linspace(0, theta, 40)
    cu, cv = s - R, v_tangent                         # bend centre
    inner = [(s - dia(v) / 2, v) for v in vs] + [(cu + (R - D / 2) * math.cos(p), cv + (R - D / 2) * math.sin(p)) for p in ph]
    outer = [(s + dia(v) / 2, v) for v in vs] + [(cu + (R + D / 2) * math.cos(p), cv + (R + D / 2) * math.sin(p)) for p in ph]
    outline = [splay_uw(x, tl) for x, tl in inner + outer[::-1]]
    ghost_ph = np.linspace(theta, math.pi / 2, 20)
    ghost = [splay_uw(cu + R * math.cos(p), cv + R * math.sin(p)) for p in ghost_ph]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 12.5))

    # ---------- front view ----------
    for sign in (1, -1):
        a1.add_patch(Polygon([(sign * u, zf(v)) for u, v in outline], closed=True, fc="#c9d6e8", ec="k", lw=1))
        a1.plot([sign * u for u, v in ghost], [zf(v) for u, v in ghost], "k:", lw=1)
        a1.add_patch(Rectangle((sign * s_drop - dropout_thickness / 2, -axle_to_crown - 14), dropout_thickness, 14 + axle_beyond_tip + 10, fc="#888", ec="k", zorder=3))
        a1.plot([sign * splay_uw(s, axle_beyond_tip)[0], sign * splay_uw(s, v_tangent)[0]], [zf(axle_beyond_tip), zf(v_tangent)], "k-.", lw=0.5)
    # rotor + IS tab, left side of the bike (drawn at -x)
    a1.add_patch(Rectangle((-rotor_outer_x, -axle_to_crown - rotor_diameter / 2), rotor_thickness, rotor_diameter, fc="#999", ec="k", lw=0.5, zorder=2))
    a1.add_patch(Rectangle((-tab_face_x - tab_thickness, zf(is_holes[0][1] - 10)), tab_thickness, (is_holes[1][1] - is_holes[0][1] + 20) * ca, fc="#d2691e", ec="k", lw=0.5, zorder=5))
    a1.text(-s - 22, zf(is_holes[1][1] + 14), "IS tab", fontsize=8, ha="right", color="#d2691e")
    a1.text(-rotor_outer_x + 6, -axle_to_crown + 60, "rotor\n%.1f to blade" % rotor_gap, fontsize=8)
    for sign, off in ((-1, flange_left_offset), (1, 25.0)):
        a1.plot([sign * off, 0], [-axle_to_crown + r_fl, -axle_to_crown + r_rim], color="#777", lw=0.8)
    ch = [swing(*q)[1] for q in cal_box]
    a1.add_patch(Rectangle((-rotor_mid_x - caliper_outboard, zf(min(ch))), caliper_inboard + caliper_outboard, (max(ch) - min(ch)) * ca, fc="#cc2222", ec="k", lw=0.5, alpha=0.5, zorder=6))
    a1.text(-rotor_mid_x + caliper_inboard + 3, zf(max(ch)) + 4, "caliper %.1f to spokes" % spoke_gap, fontsize=7, color="#cc2222")
    a1.add_patch(Circle((0, lamp_hole_z), 3, fc="k", zorder=6))
    a1.add_patch(Rectangle((-lamp_dia / 2, lamp_axis_z - lamp_dia / 2), lamp_dia, lamp_dia, fc="#f4e27a", ec="k", lw=0.8, alpha=0.6, zorder=7))
    a1.add_patch(Rectangle((-r_base, -steerer_below_seat), 2 * r_base, steerer_below_seat + z_steerer_cut, fc="none", ec="r", ls="--", zorder=4))
    a1.add_patch(Rectangle((-r_base, z_steerer_cut), 2 * r_base, -z_steerer_cut, fc="#e8d9b0", ec="k", zorder=4))
    a1.add_patch(Rectangle((-16.5, 0), 33, 8, fc="#e8d9b0", ec="k", zorder=4))
    a1.add_patch(Polygon([(-16.5, 8), (16.5, 8), (14.3, 45), (-14.3, 45)], fc="#e8d9b0", ec="k", zorder=4))
    a1.add_patch(Rectangle((-14.3, 45), 28.6, 35, fc="#e8d9b0", ec="k", zorder=4))
    a1.plot([-30, 30], [0, 0], "r-", lw=1.2, zorder=5)
    a1.text(32, 0, "crown race seat (z = 0)", color="r", va="center", fontsize=8)
    zt = -axle_to_crown + tyre_radius
    a1.add_patch(Circle((0, zt - tyre_width / 2), tyre_width / 2, fc="#444", ec="k", zorder=2))
    rm = mudguard_section_radius
    gp = np.linspace(-math.asin(mudguard_width / 2 / rm), math.asin(mudguard_width / 2 / rm), 40)
    ztop = -axle_to_crown + guard_outer
    a1.plot([rm * math.sin(p) for p in gp], [ztop - rm + rm * math.cos(p) for p in gp], color="#b8860b", lw=2.5, zorder=3)
    a1.plot([-hub_old / 2, hub_old / 2], [-axle_to_crown] * 2, "k-", lw=3)
    a1.annotate("", (-s, -axle_to_crown - 25), (s, -axle_to_crown - 25), arrowprops=dict(arrowstyle="<->"))
    a1.text(0, -axle_to_crown - 33, "%.0f blade centres" % (2 * s), ha="center", fontsize=8)
    a1.text(s + 20, zf(v_tangent), "start of bend\n(%.0f from tip)" % leg_needed, fontsize=8, va="center")
    a1.text(r_base + 30, z_joint - 22, "bend cut at %.1f deg" % math.degrees(theta), fontsize=8)
    a1.text(-r_base - 6, (z_steerer_cut - steerer_below_seat) / 2, "trim", color="r", ha="right", fontsize=8)
    a1.set_title("front view")
    a1.set_xlim(-140, 190)
    a1.set_ylim(-axle_to_crown - 45, 140)
    a1.set_aspect("equal")
    a1.grid(alpha=0.2)

    # ---------- side view ----------
    a2.add_patch(Rectangle((-r_base, z_steerer_cut), 2 * r_base, -z_steerer_cut, fc="#e8d9b0", ec="k", zorder=4))
    a2.add_patch(Rectangle((-r_base, -steerer_below_seat), 2 * r_base, steerer_below_seat + z_steerer_cut, fc="none", ec="r", ls="--", zorder=4))
    a2.add_patch(Rectangle((-16.5, 0), 33, 8, fc="#e8d9b0", ec="k", zorder=4))
    a2.add_patch(Polygon([(-16.5, 8), (16.5, 8), (14.3, 45), (-14.3, 45)], fc="#e8d9b0", ec="k", zorder=4))
    a2.add_patch(Rectangle((-14.3, 45), 28.6, 35, fc="#e8d9b0", ec="k", zorder=4))
    vv = list(vs) + [v_joint]
    n = (ca, sa)                                       # normal to the blade axis in the y-z plane
    side = [(yf(v) + n[0] * dia(v) / 2, zf(v) + n[1] * dia(v) / 2) for v in vv] + [(yf(v) - n[0] * dia(v) / 2, zf(v) - n[1] * dia(v) / 2) for v in vv[::-1]]
    a2.add_patch(Polygon(side, closed=True, fc="#c9d6e8", ec="k", lw=1, zorder=3))
    a2.plot([yf(0), yf(v_joint + 40)], [zf(0), zf(v_joint + 40)], "k-.", lw=0.5)
    a2.plot([0, 0], [-axle_to_crown - 20, 85], "k-.", lw=0.5)
    ang = np.linspace(math.radians(20), math.radians(160), 200)
    a2.plot([rake + tyre_radius * math.cos(t) for t in ang], [-axle_to_crown + tyre_radius * math.sin(t) for t in ang], color="#444", lw=3)
    a2.plot([rake + guard_outer * math.cos(t) for t in ang], [-axle_to_crown + guard_outer * math.sin(t) for t in ang], color="#b8860b", lw=1.5)
    a2.plot([rake + rotor_diameter / 2 * math.cos(t) for t in np.linspace(0, 2 * math.pi, 100)], [-axle_to_crown + rotor_diameter / 2 * math.sin(t) for t in np.linspace(0, 2 * math.pi, 100)], color="#999", lw=1)
    a2.plot(rake, -axle_to_crown, "ko")
    back = lambda b, h: (yf(h) - b * ca, zf(h) - b * sa)             # b behind the blade axis, h up the blade
    a2.add_patch(Polygon([back(b, h) for b, h in tab_pts], closed=True, fc="#d2691e", ec="k", lw=0.8, zorder=2))
    a2.add_patch(Polygon([back(*swing(b, h)) for b, h in cal_box], closed=True, fc="#cc2222", ec="k", lw=0.8, alpha=0.6, zorder=6))
    for b, h in pm_bolts:
        a2.plot(*back(*swing(b, h)), marker="+", color="k", ms=7, zorder=7)
    cb = back(*swing(pm_face + caliper_depth + 4, pm_low + pm_spacing / 2))
    a2.text(cb[0] - 4, cb[1], "RX4+\n(rough)", fontsize=7, ha="right", va="center", color="#cc2222")
    a2.plot([-r_base, r_base + lamp_boss_proud], [lamp_hole_z] * 2, "k-", lw=2.5, zorder=7)
    a2.plot([r_base + lamp_boss_proud, lamp_screw[0], lamp_screw[0]], [lamp_hole_z, lamp_hole_z, lamp_screw[1]], color="#555", lw=3, zorder=7)
    a2.add_patch(Rectangle((lamp_back_y, lamp_axis_z - lamp_dia / 2), lamp_len, lamp_dia, fc="#f4e27a", ec="k", lw=0.8, zorder=7))
    a2.text(lamp_back_y + lamp_len + 4, lamp_axis_z, "Ladelux\n(size assumed)", fontsize=7, va="center")
    a2.add_patch(Rectangle((-cup_radius, cup_bottom), 2 * cup_radius, cup_height, fc="#cc2222", ec="k", lw=0.8, alpha=0.5, zorder=5))
    a2.add_patch(Rectangle((-r_base + steerer_base_wall, z_steerer_cut), 2 * (r_base - steerer_base_wall), plug_thickness, fc="#333", ec="k", lw=0.5, zorder=6))
    a2.plot([0, 0], [z_steerer_cut, guard_top_at_steerer], color="#333", lw=3, zorder=6)
    for b, h in is_holes:
        a2.add_patch(Circle(back(b, h), 3.1, fc="w", ec="k", lw=0.8, zorder=6))
    kb, kh = 70.0, 50.0                                               # SRAM caliper keep-clear circle, dia 60
    kr, ka = math.hypot(kb, kh), math.atan2(kb, kh) + math.radians(is_rotation)
    a2.add_patch(Circle(back(kr * math.sin(ka), kr * math.cos(ka)), 30, fc="none", ec="#d2691e", ls="--", lw=0.8, zorder=6))
    a2.text(back(kr * math.sin(ka), kr * math.cos(ka))[0] - 34, back(kr * math.sin(ka), kr * math.cos(ka))[1] + 6, "caliper\nzone", fontsize=7, ha="right", color="#d2691e")
    a2.plot([-30, 30], [0, 0], "r-", lw=1.2, zorder=5)
    a2.annotate("", (0, -axle_to_crown - 12), (rake, -axle_to_crown - 12), arrowprops=dict(arrowstyle="<->"))
    a2.text(rake / 2, -axle_to_crown - 24, "rake %.0f" % rake, ha="center", fontsize=8)
    a2.annotate("", (-60, 0), (-60, -axle_to_crown), arrowprops=dict(arrowstyle="<->"))
    a2.text(-64, -axle_to_crown / 2, "axle to crown %.0f" % axle_to_crown, rotation=90, va="center", ha="right", fontsize=8)
    a2.text(yf(v_joint / 2) + 22, zf(v_joint / 2), "%.2f deg" % math.degrees(alpha), fontsize=8)
    a2.set_title("side view (front of bike to the right)")
    a2.set_xlim(-170, 190)
    a2.set_ylim(-axle_to_crown - 45, 140)
    a2.set_aspect("equal")
    a2.grid(alpha=0.2)

    fig.text(0.08, 0.015, "\n".join(report()), ha="left", va="bottom", family="monospace", fontsize=8)
    fig.subplots_adjust(bottom=0.29, top=0.96, left=0.04, right=0.98)
    fig.savefig(path, dpi=130)
    print("wrote", path)


def write_dxf(path):                                  # flat part, mm. R12 DXF: lines + arcs (closed outline) + 2 circles
    E = []
    for sg_ in ctab_segs:
        if sg_[0] == "line":
            (x1, y1), (x2, y2) = ctab_xy(sg_[1]), ctab_xy(sg_[2])
            E += ["0", "LINE", "8", "0", "10", "%.4f" % x1, "20", "%.4f" % y1, "30", "0.0", "11", "%.4f" % x2, "21", "%.4f" % y2, "31", "0.0"]
        else:
            c, p0, p1 = ctab_xy(sg_[1]), ctab_xy(sg_[2]), ctab_xy(sg_[3])
            if sg_[0] == "scallop":                   # DXF arcs are counter-clockwise: swap the ends
                p0, p1 = p1, p0
            E += ["0", "ARC", "8", "0", "10", "%.4f" % c[0], "20", "%.4f" % c[1], "30", "0.0", "40", "%.4f" % (ctab_scallop_radius if sg_[0] == "scallop" else ctab_ear_radius),
                  "50", "%.4f" % (math.degrees(math.atan2(p0[1] - c[1], p0[0] - c[0])) % 360), "51", "%.4f" % (math.degrees(math.atan2(p1[1] - c[1], p1[0] - c[0])) % 360)]
    for q in is_holes:
        c = ctab_xy(q)
        E += ["0", "CIRCLE", "8", "0", "10", "%.4f" % c[0], "20", "%.4f" % c[1], "30", "0.0", "40", "%.4f" % (ctab_hole_dia / 2.0)]
    head = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4", "9", "$MEASUREMENT", "70", "1", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    with open(path, "w") as fh:
        fh.write("\n".join(head + E + ["0", "ENDSEC", "0", "EOF"]) + "\n")
    ax = ctab_xy((0.0, 0.0))
    print("wrote %s  (mm; origin = top end of the brazing edge, x along the edge; the axle would be at x %.2f, y %.2f)" % (path, ax[0], ax[1]))


def draw_tab_template(path):                          # A4, 1:1. Print at 100 %, cut out, hold against the fork.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle, Arc

    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
    ox, oy = 62.0, 150.0                              # axle on the page
    P = lambda q: (ox + q[0], oy + q[1])              # view from the left side of the bike: behind = right, up the blade = up
    hs = [axle_beyond_tip + i * (125.0 - axle_beyond_tip) / 40.0 for i in range(41)]
    ax.add_patch(Polygon([P((-blade_dia(h) / 2, h)) for h in hs] + [P((blade_dia(h) / 2, h)) for h in hs[::-1]], closed=True, fc="#dde6f2", ec="#555", lw=0.6))
    ax.plot([ox, ox], [oy - 22, oy + 130], color="#555", lw=0.4, ls="-.")
    ax.add_patch(Circle((ox, oy), 13, fc="#eee", ec="#555", lw=0.6))
    ax.add_patch(Polygon([P((-8, 0)), P((8, 0)), P((8, axle_beyond_tip + 10)), P((-8, axle_beyond_tip + 10))], closed=True, fc="#eee", ec="#555", lw=0.6, ls=":"))
    ax.plot([ox - 6, ox + 6], [oy, oy], "k-", lw=0.5); ax.plot([ox, ox], [oy - 6, oy + 6], "k-", lw=0.5)
    ax.text(ox - 16, oy - 4, "axle", fontsize=7, ha="right")
    ax.text(ox - 15, oy + 112, "blade\n(front of bike\nthis way <-)", fontsize=7, ha="right", va="center")
    for rr in (is_r_low, is_r_high):
        ax.add_patch(Arc((ox, oy), 2 * rr, 2 * rr, theta1=20, theta2=88, color="#999", lw=0.4, ls="--"))
        ax.text(ox + rr * math.cos(math.radians(22)) + 1, oy + rr * math.sin(math.radians(22)), "R %.1f from the axle" % rr, fontsize=6, color="#777")
    ax.add_patch(Polygon([P(q) for q in ctab_poly], closed=True, fc="#f3c9a5", ec="k", lw=0.8, alpha=0.75))
    for name, q in zip(("lower", "upper"), is_holes):
        ax.add_patch(Circle(P(q), ctab_hole_dia / 2, fc="w", ec="k", lw=0.8))
        ax.plot([P(q)[0] - 5, P(q)[0] + 5], [P(q)[1]] * 2, "k-", lw=0.3); ax.plot([P(q)[0]] * 2, [P(q)[1] - 5, P(q)[1] + 5], "k-", lw=0.3)
        ax.text(P(q)[0] + 11, P(q)[1], "%s hole, dia %.1f\n%.1f behind the blade axis\n%.1f up from the axle" % (name, ctab_hole_dia, q[0], q[1]), fontsize=6.5, va="center")
    ax.plot([P(is_holes[0])[0], P(is_holes[1])[0]], [P(is_holes[0])[1], P(is_holes[1])[1]], color="#b00", lw=0.5)
    ax.text((P(is_holes[0])[0] + P(is_holes[1])[0]) / 2 - 2, (P(is_holes[0])[1] + P(is_holes[1])[1]) / 2, "51.0", fontsize=7, color="#b00", ha="right")
    ax.plot([P(ctab_base[0])[0], P(ctab_base[1])[0]], [P(ctab_base[0])[1], P(ctab_base[1])[1]], color="#06c", lw=1.6)
    ax.text(P(ctab_base[1])[0] + 30, P(ctab_base[1])[1] - 8, "brazing edge as cut (%.1f long): %.0f mm inside the blade's surface, file to fit" % (ctab_edge_len, ctab_file_margin), fontsize=6.5, color="#06c")
    ax.plot([130, 180], [262, 262], "k-", lw=1.2); ax.plot([130, 130], [259, 265], "k-", lw=1.2); ax.plot([180, 180], [259, 265], "k-", lw=1.2)
    ax.text(155, 265, "this bar must measure 50 mm (print at 100 %)", fontsize=7, ha="center")
    ax.text(15, 287, "cliquette fork: custom IS brake tab, 160 rotor, left blade", fontsize=11, weight="bold")
    ax.text(15, 281, "1:1, seen from the left side of the bike. Blade %s, splay %.1f deg, IS mount rotated %+.0f deg, tab %.0f mm thick." % (blade, blade_splay, is_rotation, tab_thickness), fontsize=7)
    ax.text(15, 277, "The caliper sits on the FAR face (wheel side), %.0f mm inboard of the dropout's inner face. The blade is drawn at its widest;" % is_face, fontsize=7)
    ax.text(15, 273, "the tab sits inboard of the blade's centre, so its edge meets the blade further forward than the blade outline here.", fontsize=7)
    import textwrap
    lines = [l for l in report() if l.startswith("CUSTOM") or l.startswith("  ") or l.startswith("IS tab holes")]
    ax.text(15, 112, "\n".join("\n".join(textwrap.wrap(l, 118, subsequent_indent="      ")) for l in lines), fontsize=6, family="monospace", va="top")
    # the flat part on its own, as in the DXF
    fx, fy = 100.0, 14.0
    F = lambda q: (fx + ctab_xy(q)[0], fy + ctab_xy(q)[1])
    ax.add_patch(Polygon([F(q) for q in ctab_poly], closed=True, fc="none", ec="k", lw=0.8))
    for q in is_holes:
        ax.add_patch(Circle(F(q), ctab_hole_dia / 2, fc="none", ec="k", lw=0.8))
    ax.text(15, fy + 20, "the part as in fork_tab_custom.dxf, 1:1\nbrazing edge %.1f mm (bottom side here)\nholes %.1f and %.1f mm above it\nlay the cut part on this to check it" % (ctab_edge_len, ctab_hole_off[1], ctab_hole_off[0]), fontsize=7, va="center")
    fig.savefig(path)
    fig.savefig(os.path.splitext(path)[0] + ".png", dpi=150)
    print("wrote", path, "and .png")


# ============================== 3D MODEL (FreeCAD) ==============================

def build_freecad():
    V = Base.Vector
    doc = App.newDocument("fork_unicrown")
    X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    axle = V(0, rake, -axle_to_crown)
    a_deg, t_deg = math.degrees(alpha), math.degrees(theta)

    def place(sh):                                    # blade plane -> fork coordinates
        sh.rotate(V(0, 0, 0), X, a_deg)
        sh.translate(axle)
        return sh

    # ----- right blade, built upright in the blade plane (x across, z up from the axle) -----
    pieces = []
    v = axle_beyond_tip
    if tip_straight_left > 0:
        pieces.append(Part.makeCylinder(d_tip_cut / 2, tip_straight_left, V(s, 0, v), Z))
        v += tip_straight_left
    if taper_left > 0:
        pieces.append(Part.makeCone(d_tip_cut / 2, D / 2, taper_left, V(s, 0, v), Z))
        v += taper_left
    pieces.append(Part.makeCylinder(D / 2, v_tangent - v, V(s, 0, v), Z))
    section = Part.Face(Part.Wire(Part.makeCircle(D / 2, V(s, 0, v_tangent), Z)))
    centre = V(s - R, 0, v_tangent)
    pieces.append(section.revolve(centre, V(0, -1, 0), min(t_deg + 25, 90)))
    blade_r = pieces[0]
    for p in pieces[1:]:
        blade_r = blade_r.fuse(p)
    offcut = section.revolve(centre, V(0, -1, 0), 90).fuse(Part.makeCylinder(D / 2, 10, V(s - R, 0, v_tangent + R), V(-1, 0, 0)))
    offcut = offcut.cut(section.revolve(centre, V(0, -1, 0), t_deg))

    dropout_r = Part.makeBox(dropout_thickness, 16, axle_beyond_tip + 10, V(s_drop - dropout_thickness / 2, -8, 0)).fuse(
        Part.makeCylinder(13, dropout_thickness, V(s_drop - dropout_thickness / 2, 0, 0), X))
    for sh in (blade_r, offcut):
        sh.rotate(V(s, 0, 0), Y, blade_splay)          # splay: lean the top of the leg outward
    place(blade_r); place(offcut); place(dropout_r)

    # ----- IS tab + caliper keep-clear zone, left side, built in the same upright frame (behind = -y) -----
    xt = -tab_face_x - tab_thickness
    (b1, h1), (b2, h2) = is_holes
    pts = [V(xt, -b, h) for b, h in tab_pts]            # custom outline, or the BK1017 one traced from the photo
    tab = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(tab_thickness, 0, 0))
    for b, h in is_holes:
        tab = tab.cut(Part.makeCylinder(3.1, tab_thickness, V(xt, -b, h), X))
    kr, ka = math.hypot(70.0, 50.0), math.atan2(70.0, 50.0) + math.radians(is_rotation)
    caliper_zone = Part.makeCylinder(30, 22, V(-tab_face_x, -kr * math.sin(ka), kr * math.cos(ka)), X)
    cpts = [V(-rotor_mid_x - caliper_outboard, -b, h) for b, h in [swing(*q) for q in cal_box]]
    caliper = Part.Face(Part.makePolygon(cpts + [cpts[0]])).extrude(V(caliper_inboard + caliper_outboard, 0, 0))
    place(tab); place(caliper_zone); place(caliper)

    # ----- steerer -----
    post = Part.makeCylinder(r_base, 400, V(0, 0, -200), Z)          # only used to miter the blades
    steerer = Part.makeCylinder(r_base, -z_steerer_cut, V(0, 0, z_steerer_cut), Z)
    steerer = steerer.fuse(Part.makeCylinder(16.5, 8, V(0, 0, 0), Z))
    steerer = steerer.fuse(Part.makeCone(16.5, 14.3, 37, V(0, 0, 8), Z))
    steerer = steerer.fuse(Part.makeCylinder(14.3, steerer_above_needed - 45, V(0, 0, 45), Z))
    trimmed = Part.makeCylinder(r_base, steerer_below_seat + z_steerer_cut, V(0, 0, -steerer_below_seat), Z)
    spare = Part.makeCylinder(14.3, steerer_above - steerer_above_needed, V(0, 0, steerer_above_needed), Z)

    blade_r = blade_r.cut(post)
    offcut = offcut.cut(post)
    blade_l = blade_r.mirror(V(0, 0, 0), X)
    dropout_l = dropout_r.mirror(V(0, 0, 0), X)

    # ----- headset + head tube (context) -----
    race = Part.makeCylinder(24, 3, V(0, 0, 0), Z).cut(Part.makeCylinder(16.5, 3, V(0, 0, 0), Z))
    cup = Part.makeCylinder(25, 12, V(0, 0, 3), Z).cut(Part.makeCylinder(17, 12, V(0, 0, 3), Z))
    head_tube = Part.makeCylinder(23.5, 130, V(0, 0, 15), Z).cut(Part.makeCylinder(22, 130, V(0, 0, 15), Z))

    # ----- wheel, mudguard, rotor -----
    tyre = Part.makeTorus(tyre_radius - tyre_width / 2, tyre_width / 2, axle, X)
    rm = mudguard_section_radius
    shell = Part.makeTorus(guard_outer - rm, rm, axle, X).cut(Part.makeTorus(guard_outer - rm, rm - mudguard_thickness, axle, X))
    half_w = mudguard_width / 2
    sag = rm - math.sqrt(rm * rm - half_w * half_w)
    ring = Part.makeCylinder(guard_outer + 5, mudguard_width, axle - V(half_w, 0, 0), X).cut(
        Part.makeCylinder(guard_outer - sag, mudguard_width, axle - V(half_w, 0, 0), X))
    top = Part.makeBox(200, 900, 500, V(-100, rake - 450, -axle_to_crown + 120))
    mudguard = shell.common(ring).common(top)
    hub = Part.makeCylinder(20, hub_old, axle - V(hub_old / 2, 0, 0), X)
    rotor = Part.makeCylinder(rotor_diameter / 2, rotor_thickness, axle + V(-rotor_outer_x, 0, 0), X).cut(
        Part.makeCylinder(22, rotor_thickness, axle + V(-rotor_outer_x, 0, 0), X))   # sits outboard of the hub's rotor seat
    spokes = Part.makeCone(r_fl, r_rim, flange_left_offset, axle + V(-flange_left_offset - spoke_allowance, 0, 0), X)   # disc side spoke cone
    boss = Part.makeCylinder(7, lamp_boss_proud + 3, V(0, r_base - 3, lamp_hole_z), Y)
    m6 = Part.makeCylinder(3, 2 * r_base + 20, V(0, -r_base - 10, lamp_hole_z), Y)
    steerer = steerer.fuse(boss).cut(m6)
    bracket = Part.makeBox(16, lamp_fwd + 8, 5, V(-8, r_base + lamp_boss_proud, lamp_hole_z - 8)).fuse(
        Part.makeBox(16, 5, lamp_up + 8, V(-8, lamp_screw[0] - 2.5, lamp_hole_z - 8)))
    lamp = Part.makeCylinder(lamp_dia / 2, lamp_len, V(0, lamp_back_y, lamp_axis_z), Y)
    plug = Part.makeCylinder(r_base - steerer_base_wall, plug_thickness, V(0, 0, z_steerer_cut), Z).cut(Part.makeCylinder(2.5, plug_thickness, V(0, 0, z_steerer_cut), Z))
    cup = Part.makeCylinder(cup_radius, cup_height, V(0, 0, cup_bottom), Z).cut(Part.makeCylinder(17, cup_height, V(0, 0, cup_bottom), Z))
    tab_blank = tab
    tab = tab.cut(blade_l).cut(dropout_l)

    def add(name, shape, colour, transparency=0):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        if App.GuiUp:
            o.ViewObject.ShapeColor = colour
            o.ViewObject.Transparency = transparency
        return o

    steel, grey = (0.72, 0.76, 0.82), (0.45, 0.45, 0.45)
    add("Steerer", steerer, (0.85, 0.78, 0.55))
    add("Steerer_to_trim_off", trimmed, (0.9, 0.2, 0.2), 70)
    add("Steerer_spare_length", spare, (0.9, 0.2, 0.2), 70)
    add("Blade_right", blade_r, steel)
    add("Blade_left", blade_l, steel)
    add("Bend_offcut_right", offcut, (0.9, 0.2, 0.2), 75)
    add("Dropout_right", dropout_r, grey)
    add("Dropout_left", dropout_l, grey)
    add("Crown_race", race, (0.1, 0.1, 0.1))
    add("Lower_cup", cup, (0.8, 0.1, 0.1), 40)
    add("Head_tube", head_tube, steel, 70)
    add("Tyre", tyre, (0.15, 0.15, 0.15), 60)
    add("Mudguard", mudguard, (0.8, 0.8, 0.82), 20)
    add("Hub", hub, grey, 50)
    add("Rotor", rotor, (0.6, 0.6, 0.6), 30)
    add("IS_tab", tab, (0.82, 0.41, 0.12))
    add("Caliper_keep_clear", caliper_zone, (0.9, 0.2, 0.2), 80)
    add("Caliper_RX4_rough_box", caliper, (0.8, 0.1, 0.1), 30)
    add("Spokes_disc_side", spokes, (0.6, 0.6, 0.6), 80)
    add("Lamp_bracket_SON_%s" % lamp_mount, bracket, (0.3, 0.3, 0.3))
    add("Lamp_Ladelux_assumed_size", lamp, (0.95, 0.85, 0.3), 30)
    add("Steerer_end_plug_M5", plug, (0.2, 0.2, 0.2))
    doc.recompute()

    def gap(a, b):
        return a.distToShape(b)[0]

    print("--- measured in 3D (0 = touching or overlapping) ---")
    print("tyre     to steerer bottom   %.1f mm" % gap(tyre, steerer))
    print("tyre     to blades           %.1f mm" % min(gap(tyre, blade_r), gap(tyre, blade_l)))
    print("mudguard to steerer bottom   %.1f mm" % gap(mudguard, steerer))
    print("mudguard to blades           %.1f mm" % min(gap(mudguard, blade_r), gap(mudguard, blade_l)))
    print("rotor    to left blade       %.1f mm" % gap(rotor, blade_l))
    print("blade    to lower cup        %.1f mm" % gap(blade_r, cup))
    print("caliper zone to left blade   %.1f mm" % gap(caliper_zone, blade_l))
    print("IS tab   to rotor            %.1f mm" % gap(tab, rotor))
    print("caliper  to left blade       %.1f mm" % gap(caliper, blade_l))
    print("caliper  to disc side spokes %.1f mm" % gap(caliper, spokes))
    print("caliper  to IS tab           %.1f mm  (the adapter has to bridge this)" % gap(caliper, tab))
    print("M6 lamp hole to blades       %.1f mm" % min(gap(m6, blade_r), gap(m6, blade_l)))
    print("lamp     to lower cup        %.1f mm" % gap(lamp, cup))
    print("lamp     to head tube        %.1f mm" % gap(lamp, head_tube))
    print("lamp     to mudguard / tyre  %.1f / %.1f mm" % (gap(lamp, mudguard), gap(lamp, tyre)))
    print("bracket  to lower cup        %.1f mm" % gap(bracket, cup))
    print("plug     to mudguard         %.1f mm" % gap(plug, mudguard))
    print("IS tab   to left dropout     %.1f mm" % gap(tab, dropout_l))
    print("IS tab   to tyre / mudguard  %.1f / %.1f mm" % (gap(tab, tyre), gap(tab, mudguard)))
    print("IS tab   to disc side spokes %.1f mm" % gap(tab, spokes))
    print("IS tab   to hub body         %.1f mm" % gap(tab, hub))
    print("rotor    to left dropout     %.1f mm" % gap(rotor, dropout_l))
    print("tyre     to rotor / caliper  %.1f / %.1f mm" % (gap(tyre, rotor), gap(tyre, caliper)))
    print("mudguard to caliper / lamp bracket %.1f / %.1f mm" % (gap(mudguard, caliper), gap(mudguard, bracket)))
    print("tyre side to blades (lateral room for the mudguard): blade inner faces are %.1f mm apart at the tyre's widest radius, mudguard is %.0f wide" % (
        2 * (s + (tyre_radius - tyre_width / 2) * math.sin(sg) - D / 2), mudguard_width))
    print("IS tab holes                 %.2f mm apart" % math.hypot(is_holes[1][0] - is_holes[0][0], is_holes[1][1] - is_holes[0][1]))
    if tab_kind == "custom":                            # probe lines from the cut brazing edge outwards: the length inside the blade = what to file
        for name, k in (("bottom", 0.03), ("middle", 0.5), ("top", 0.97)):
            b0 = ctab_base[0][0] + (ctab_base[1][0] - ctab_base[0][0]) * k
            h0 = ctab_base[0][1] + (ctab_base[1][1] - ctab_base[0][1]) * k
            inside = []
            for xf in (-tab_face_x - 0.01, -tab_face_x - tab_thickness + 0.01):
                probe = place(Part.makeLine(V(xf, -b0, h0), V(xf, -b0 - 40, h0)))
                inside.append(probe.common(blade_l).Length)
            print("custom tab, %s of the edge: file off %.1f mm at the caliper face, %.1f at the outer face" % (name, inside[0], inside[1]))
        print("custom tab solid: %.0f mm3 = %.0f g before filing" % (tab_blank.Volume, tab_blank.Volume * 7.85e-3))
    print("IS tab overlaps the blade (something to braze to): %s, %.0f mm3 of the blank is inside the blade" % (tab_blank.common(blade_l).Volume > 0, tab_blank.common(blade_l).Volume))
    for name, (b, h) in zip(("lower", "upper"), is_holes):
        hole = place(Part.makeCylinder(3.1, tab_thickness, V(-tab_face_x - tab_thickness, -b, h), X))
        print("IS %s hole: %.1f from the axle, %.1f from the blade surface" % (name, hole.CenterOfMass.distanceToLine(axle, X), gap(hole, blade_l) + 3.1))
    print("blade joint: both blades are solid and valid: %s" % (blade_r.isValid() and blade_l.isValid()))

    out = os.path.join(HERE, "fork_unicrown.FCStd")
    doc.saveAs(out)
    print("saved", out)
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")


if os.environ.get("FORK_NO_OUTPUT"):                  # imported by fork_tab_strength.py: numbers only, write nothing
    pass
elif IN_FREECAD:
    build_freecad()
else:
    draw_png(os.path.join(HERE, "fork_unicrown.png"))
    write_dxf(os.path.join(HERE, "fork_tab_custom.dxf"))
    draw_tab_template(os.path.join(HERE, "fork_tab_custom.pdf"))
