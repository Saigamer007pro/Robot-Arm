"""Robot Arm: a big arm that copies a small arm (CadQuery).

Run:  pip install cadquery pillow
      python hardware/arm.py            check everything and write the files
      python hardware/arm.py --quick    only the checks

Writes hardware/stl (print these), hardware/step, simulator/models.js and the
renders in docs/images. Units are mm. x = forward, y = left, z = up.
Every joint's part is drawn with the joint at 0, 0, 0 and the arm along x.
Sellers make motors in slightly different sizes, so measure yours first.
"""
import base64, math, os, sys
from array import array
import cadquery as cq
from cadquery import Location as Loc, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGES = os.path.join(HERE, "..", "docs", "images")

# ---------------- measurements you may need to change ----------------
# big motor (25 kg, "standard" size). Heights are measured from its back.
BIG_L, BIG_W, BIG_SHAFT = 40.0, 20.0, 10.0      # length, width, shaft to the nearest end
BIG_EAR, BIG_EAR_T, BIG_TOP = 28.0, 2.5, 40.5   # underside of the ears, ear thickness, top of the body
BIG_HORN, HORN_R = 47.0, 10.0                   # outside of the round metal horn, its radius
BIG_HOLES = (49.5, 10.0)                        # distance between the ear holes
# small motor (MG90S)
SM_L, SM_W, SM_SHAFT = 22.8, 12.2, 5.9
SM_EAR, SM_EAR_T, SM_TOP, SM_HORN = 16.0, 2.5, 22.7, 27.5
SM_HOLES = 28.0
# potentiometer (WH148)
POT_R, POT_T, POT_HOLE, SHAFT_R = 8.5, 10.0, 3.7, 3.05
BUTTON_D, STOP_D = 12.3, 22.4

# ---------------- sizes of the arms ----------------
L1, L2 = 130.0, 105.0                # big arm: shoulder to elbow, elbow to wrist
S1, S2 = 65.0, 52.5                  # small arm: exactly half
MID = 19.7                           # puts the middle of a big joint at y = 0
TURN_Z, TOWER = 59.0, 49.5           # desk to turntable, turntable to shoulder
PX, PY = 27.2, 14.0                  # the claw's two pivots
PALM_X = 51.5
BOX = (150.0, 96.0, 58.0)            # control box
S_TURN, S_TOWER = 4.4, 62.0          # lid to small turntable, lid to small shoulder
S_X = 48.0                           # the small arm stands at the front of its box
OPEN = 45.0                          # how far each claw finger opens


def yy(s):
    """Height above the motor's back -> y."""
    return s - MID


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cz(x, y, r, z0, z1):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def cy(x, z, r, y0, y1):
    return cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).translate((x, y0, z))


def cx(y, z, r, x0, x1):
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, y, z))


def rx(s, d):
    return s.rotate((0, 0, 0), (1, 0, 0), d)


def ry(s, d):
    return s.rotate((0, 0, 0), (0, 1, 0), d)


def rz(s, d):
    return s.rotate((0, 0, 0), (0, 0, 1), d)


def hexagon(flats, z0, z1):
    return cq.Workplane("XY").polygon(6, flats / math.cos(math.pi / 6)).extrude(z1 - z0).translate((0, 0, z0))


def bar(length, r, y0, y1):
    """A flat bar with round ends, from one joint to the next."""
    return cy(0, 0, r, y0, y1).union(cy(length, 0, r, y0, y1)).union(box(0, length, y0, y1, -r * 0.85, r * 0.85))


def horn_slots(x, y0, y1):
    """Four slots, because the holes in metal horns aren't always in the same place."""
    s = None
    for i in range(4):
        a = box(5.6, 8.4, y0, y1, -1.7, 1.7).union(cy(5.6, 0, 1.7, y0, y1)).union(cy(8.4, 0, 1.7, y0, y1))
        a = ry(a, 45 + 90 * i).translate((x, 0, 0))
        s = a if s is None else s.union(a)
    return s


# ---------------- big arm: printed parts ----------------
def cup(end=39.5):
    """Holds a big motor. The shaft is at 0, 0 and the body goes towards +x."""
    a, b = -BIG_SHAFT, BIG_L - BIG_SHAFT
    s = box(-19.5, end, yy(-5), yy(BIG_EAR), -14, 14)
    s = s.cut(box(a - 0.3, b + 0.3, yy(0), yy(60), -BIG_W / 2 - 0.3, BIG_W / 2 + 0.3))
    for x0, x1, w0, w1 in ((-30, a, a - 3.5, a), (b, end + 1, b, b + 3.5)):      # the cable comes out at one of the ends
        s = s.cut(box(x0, x1, yy(1), yy(12), -5, 5)).cut(box(w0, w1, yy(1), yy(60), -3, 3))
    mid = (a + b) / 2
    for i in (-1, 1):
        for j in (-1, 1):
            s = s.cut(cy(mid + i * BIG_HOLES[0] / 2, j * BIG_HOLES[1] / 2, 1.2, yy(BIG_EAR - 13), yy(60)))
    return s.cut(cy(0, 0, 5.2, yy(-9), yy(1)))          # the pin on the other side goes in here


def clamp():
    """Holds the arm on the desk, like a big letter C."""
    p = [(42, -10), (42, 0), (-62, 0), (-62, -70), (-54, -70), (-4, -66), (-4, -56), (-50, -56), (-50, -10)]
    s = cq.Workplane("XZ").polyline(p).close().extrude(22, both=True)
    s = s.cut(cz(-22, 0, 4.3, -80, -40)).cut(hexagon(13.4, -62.6, -40).translate((-22, 0, 0)))
    for x in (-30, 30):
        for y in (-16, 16):
            s = s.cut(cz(x, y, 1.7, -20, 5)).cut(cz(x, y, 3.3, -20, -5))
    return s.translate((0, 0, 10))


def base():
    """Holds the motor that turns the arm. The turntable slides on its top edge."""
    h, ear = BIG_HORN - 2 + 4 - 0.3, 4 + BIG_EAR        # its top is just under the turntable
    s = cz(0, 0, 42, 0, h).cut(cz(0, 0, 38, 4, 100))
    s = s.union(box(-40, 21, -14, 14, 0, ear).intersect(cz(0, 0, 41, 0, 100)))
    for x in (-30, 30):
        for y in (-16, 16):
            s = s.union(cz(x, y, 5, 0, 16)).cut(cz(x, y, 1.25, -1, 13))
    s = s.cut(box(-30.3, 10.3, -10.3, 10.3, 4, 100)).cut(box(-38, 18, -10.4, 10.4, ear, 100)).cut(box(-33.8, 14, -3, 3, 5, 100)).cut(box(9, 30, -5, 5, 5, 16))
    for i in (-1, 1):
        for j in (-1, 1):
            s = s.cut(cz(-10 + i * BIG_HOLES[0] / 2, j * BIG_HOLES[1] / 2, 1.2, ear - 13, 100))
    return s.cut(box(-60, 0, -5, 5, 5, 14)).translate((0, 0, 10))


def turntable():
    s = cz(0, 0, 42, 0, 6).faces(">Z").edges().chamfer(1)
    s = s.cut(cz(0, 0, HORN_R + 0.3, -1, 2)).cut(cz(0, 0, 4.5, -1, 10)).cut(rx(horn_slots(0, -20, 20), 90))
    for x in (-25, 25):
        for y in (-18, 18):
            s = s.cut(cz(x, y, 1.25, -1, 10))
    return s


def tower():
    """Stands on the turntable and holds the shoulder motor. Drawn around the shoulder joint."""
    low = -TOWER + 6
    s = ry(cup(), 90).union(box(-32, 32, yy(-5), 24.7, low, low + 4.2))
    rib = cq.Workplane("XZ").polyline([(0, 0), (12, 0), (0, 22)]).close().extrude(4, both=True).translate((13.5, -8, low + 4))
    s = s.union(rib).union(rib.mirror("YZ"))
    s = s.cut(cz(0, 0, 11, low - 1, low + 3.6)).cut(box(-40, 0, -17, -7, low - 1, low + 3.6)).cut(box(-5, 5, yy(1), yy(12), low - 1, low + 8))
    for x in (-27, 27):
        for y in (-18, 18):
            s = s.cut(cz(x, y, 1.7, low - 5, low + 10))
    return s


def horn_plate():
    """The side of the upper arm that the motors turn."""
    s = bar(L1, 14, yy(45), yy(51))
    for x in (0, L1):
        s = s.cut(cy(x, 0, HORN_R + 0.3, yy(44), yy(47))).cut(cy(x, 0, 4.5, yy(40), yy(60))).cut(horn_slots(x, yy(40), yy(60)))
    for x in (L1 / 2 - 21, L1 / 2 + 21):
        s = s.cut(cy(x, 0, 1.7, yy(40), yy(60)))
    return s


def pin_holes(s, x):
    s = s.cut(cy(x, 0, 5.1, yy(-20), yy(0)))
    for z in (-9, 9):
        s = s.cut(cy(x, z, 1.2, yy(-20), yy(0)))
    return s


def pin_plate():
    """The other side. It turns on two pins."""
    s = pin_holes(pin_holes(bar(L1, 14, yy(-10.6), yy(-5.6)), 0), L1)
    for x in (L1 / 2 - 21, L1 / 2 + 21):
        s = s.cut(cy(x, 0, 1.7, yy(-20), yy(0)))
    return s


def pin():
    s = cy(0, 0, 13, yy(-13), yy(-10.6)).union(cy(0, 0, 5, yy(-11), yy(-1)))
    for z in (-9, 9):
        s = s.cut(cy(0, z, 1.7, yy(-20), yy(0)))
    return s


def spacer():
    m = L1 / 2
    s = box(m - 26, m + 26, yy(-5.6), yy(45), -8, 8).cut(box(m - 16, m + 16, yy(0), yy(39.4), -20, 20))
    for x in (m - 21, m + 21):
        s = s.cut(cy(x, 0, 1.25, yy(-6), yy(8))).cut(cy(x, 0, 1.25, yy(32), yy(46))).cut(box(x - 2.5, x + 2.5, yy(9), yy(31), -20, 20))
    return s


def forearm():
    """A motor holder at each end: elbow and wrist."""
    s = cup(43).union(ry(cup(43), 180).translate((L2, 0, 0)))
    return s.union(box(42, L2 - 42, yy(-5), yy(BIG_EAR), -14, 14).cut(box(40, L2 - 40, yy(-1), yy(60), -9.5, 9.5)))


def hand():
    """Goes round the wrist and holds the motor that twists the claw."""
    r, web = 13, SM_EAR + 25.5
    s = box(web - 4.5, web, yy(-10.6), yy(51), -r, r)
    for y0, y1 in ((yy(45), yy(51)), (yy(-10.6), yy(-5.6))):
        s = s.union(cy(0, 0, r, y0, y1)).union(box(0, web, y0, y1, -r, r))
    s = s.cut(cy(0, 0, HORN_R + 0.3, yy(44), yy(47))).cut(box(-20, 0, yy(44), yy(47), -HORN_R - 0.3, HORN_R + 0.3))
    s = pin_holes(s.cut(cy(0, 0, 4.5, yy(40), yy(60))).cut(horn_slots(0, yy(40), yy(60))), 0)
    a, b = -(SM_L - SM_SHAFT), SM_SHAFT
    s = s.cut(box(web - 5, 60, a - 0.2, b + 0.2, -SM_W / 2 - 0.2, SM_W / 2 + 0.2))
    for i in (-1, 1):
        s = s.cut(cx((a + b) / 2 + i * SM_HOLES / 2, 0, 0.8, web - 5, 60))
    return s


def small_horn(x0, x1, grow=0.25):
    """Pocket for the one-armed plastic horn that comes with the MG90S. Along y."""
    s = cq.Workplane("YZ").polyline([(0, -3.5 - grow), (16, -2.1 - grow), (16 + grow, 2.1 + grow), (0, 3.5 + grow)]).close().extrude(x1 - x0)
    return s.union(cq.Workplane("YZ").circle(3.6 + grow).extrude(x1 - x0)).translate((x0, 0, 0))


def palm():
    s = box(0, 5, -20, 20, -13, 10).union(box(0, PX + 10, -PY - 9.5, PY + 8, 6, 10))
    for y in (2, 11):
        s = s.union(cq.Workplane("XZ").polyline([(4, 7), (28, 7), (4, -12)]).close().extrude(-3.5).translate((0, y, 0)))
    s = s.union(cz(PX, PY, 5.5, 9, 13.2)).union(cz(PX, PY, 3, 13, 20.3)).cut(cz(PX, PY, 1.25, 5, 30))
    s = s.cut(small_horn(-1, 1.5)).cut(cx(0, 0, 2.6, -1, 10))
    for y in (8, 13):
        s = s.cut(cx(y, 0, 0.7, -1, 10))
    a, b = PX - (SM_L - SM_SHAFT), PX + SM_SHAFT
    s = s.cut(box(a - 0.2, b + 0.2, -PY - SM_W / 2 - 0.2, -PY + SM_W / 2 + 0.2, 0, 20))
    for i in (-1, 1):
        s = s.cut(cz((a + b) / 2 + i * SM_HOLES / 2, -PY, 0.8, 0, 20))
    return s


def gear(phase, teeth=14, m=2.0, play=0.25):
    r = teeth * m / 2
    rb, rf, ra = r * math.cos(math.radians(20)), r - 1.25 * m, r + m
    inv = lambda a: math.tan(a) - a
    half = math.pi / (2 * teeth) - play / (2 * r) + inv(math.radians(20))
    side = [(rf, half)] + [(rho, half - inv(math.acos(min(1, rb / rho)))) for rho in [rb + (ra - rb) * k / 6 for k in range(7)]]
    pts = []
    for t in range(teeth):
        mid = math.radians(phase) + 2 * math.pi * t / teeth
        pts += [(rho * math.cos(mid - h), rho * math.sin(mid - h)) for rho, h in side]
        pts += [(rho * math.cos(mid + h), rho * math.sin(mid + h)) for rho, h in reversed(side)]
    return cq.Workplane("XY").polyline(pts).close()


def finger(driven):
    """Closed position, pivot at 0, 0. The two fingers turn each other with gear teeth."""
    t = 6.5
    s = cq.Workplane("XY").polyline([(-3, -9), (16, -11), (34, -4), (52, 8), (52, 13.6), (31, 13.6), (22, 4), (8, 6), (-6, 8)]).close().extrude(t)
    s = s.union(cz(0, 0, 11, 0, t))
    wedge = [(0, 0)] + [(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a))) for a in range(68, 161, 4)]
    s = s.union(gear(90 if driven else 90 + 360 / 28).extrude(t).intersect(cq.Workplane("XY").polyline(wedge).close().extrude(t)))
    for x in range(33, 51, 4):                            # ridges, so things don't slip
        s = s.cut(box(x, x + 1.6, 12.8, 20, -1, t + 1))
    if not driven:
        return s.cut(cz(0, 0, 3.2, -1, 10)).mirror("XZ")
    h = ry(rx(small_horn(0, 1.6), -90), -90)              # lies flat under the finger, pointing to the tip
    s = s.cut(h.translate((0, 0, -h.val().BoundingBox().zmin))).cut(cz(0, 0, 2.6, -1, 10))
    for x in (8, 13):
        s = s.cut(cz(x, 0, 0.7, -1, 10))
    return s


def screw_pad():
    return cz(0, 0, 13, 0, 6).faces(">Z").edges().chamfer(1).cut(cz(0, 0, 4.2, -1, 3.5))


def screw_knob():
    s = cz(0, 0, 17, 0, 10)
    for i in range(12):
        a = math.radians(i * 30)
        s = s.cut(cz(18 * math.cos(a), 18 * math.sin(a), 2.5, -1, 20))
    return s.cut(cz(0, 0, 4.2, -1, 20)).cut(hexagon(13.3, -1, 5.8))


# ---------------- small arm: printed parts ----------------
PLATE = (-10.2, -7.2)                # the plates that hold the potentiometers
LINK = (-2.9, 4.5)                   # the parts that sit on their shafts
TRIG = (53.0, -22.5)                 # the trigger's joint, under the handle
BOARD_Z = 9.0                        # height of the two boards in the box


def pot_hole(s, x, z=0.0, tab=1):
    s = s.cut(cy(x, z, POT_HOLE, -20, 0))
    return s.cut(box(x + tab * 7.8 - 0.8, x + tab * 7.8 + 0.8, PLATE[0] - 1, PLATE[0] + 1.6, z - 1.7, z + 1.7))


def control_box():
    w, d, h = BOX
    s = box(-w / 2, w / 2, -d / 2, d / 2, 0, h - 3).edges("|Z").fillet(6)
    s = s.cut(box(-w / 2 + 2.4, w / 2 - 2.4, -d / 2 + 2.4, d / 2 - 2.4, 2.4, 100).edges("|Z").fillet(4))
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = i * (w / 2 - 6), j * (d / 2 - 6)
            s = s.union(cz(x, y, 4.5, 0, h - 3)).cut(cz(x, y, 1.25, h - 16, h))
    for x0, x1, y0, y1 in ((12, 41.5, -45, 7.5), (-40, 24, 13, 40)):          # the two boards lie on these edges
        s = s.union(box(x0 - 1.6, x1 + 1.6, y0 - 1.6, y1 + 1.6, 2, BOARD_Z + 2).cut(box(x0, x1, y0, y1, BOARD_Z, 30))
                    .cut(box(x0 + 1.5, x1 - 1.5, y0 + 1.5, y1 - 1.5, 2.4, 30)))
    s = s.cut(box(-w, -60, 10, 36, h - 17, h))                                # motor cables, at the back
    s = s.cut(box(-w, -60, -36, -21.4, 8, 20.6))                              # power socket
    return s.cut(box(20, 33.5, -d, -42, 3.5, 11.5))                           # USB plug of the ESP32


def lid():
    w, d, _ = BOX
    s = box(-w / 2, w / 2, -d / 2, d / 2, -3, 0).edges("|Z").fillet(6)
    s = s.union(cz(S_X, 0, 24, -0.5, S_TURN - 0.2).cut(cz(S_X, 0, 20, -1, 10)))
    s = s.cut(cz(S_X, 0, POT_HOLE, -5, 5)).cut(box(S_X + 7, S_X + 8.6, -1.7, 1.7, -4, -1.4))
    s = s.cut(cz(-50, 0, STOP_D / 2, -5, 5)).cut(cz(-5, 26, BUTTON_D / 2, -5, 5)).cut(cz(-5, -26, BUTTON_D / 2, -5, 5)).cut(cz(-5, 0, 2.6, -5, 5))
    for i in (-1, 1):
        for j in (-1, 1):
            s = s.cut(cz(i * (w / 2 - 6), j * (d / 2 - 6), 1.7, -5, 5))
    return s


def small_tower():
    """Turns on the lid and holds the shoulder potentiometer. Drawn from the lid up."""
    top = S_TOWER
    s = cz(0, 0, 25, S_TURN, S_TURN + 8)
    s = s.union(box(-12, 12, *PLATE, S_TURN + 4, top)).union(cy(0, top, 12, *PLATE))
    s = s.union(box(-2, 2, -22, PLATE[0] + 0.5, S_TURN + 4, top - 17))
    s = pot_hole(s, 0, top)
    return s.cut(cz(0, 0, SHAFT_R, 0, S_TURN + 12)).cut(cx(0, S_TURN + 4, 1.3, 0, 30)).cut(cx(0, S_TURN + 4, 3.1, 11, 30))


def small_upper():
    s = bar(S1, 9, *LINK).cut(box(13, S1 - 13, 0.5, 10, -4.5, 4.5))
    for x in (0, S1):
        s = s.cut(cy(x, 0, SHAFT_R, -10, 10))
    return s.cut(cx(0, 0, 1.3, -20, 0)).cut(cx(0, 0, 1.3, S1, S1 + 20))


def small_forearm():
    s = bar(S2, 12, *PLATE).union(box(15, S2 - 15, -15, PLATE[0] + 0.5, -2, 2))
    return pot_hole(pot_hole(s, 0, tab=1), S2, tab=-1)


def small_hand():
    s = cy(0, 0, 13, *LINK).union(box(26, 29, -12, 12, -13, 13))
    for z in (-13, 9.6):
        s = s.union(box(0, 29, *LINK, z, z + 3.4))
    s = s.cut(cy(0, 0, SHAFT_R, -10, 10)).cut(cx(0, 0, 1.3, -20, 0))
    return s.cut(cx(0, 0, POT_HOLE, 20, 40)).cut(box(25, 27.6, -1.7, 1.7, 7, 8.6))


def handle():
    """The part you hold. Your thumb goes on the button at the end."""
    s = cx(0, 0, 13, 33.3, 124).faces(">X").edges().fillet(2)
    s = s.cut(cx(0, 0, 10, 46, 121)).cut(cx(0, 0, SHAFT_R, 30, 48)).cut(cx(0, 0, BUTTON_D / 2, 100, 130)).cut(cz(37, 0, 1.3, 0, 20))
    x, z = TRIG
    s = s.union(box(x - 12, x + 12, *PLATE, z, -6.5).union(cy(x, z, 12, *PLATE)).cut(cx(0, 0, 11, 30, 130)))
    s = pot_hole(s, x, z)
    return s.cut(box(x - 4, x + 4, -6.5, 6.5, -20, -5)).cut(cy(x + 17, -11.6, 1.2, -20, 20))     # wires, rubber band


def trigger():
    """Squeeze it and the claw closes. Drawn squeezed, with its joint at 0, 0, 0."""
    s = cy(0, 0, 8, *LINK).union(box(0, 66, *LINK, -4, 3)).union(cy(66, -0.5, 3.5, *LINK))
    return s.cut(cy(0, 0, SHAFT_R, -10, 10)).cut(cx(0, 0, 1.3, -20, 0)).cut(cy(17, -0.5, 1.6, -10, 10))


# ---------------- simplified electronics, typical sizes ----------------
def big_motor():
    """Drawn like cup(): shaft at 0, 0 and the body towards +x."""
    a, b = -BIG_SHAFT, BIG_L - BIG_SHAFT
    ear = box(a - 7.2, b + 7.2, yy(BIG_EAR), yy(BIG_EAR + BIG_EAR_T), -BIG_W / 2, BIG_W / 2)
    for i in (-1, 1):
        for j in (-1, 1):
            ear = ear.cut(cy((a + b) / 2 + i * BIG_HOLES[0] / 2, j * 5, 2.2, 0, 20))
    body = box(a, b, yy(0), yy(BIG_TOP), -BIG_W / 2, BIG_W / 2).union(ear)
    return body, cy(0, 0, 5, yy(BIG_TOP), yy(BIG_HORN - 3)).union(cy(0, 0, HORN_R, yy(BIG_HORN - 3), yy(BIG_HORN)))


def small_motor():
    """Shaft along +z at 0, 0. The body goes towards -x. Its back is at z = 0."""
    a, b = -(SM_L - SM_SHAFT), SM_SHAFT
    s = box(a, b, -SM_W / 2, SM_W / 2, 0, SM_TOP).union(box(a - 4.85, b + 4.85, -SM_W / 2, SM_W / 2, SM_EAR, SM_EAR + SM_EAR_T))
    return s.union(cz(0, 0, 3, SM_TOP, SM_HORN - 1.5))


def pot():
    """Like pot_hole(): sits behind PLATE, the shaft points to +y."""
    p = PLATE[0]
    s = cy(0, 0, POT_R, p - POT_T, p).union(box(-6, 6, p - 4, p - 2.5, -15, 0))
    return s.union(cy(0, 0, 3.4, p, p + 7)).union(cy(0, 0, 5.5, PLATE[1], PLATE[1] + 2.4)).union(cy(0, 0, 2.95, p + 7, p + 15))


# ---------------- joints ----------------
HOME = dict(turn=0, shoulder=0, elbow=90, wrist=0, twist=0, claw=30)
RX, RY, RZ, O = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(0, 0, 0)


def big_frames(p):
    f = {"base": Loc(O), "turn": Loc(V(0, 0, TURN_Z), RZ, p["turn"])}
    f["upper"] = f["turn"] * Loc(V(0, 0, TOWER), RY, -(90 - p["shoulder"]))
    f["fore"] = f["upper"] * Loc(V(L1, 0, 0), RY, p["elbow"])
    f["hand"] = f["fore"] * Loc(V(L2, 0, 0), RY, -p["wrist"])
    f["palm"] = f["hand"] * Loc(V(PALM_X, 0, 0), RX, p["twist"])
    f["finger1"] = f["palm"] * Loc(V(PX, -PY, 13.5), RZ, -p["claw"])
    f["finger2"] = f["palm"] * Loc(V(PX, PY, 13.5), RZ, p["claw"])
    return f


def small_frames(p):
    f = {"box": Loc(O), "s_turn": Loc(V(S_X, 0, BOX[2]), RZ, p["turn"])}
    f["s_upper"] = f["s_turn"] * Loc(V(0, 0, S_TOWER), RY, -(90 - p["shoulder"]))
    f["s_fore"] = f["s_upper"] * Loc(V(S1, 0, 0), RY, p["elbow"])
    f["s_hand"] = f["s_fore"] * Loc(V(S2, 0, 0), RY, -p["wrist"])
    f["s_handle"] = f["s_hand"] * Loc(O, RX, p["twist"])
    f["s_trigger"] = f["s_handle"] * Loc(V(TRIG[0], 0, TRIG[1]), RY, p["claw"] * 25 / OPEN)
    return f


ORANGE, DARK, METAL, BLACK, WHITE = (0.95, 0.45, 0.13), (0.19, 0.21, 0.25), (0.72, 0.73, 0.75), (0.1, 0.1, 0.11), (0.93, 0.92, 0.88)
RED, GREEN, BLUE = (0.83, 0.12, 0.12), (0.15, 0.62, 0.3), (0.13, 0.33, 0.62)


def big_parts():
    """(name, what it moves with, shape, colour), drawn around its own joint."""
    out = []
    add = lambda n, g, s, c: out.append((n, g, s, c))
    body, horn = big_motor()
    up = lambda s: rz(rx(s, 90), 180)                     # shaft up, body to the back
    add("clamp", "base", clamp(), DARK)
    add("base", "base", base(), DARK)
    add("m1", "base", up(body).translate((0, 0, 14 + MID)), BLACK)
    add("m1_horn", "turn", up(horn).translate((0, 0, 14 + MID - TURN_Z)), METAL)
    add("bolt", "base", cz(0, 0, 4, -84.5, -24.6).union(hexagon(12.8, -90, -84.5)).union(hexagon(12.8, -52.5, -46).cut(cz(0, 0, 4.01, -60, -40))).translate((-22, 0, 0)), METAL)
    add("screw_pad", "base", screw_pad().translate((-22, 0, -28)), ORANGE)
    add("screw_knob", "base", screw_knob().translate((-22, 0, -90.2)), ORANGE)
    add("turntable", "turn", turntable(), ORANGE)
    add("tower", "turn", tower().translate((0, 0, TOWER)), DARK)
    add("m2", "turn", ry(body, 90).translate((0, 0, TOWER)), BLACK)
    add("m2_horn", "upper", horn, METAL)
    add("horn_plate", "upper", horn_plate(), ORANGE)
    add("pin_plate", "upper", pin_plate(), ORANGE)
    add("spacer", "upper", spacer(), DARK)
    add("pin_a", "upper", pin(), DARK)
    add("pin_b", "upper", pin().translate((L1, 0, 0)), DARK)
    add("forearm", "fore", forearm(), DARK)
    add("m3", "fore", body, BLACK)
    add("m3_horn", "upper", horn.translate((L1, 0, 0)), METAL)
    add("m4", "fore", ry(body, 180).translate((L2, 0, 0)), BLACK)
    add("m4_horn", "hand", horn, METAL)
    add("hand", "hand", hand(), ORANGE)
    add("pin_c", "hand", pin(), DARK)
    sm = small_motor()
    add("m5", "hand", ry(rz(sm, 90), 90).translate((25.5, 0, 0)), BLUE)
    add("palm", "palm", palm(), DARK)
    add("m6", "palm", sm.translate((PX, -PY, 6 - SM_EAR - SM_EAR_T)), BLUE)
    add("finger_driven", "finger1", finger(True), ORANGE)
    add("finger_follower", "finger2", finger(False), ORANGE)
    return out


def small_parts():
    out = []
    add = lambda n, g, s, c: out.append((n, g, s, c))
    h, p, b = BOX[2], pot(), BOARD_Z + 0.1
    add("box", "box", control_box(), DARK)
    add("lid", "box", lid().translate((0, 0, h)), ORANGE)
    add("stop_button", "box", cz(-50, 0, 20, h + 14, h + 26).faces(">Z").edges().fillet(5).union(cz(-50, 0, 14, h, h + 14)).union(cz(-50, 0, 11, h - 4, h)).union(box(-65, -35, -18, 18, h - 44, h - 3)), RED)
    for y, c, n in ((26, RED, "rec_button"), (-26, GREEN, "play_button")):
        add(n, "box", cz(-5, y, 8, h, h + 2).union(cz(-5, y, 5.5, h, h + 6)).union(cz(-5, y, 5.8, h - 18, h)), c)
    add("light", "box", cz(-5, 0, 2.5, h - 4, h + 1).union(cq.Workplane("XY").sphere(2.5).translate((-5, 0, h + 1))), WHITE)
    add("esp32", "box", box(12.5, 41, -44.6, 6.9, b, b + 1.6).union(box(22.2, 31.2, -44.9, -38, b - 3.2, b)), (0.12, 0.2, 0.3))
    add("motor_driver", "box", box(-39.2, 23.3, 13.8, 39.2, b, b + 1.6).union(box(-14, 18, 20, 28, b + 1.6, b + 10)), BLUE)
    add("pot1", "box", rx(p, 90).translate((S_X, 0, h - 3 - PLATE[0])), METAL)
    add("small_tower", "s_turn", small_tower(), WHITE)
    add("pot2", "s_turn", p.translate((0, 0, S_TOWER)), METAL)
    add("small_upper", "s_upper", small_upper(), ORANGE)
    add("small_forearm", "s_fore", small_forearm(), WHITE)
    add("pot3", "s_fore", p, METAL)
    add("pot4", "s_fore", p.translate((S2, 0, 0)), METAL)
    add("small_hand", "s_hand", small_hand(), ORANGE)
    add("pot5", "s_hand", rz(ry(p, 90), -90).translate((26 - PLATE[0], 0, 0)), METAL)
    add("handle", "s_handle", handle(), DARK)
    add("pot6", "s_handle", p.translate((TRIG[0], 0, TRIG[1])), METAL)
    add("move_button", "s_handle", cx(0, 0, 8, 124, 126).union(cx(0, 0, 5.5, 126, 130)).union(cx(0, 0, 5.8, 104, 124)), BLUE)
    add("trigger", "s_trigger", trigger(), ORANGE)
    return out


# ---------------- checks ----------------
def solid(s):
    v = s.solids().vals()
    return v[0] if len(v) == 1 else cq.Compound.makeCompound(v)


def overlaps(parts, frames, limit=1.0, moving_only=False):
    """Which parts are in the same place?"""
    bad, at = [], [(n, g, solid(s).moved(frames[g])) for n, g, s, _ in parts]
    boxes = [v.BoundingBox() for _, _, v in at]
    for i in range(len(at)):
        for j in range(i + 1, len(at)):
            a, b = boxes[i], boxes[j]
            if moving_only and at[i][1] == at[j][1]:
                continue
            if a.xmin >= b.xmax or b.xmin >= a.xmax or a.ymin >= b.ymax or b.ymin >= a.ymax or a.zmin >= b.zmax or b.zmin >= a.zmax:
                continue
            v = at[i][2].intersect(at[j][2]).Volume()
            if v > limit:
                bad.append(f"{at[i][0]} / {at[j][0]}: {v:.0f} mm3")
    return bad


POSES = {
    "home": HOME,
    "reach": dict(turn=40, shoulder=70, elbow=20, wrist=0, twist=90, claw=45),
    "pick up": dict(turn=-60, shoulder=40, elbow=105, wrist=-25, twist=-90, claw=0),
    "floor, front": dict(turn=0, shoulder=20, elbow=115, wrist=-25, twist=0, claw=20),
    "floor, side": dict(turn=45, shoulder=45, elbow=90, wrist=-15, twist=0, claw=20),
    "folded": dict(turn=90, shoulder=-30, elbow=125, wrist=80, twist=45, claw=15),
    "up": dict(turn=-90, shoulder=0, elbow=0, wrist=-90, twist=0, claw=40),
    "low": dict(turn=0, shoulder=95, elbow=0, wrist=80, twist=90, claw=22),
}


def torque(parts):
    """How hard each joint works with the arm straight out and 100 g in the claw. Prints are counted 45% filled."""
    f = big_frames(dict(turn=0, shoulder=90, elbow=0, wrist=0, twist=0, claw=0))
    order = ["upper", "fore", "hand", "palm", "finger1", "finger2"]
    motors = {"m3": 62, "m4": 62, "m5": 14, "m6": 14}
    tip = f["finger1"].toTuple()[0][0] + 42
    for i, joint in enumerate(("shoulder", "elbow", "wrist")):
        x0, need = f[order[i]].toTuple()[0][0], 0.0
        for n, g, s, _ in parts:
            if g in order[i:]:
                v = solid(s)
                m = motors.get(n, 8 if n.endswith("_horn") else v.Volume() * 0.00124 * 0.45) / 1000
                need += m * (cq.Shape.centerOfMass(v.moved(f[g])).x - x0) / 10
        need += 0.1 * (tip - x0) / 10
        print(f"  {joint}: needs {need:.1f} kg.cm, the motor can do about 22 at 6 V ({100 * need / 22:.0f}%)")
    print(f"  reach from the shoulder: {tip + 10:.0f} mm")


# ---------------- pictures ----------------
def render(items, out, eye, look, dist, size=(1500, 1000)):
    """items: (shape already in place, colour)."""
    import vtk
    ren = vtk.vtkRenderer()
    ren.SetBackground(0.87, 0.89, 0.91); ren.SetBackground2(0.97, 0.96, 0.94); ren.GradientBackgroundOn()
    for shape, colour in items:
        pts, polys = vtk.vtkPoints(), vtk.vtkCellArray()
        for s in (shape.Solids() or [shape]):
            verts, tris = s.tessellate(0.08, 0.2)
            first = pts.GetNumberOfPoints()
            for v in verts:
                pts.InsertNextPoint(v.x, v.y, v.z)
            for k in tris:
                polys.InsertNextCell(3, [first + j for j in k])
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(polys)
        nm = vtk.vtkPolyDataNormals(); nm.SetInputData(pd); nm.SplittingOn(); nm.SetFeatureAngle(30); nm.ConsistencyOff()
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nm.GetOutputPort())
        a = vtk.vtkActor(); a.SetMapper(mp); p = a.GetProperty()
        p.SetColor(*colour); p.SetAmbient(0.35); p.SetDiffuse(0.7); p.SetSpecular(0.15); p.SetSpecularPower(25)
        ren.AddActor(a)
    for spot, power in (((300, -500, 700), 0.7), ((600, 400, 300), 0.4), ((-500, 300, 500), 0.4)):
        l = vtk.vtkLight(); l.SetPosition(*spot); l.SetFocalPoint(*look); l.SetIntensity(power); ren.AddLight(l)
    cam = ren.GetActiveCamera(); n = math.sqrt(sum(e * e for e in eye))
    cam.SetFocalPoint(*look); cam.SetPosition(*[c + e / n * dist for c, e in zip(look, eye)]); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(24)
    ren.ResetCameraClippingRange()
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(*size); win.AddRenderer(ren); win.Render()
    grab = vtk.vtkWindowToImageFilter(); grab.SetInput(win); grab.ReadFrontBufferOff()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(os.path.join(IMAGES, out)); wr.SetInputConnection(grab.GetOutputPort()); wr.Write()
    print("rendered", out)


def put(parts, frames, shift=(0, 0, 0), away=None, only=None):
    out = []
    for n, g, s, c in parts:
        if not only or n in only:
            d = (away or {}).get(n, (0, 0, 0))
            out.append((solid(s).moved(Loc(V(*[a + b for a, b in zip(shift, d)])) * frames[g]), c))
    return out


SMALL_AT = (25, -260, 0)             # where the small arm stands in the pictures and the simulator


def desk(x0=-50, x1=330, y0=-340, y1=110):
    return (box(x0, x1, y0, y1, -22, -0.3).val(), (0.78, 0.66, 0.5))


def pictures(big, small):
    copy = dict(turn=18, shoulder=32, elbow=78, wrist=-8, twist=20, claw=32)
    both = put(big, big_frames(copy)) + put(small, small_frames(copy), SMALL_AT)
    render(both + [desk()], "render-both.png", (560, -620, 330), (95, -115, 95), 1150)
    render(put(big, big_frames(HOME)) + [desk(y0=-90, y1=90, x1=160)], "render-big.png", (420, -560, 250), (60, 0, 105), 900)
    render(put(small, small_frames(HOME)), "render-small.png", (420, -520, 300), (45, 0, 95), 640)
    grab = ["hand", "m5", "palm", "m6", "finger_driven", "finger_follower"]
    shut, wide, at = big_frames(dict(HOME, claw=0)), big_frames(dict(HOME, claw=45)), big_frames(HOME)["hand"].toTuple()[0]
    render(put(big, wide, (0, 55, 0), only=grab) + put(big, shut, (0, -55, 0), only=grab), "render-claw.png", (260, -60, 420), (at[0] + 55, 0, at[2]), 430, (1500, 800))
    away = {"clamp": (0, 0, -70), "bolt": (0, 0, -120), "screw_pad": (0, 0, -85), "screw_knob": (0, 0, -165), "m1": (0, 0, 55), "m1_horn": (0, 0, 75), "turntable": (0, 0, 95), "tower": (0, 0, 130),
            "m2": (0, 60, 130), "m2_horn": (0, 78, 130), "horn_plate": (0, 110, 170), "spacer": (0, 0, 170), "pin_plate": (0, -60, 170), "pin_a": (0, -90, 170), "pin_b": (0, -90, 170), "m3_horn": (0, 78, 170),
            "forearm": (60, 0, 170), "m3": (60, 60, 170), "m4": (60, 60, 170), "m4_horn": (60, 78, 170), "hand": (130, 0, 170), "pin_c": (130, -50, 170), "m5": (165, 0, 170), "palm": (200, 0, 170), "m6": (200, 0, 120),
            "finger_driven": (215, 0, 195), "finger_follower": (215, 0, 195)}
    render(put(big, big_frames(HOME), away=away), "render-exploded.png", (-420, -640, 240), (95, 0, 112), 1900, (1500, 1300))


def models(parts):
    """The shapes for the simulator: triangles as 16-bit numbers, 1/50 mm."""
    rows = []
    for n, g, s, c in parts:
        a = array("h")
        for one in s.solids().vals():
            verts, tris = one.tessellate(0.25, 0.4)
            for t in tris:
                for k in t:
                    a.extend(int(round(v * 50)) for v in (verts[k].x, verts[k].y, verts[k].z))
        rows.append(f'  ["{n}", "{g}", "#%02x%02x%02x", "{base64.b64encode(a.tobytes()).decode()}"]' % tuple(int(v * 255) for v in c))
    with open(os.path.join(HERE, "..", "simulator", "models.js"), "w", newline="\n") as f:
        f.write("// GENERATED by hardware/arm.py: the arms' shapes for the simulator.\nconst MODELS = [\n" + ",\n".join(rows) + "\n];\n")


def printables():
    """Every part to print, turned the way it goes on the printer: (shape, how many)."""
    return {
        "big_clamp": (rx(clamp(), 90), 1), "big_base": (base(), 1), "big_turntable": (rx(turntable(), 180), 1), "big_tower": (rx(tower(), 90), 1),
        "big_horn_plate": (rx(horn_plate(), -90), 1), "big_pin_plate": (rx(pin_plate(), 90), 1), "big_pin": (rx(pin(), 90), 3), "big_spacer": (spacer(), 1),
        "big_forearm": (rx(forearm(), 90), 1), "big_hand": (ry(hand(), 90), 1), "big_palm": (ry(palm(), -90), 1),
        "big_finger_driven": (rx(finger(True), 180), 1), "big_finger_follower": (finger(False), 1), "big_screw_pad": (rx(screw_pad(), 180), 1), "big_screw_knob": (rx(screw_knob(), 180), 1),
        "small_box": (control_box(), 1), "small_lid": (lid(), 1), "small_tower": (small_tower(), 1), "small_upper": (rx(small_upper(), 90), 1),
        "small_forearm": (rx(small_forearm(), -90), 1), "small_hand": (rx(small_hand(), 90), 1), "small_handle": (ry(handle(), -90), 1), "small_trigger": (rx(trigger(), 90), 1)}


if __name__ == "__main__":
    for d in ("stl", "step", "../simulator", "../docs/images"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    big, small = big_parts(), small_parts()
    if "--pictures" in sys.argv:
        pictures(big, small)
        sys.exit()
    prints, grams, fine = printables(), 0, True
    for n, (s, count) in prints.items():
        b, v = s.val().BoundingBox(), solid(s)
        good, g = s.solids().size() == 1 and v.isValid(), v.Volume() * 0.00124
        grams, fine = grams + g * count, fine and good
        print(f"  {n} x{count}: {b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm, {g:.0f} g{'' if good else '  <-- BROKEN'}")
    print("every piece is one valid solid:", fine)
    print(f"filament if solid: {grams:.0f} g")
    torque(big)
    for name, pose in POSES.items():
        other = name != "home"
        print(f"overlaps, {name}:", overlaps(big, big_frames(pose), moving_only=other) + overlaps(small, small_frames(pose), moving_only=other) or "none")
    if "--quick" in sys.argv:
        sys.exit()

    for n, (s, _) in prints.items():
        s = s.translate((0, 0, -s.val().BoundingBox().zmin))
        cq.exporters.export(s, os.path.join(HERE, "stl", n + ".stl"), tolerance=0.06, angularTolerance=0.2)
        cq.exporters.export(s, os.path.join(HERE, "step", n + ".step"))
    asm = cq.Assembly(name="robot_arm")
    for parts, frames, shift in ((big, big_frames(HOME), (0, 0, 0)), (small, small_frames(HOME), SMALL_AT)):
        for n, g, s, c in parts:
            asm.add(s, name=("big_" if parts is big else "small_") + n, loc=Loc(V(*shift)) * frames[g], color=cq.Color(*c))
    asm.export(os.path.join(HERE, "step", "robot_arm_assembly.step"))
    models(big + small)
    pictures(big, small)
