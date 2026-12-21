"""
cliquette - the unicrown fork rebuilt as a native SolveSpace model.

    python3 fork_unicrown_slvs.py        -> writes fork_unicrown.slvs (open it in SolveSpace 3.x)

Same numbers as fork_unicrown.py (it imports them), so change the parameters there and run this again.
Every part is a real SolveSpace sketch + extrude / lathe / revolve group. Parts are combined as "assemble", so
the blades are NOT mitered to the steerer here (they run into it); FreeCAD does the exact miter and the clearances.
Coordinates as in fork_unicrown.py: z = steerer axis (0 at the crown race seat), y = forward, x = left / right.
"""
import contextlib
import io
import math
import os

os.environ["FORK_NO_OUTPUT"] = "1"
with contextlib.redirect_stdout(io.StringIO()):
    import fork_unicrown as fk

HERE = os.path.dirname(os.path.abspath(__file__))
blade_wall = 0.9
steerer_wall = fk.steerer_base_wall

# ---------- small vector helpers ----------
add = lambda a, b: (a[0] + b[0], a[1] + b[1], a[2] + b[2])
mul = lambda a, k: (a[0] * k, a[1] * k, a[2] * k)
crs = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def quat(u, v):                                       # quaternion of the frame (u, v, u x v)
    n = crs(u, v)
    m = [[u[0], v[0], n[0]], [u[1], v[1], n[1]], [u[2], v[2], n[2]]]
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr > 0:
        S = math.sqrt(tr + 1.0) * 2
        return (0.25 * S, (m[2][1] - m[1][2]) / S, (m[0][2] - m[2][0]) / S, (m[1][0] - m[0][1]) / S)
    if m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        S = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
        return ((m[2][1] - m[1][2]) / S, 0.25 * S, (m[0][1] + m[1][0]) / S, (m[0][2] + m[2][0]) / S)
    if m[1][1] > m[2][2]:
        S = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
        return ((m[0][2] - m[2][0]) / S, (m[0][1] + m[1][0]) / S, 0.25 * S, (m[1][2] + m[2][1]) / S)
    S = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
    return ((m[1][0] - m[0][1]) / S, (m[0][2] + m[2][0]) / S, (m[1][2] + m[2][1]) / S, 0.25 * S)


# ---------- SolveSpace file writer ----------
class Slvs:
    def __init__(self):
        self.groups, self.params, self.requests = [], [], []
        self.ng, self.nr = 2, 3                        # group 1 = #references, group 2 = datum points; requests 1-3 = reference planes
        self.first_solid = True
        self.groups.append(dict(h=1, type=5000, name="#references"))
        self.groups.append(dict(h=2, type=5000, name="datum-points", order=1))
        for h, q in ((1, (1, 0, 0, 0)), (2, (0.5, 0.5, 0.5, 0.5)), (3, (0.5, -0.5, -0.5, -0.5))):
            self.requests.append(dict(h=h, type=100, group=1))
            for i, val in zip((0x10, 0x11, 0x12, 0x20, 0x21, 0x22, 0x23), (0, 0, 0) + q):
                self.params.append(((h << 16) | i, val))

    def _req(self, rtype, group, vals, workplane=None, construction=0):
        self.nr += 1
        h = self.nr
        self.requests.append(dict(h=h, type=rtype, group=group, workplane=workplane, construction=construction))
        for i, val in vals:
            self.params.append(((h << 16) | i, val))
        return h

    def datum(self, p):                                # 3D point -> entity handle to use as a workplane origin
        return self._req(101, 2, [(0x10, p[0]), (0x11, p[1]), (0x12, p[2])], construction=1) << 16

    def sketch(self, name, origin, u, v):
        self.ng += 1
        g = self.ng
        self.groups.append(dict(h=g, type=5001, name=name, order=g - 1, subtype=6000, q=quat(u, v), origin=self.datum(origin), wp=0x80000000 | (g << 16)))
        return g

    def line(self, g, a, b, construction=0):
        return self._req(200, g, [(0x10, a[0]), (0x11, a[1]), (0x13, b[0]), (0x14, b[1])], 0x80000000 | (g << 16), construction)

    def poly(self, g, pts):
        for i in range(len(pts)):
            self.line(g, pts[i], pts[(i + 1) % len(pts)])

    def circle(self, g, c, r):
        return self._req(400, g, [(0x10, c[0]), (0x11, c[1]), (0x40, r)], 0x80000000 | (g << 16))

    def arc(self, g, c, start, end):                   # counter-clockwise from start to end
        return self._req(500, g, [(0x10, c[0]), (0x11, c[1]), (0x13, start[0]), (0x14, start[1]), (0x16, end[0]), (0x17, end[1])], 0x80000000 | (g << 16))

    def _solid(self, d, colour):
        self.ng += 1
        d.update(h=self.ng, order=self.ng - 1, colour=colour, combine=0 if self.first_solid else 2)
        self.first_solid = False
        self.groups.append(d)
        return self.ng

    def extrude(self, name, g, vec, colour):
        h = self._solid(dict(type=5100, name=name, opA=g, subtype=7000, entityB=0x80000000 | (g << 16)), colour)
        for i in range(3):
            self.params.append((0x80000000 | (h << 16) | i, vec[i] / 2.0))     # SolveSpace stores half of a one-sided extrusion

    def lathe(self, name, g, axis_line, colour):
        self._solid(dict(type=5101, name=name, opA=g, origin=(axis_line << 16) | 1, entityB=axis_line << 16), colour)

    def revolve(self, name, g, axis_line, angle, point, direction, colour, two_sided=False):
        h = self._solid(dict(type=5102, name=name, opA=g, valA=2.0, subtype=7001 if two_sided else 7000, origin=(axis_line << 16) | 1, entityB=axis_line << 16), colour)
        stored = angle / 2.0 if two_sided else angle / 4.0      # measured with solvespace-cli 3.3: sweep = 4 x stored (one-sided), +-2 x stored (two-sided)
        for i, val in enumerate(tuple(point) + (stored,) + tuple(direction)):
            self.params.append((0x80000000 | (h << 16) | i, val))

    def write(self, path):
        L = ["\xb1\xb2\xb3SolveSpaceREVa", "", ""]
        for d in self.groups:
            L += ["Group.h.v=%08x" % d["h"], "Group.type=%d" % d["type"]]
            if "order" in d:
                L.append("Group.order=%d" % d["order"])
            L.append("Group.name=%s" % d["name"])
            if "wp" in d:
                L.append("Group.activeWorkplane.v=%08x" % d["wp"])
            if "opA" in d:
                L.append("Group.opA.v=%08x" % d["opA"])
            if "valA" in d:
                L.append("Group.valA=%.20f" % d["valA"])
            L.append("Group.color=%08x" % d.get("colour", 0xff000000))
            if "subtype" in d:
                L.append("Group.subtype=%d" % d["subtype"])
            L.append("Group.skipFirst=0")
            if d.get("combine"):
                L.append("Group.meshCombine=%d" % d["combine"])
            if "q" in d:
                for k, val in zip(("w", "vx", "vy", "vz"), d["q"]):
                    L.append("Group.predef.q.%s=%.20f" % (k, val))
            if "origin" in d:
                L.append("Group.predef.origin.v=%08x" % d["origin"])
            if "entityB" in d:
                L.append("Group.predef.entityB.v=%08x" % d["entityB"])
            L += ["Group.predef.swapUV=0", "Group.predef.negateU=0", "Group.predef.negateV=0", "Group.visible=1", "Group.suppress=0",
                  "Group.relaxConstraints=0", "Group.allowRedundant=1", "Group.allDimsReference=0", "Group.scale=1.00000000000000000000", "Group.remap={", "}", "AddGroup", ""]
        for h, val in sorted(self.params):
            L.append("Param.h.v.=%08x" % h)
            if val != 0:
                L.append("Param.val=%.20f" % val)
            L += ["AddParam", ""]
        for d in self.requests:
            L += ["Request.h.v=%08x" % d["h"], "Request.type=%d" % d["type"]]
            if d.get("workplane"):
                L.append("Request.workplane.v=%08x" % d["workplane"])
            L += ["Request.group.v=%08x" % d["group"], "Request.construction=%d" % d.get("construction", 0), "AddRequest", ""]
        with open(path, "w", encoding="latin-1") as fh:
            fh.write("\n".join(L) + "\n")


def build(parts=None):
    S = Slvs()
    want = lambda name: parts is None or name in parts
    ex, ey, ez = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
    A = (0.0, fk.rake, -fk.axle_to_crown)             # axle centre
    ca, sa = math.cos(fk.alpha), math.sin(fk.alpha)
    ew = (0.0, -sa, ca)                                # up the blade plane
    nb = (0.0, -ca, -sa)                               # behind the blade plane
    cs, ss = math.cos(fk.sg), math.sin(fk.sg)
    grey, steel, gold, black, red, orange, silver = 0x00737373, 0x00d1c2b8, 0x008cc7d9, 0x00262626, 0x002222cc, 0x001e69d2, 0x00d1cccc

    if want("steerer"):
        g = S.sketch("steerer-profile", (0, 0, 0), ex, ez)
        ro, ri, zc = fk.r_base, 14.3 - steerer_wall, fk.z_steerer_cut
        S.poly(g, [(ri, zc), (ro, zc), (ro, 0), (16.5, 0), (16.5, 8), (14.3, 45), (14.3, fk.steerer_above_needed), (ri, fk.steerer_above_needed)])
        ax = S.line(g, (0, zc - 20), (0, fk.steerer_above_needed + 20), construction=1)
        S.lathe("steerer", g, ax, gold)

    for side, sx in (("right", 1.0), ("left", -1.0)):
        if not want("blade-" + side):
            continue
        # leg: a tapered tube, lathed about its own leaning axis. Sketch lies in the blade plane (u = x, v = up the blade).
        g = S.sketch("blade-%s-leg-profile" % side, A, ex, ew)
        axis = lambda t: (sx * (fk.s + t * ss), t * cs)
        out = (sx * cs, -ss)
        off = lambda t, r: (axis(t)[0] + out[0] * r, axis(t)[1] + out[1] * r)
        t0, t1, t2 = fk.axle_beyond_tip, fk.axle_beyond_tip + fk.tip_straight_left + fk.taper_left, fk.v_tangent
        r0, r1 = fk.d_tip_cut / 2.0, fk.D / 2.0
        S.poly(g, [off(t0, r0), off(t1, r1), off(t2, r1), off(t2, r1 - blade_wall), off(t1, r1 - blade_wall), off(t0, r0 - blade_wall)])
        ax = S.line(g, axis(t0 - 30), axis(t2 + 30), construction=1)
        S.lathe("blade-%s-leg" % side, g, ax, steel)
        # bend: the tube's ring section at the top of the leg, revolved about the bend centre
        E = add(A, add(mul(ex, axis(t2)[0]), mul(ew, axis(t2)[1])))
        inward = add(mul(ex, -sx * cs), mul(ew, ss))
        g = S.sketch("blade-%s-bend-section" % side, E, nb, inward)
        S.circle(g, (0, 0), r1)
        S.circle(g, (0, 0), r1 - blade_wall)
        ax = S.line(g, (-25, fk.R), (25, fk.R), construction=1)
        centre = add(E, mul(inward, fk.R))
        S.revolve("blade-%s-bend" % side, g, ax, sx * BEND_SIGN * fk.theta, centre, nb, steel)

    for side, x0 in (("right", fk.s_drop - fk.dropout_thickness / 2.0), ("left", -fk.s_drop - fk.dropout_thickness / 2.0)):
        if want("dropout-" + side):
            g = S.sketch("dropout-%s-outline" % side, (x0, A[1], A[2]), nb, ew)
            S.poly(g, [(-8, 4), (-13, 0), (-8, -13), (8, -13), (13, 0), (8, 4), (8, fk.axle_beyond_tip + 10), (-8, fk.axle_beyond_tip + 10)])
            S.extrude("dropout-" + side, g, (fk.dropout_thickness, 0, 0), grey)

    if want("tab"):
        g = S.sketch("brake-tab-outline", (-fk.tab_face_x - fk.tab_thickness, A[1], A[2]), nb, ew)
        for sg_ in fk.ctab_segs:
            if sg_[0] == "line":
                S.line(g, sg_[1], sg_[2])
            elif sg_[0] == "arc":
                S.arc(g, sg_[1], sg_[2], sg_[3])
            else:                                      # the scallop runs clockwise in the outline
                S.arc(g, sg_[1], sg_[3], sg_[2])
        for q in fk.is_holes:
            S.circle(g, q, fk.ctab_hole_dia / 2.0)
        S.extrude("brake-tab", g, (fk.tab_thickness, 0, 0), orange)

    if want("rotor"):
        g = S.sketch("rotor-outline", (-fk.rotor_outer_x, A[1], A[2]), nb, ew)
        S.circle(g, (0, 0), fk.rotor_diameter / 2.0)
        S.circle(g, (0, 0), 22.0)
        S.extrude("rotor", g, (fk.rotor_thickness, 0, 0), silver)

    if want("caliper"):
        g = S.sketch("caliper-rough-box-outline", (-fk.rotor_mid_x - fk.caliper_outboard, A[1], A[2]), nb, ew)
        S.poly(g, [fk.swing(*q) for q in fk.cal_box])
        S.extrude("caliper-rough-box", g, (fk.caliper_inboard + fk.caliper_outboard, 0, 0), red)

    if want("hub"):
        g = S.sketch("hub-outline", (-fk.hub_old / 2.0, A[1], A[2]), nb, ew)
        S.circle(g, (0, 0), 20.0)
        S.circle(g, (0, 0), 6.0)
        S.extrude("hub", g, (fk.hub_old, 0, 0), grey)

    if want("tyre"):
        g = S.sketch("tyre-section", A, ex, ez)
        S.circle(g, (0, fk.tyre_radius - fk.tyre_width / 2.0), fk.tyre_width / 2.0)
        ax = S.line(g, (-30, 0), (30, 0), construction=1)
        S.lathe("tyre", g, ax, black)

    if want("mudguard"):
        g = S.sketch("mudguard-section", A, ex, ez)
        rm, c = fk.mudguard_section_radius, fk.guard_outer - fk.mudguard_section_radius
        ph = math.asin(fk.mudguard_width / 2.0 / rm)
        P = lambda r, sgn: (sgn * r * math.sin(ph), c + r * math.cos(ph))
        S.arc(g, (0, c), P(rm, 1), P(rm, -1))
        S.arc(g, (0, c), P(rm - fk.mudguard_thickness, 1), P(rm - fk.mudguard_thickness, -1))
        S.line(g, P(rm, 1), P(rm - fk.mudguard_thickness, 1))
        S.line(g, P(rm, -1), P(rm - fk.mudguard_thickness, -1))
        ax = S.line(g, (-30, 0), (30, 0), construction=1)
        S.revolve("mudguard", g, ax, GUARD_ANGLE, A, ex, silver, two_sided=True)
    return S


BEND_SIGN = -1.0       # set by testing with solvespace-cli: the bend must curl in towards the steerer
GUARD_ANGLE = math.radians(70.0)

if __name__ == "__main__":
    import sys
    parts = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "fork_unicrown.slvs")
    build(parts).write(out)
    print("wrote", out)
