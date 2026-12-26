from pen import *


def limb(a, b, d, w=5.65):
    P(a, b, d, w=w)
    E(*d, w * 0.46)


def leg(hip, foot, bend=2):
    x, y = ler(hip, foot, 0.49)
    dx = foot[0] - hip[0]
    dy = foot[1] - hip[1]
    l = max(1, hypot(dx, dy))
    k = x + dy * bend / l, y - dx * bend / l
    P(hip, k, w=0)  # Reserve the stroke index without a second contour.
    limb(hip, k, foot, 5.86)
    P(k, foot, w=0)


def arm(sh, g, side=1, l=46):
    limb(sh, chain(sh, g, l, side), g, 5.37)
    E(*g, 4.1)


def spine(hip, sh):
    P(hip, sh, w=6.28)
    with at(*hip):
        P((-7, -7), (9, -7), (9, -1), (-7, 1), f=W, w=2)
        E(5, -4, 2.8, 2.2, 1.4)


def helm(x, y, a=0, blink=0):
    with at(x, y, a), layer("mail"):
        P(
            (-29, -8),
            (-32, 24),
            (-42, 36),
            (-3, 40),
            (21, 30),
            (26, 10),
            (24, -9),
            f=W,
            w=3.6,
        )
        P((-12, -4), (23, -4), (27, 14), (22, 23), (7, 26), (-10, 18), f=W, w=2.4)
        with layer("eye"):
            if blink < 0.68:
                P((-4, 4), (22, 3), w=2.5)
                E(14, 8, 2.47, 3.3)
            else:
                P((-3, 7), (7, 12, 16, 7), w=1.95)
        P((-10, 18), (7, 23, 25, 17), (22, 30), (6, 35), (-12, 26), f=W, w=2.6)
        for i in range(4):
            for k in range(3):
                u = -26 + 4.7 * i + (k % 2) * 1.9
                v = 8 + k * 7 + 1.8 * i
                P((u, v), (u + 1, v + 4, u + 3, v + 1), w=1.23)
            P((-6 + 6 * i, 24), (-4 + 6 * i, 28), w=1.17)
        P(
            (-34, -2),
            (-30, -26, -13, -32, 1, -43),
            (11, -30, 29, -30, 32, -2),
            f=W,
            w=3.7,
        )
        P((-28, -9), (-24, -24, -8, -33), w=0)
        P((-10, -3), (-9, -24, 0, -39), w=1.6)
        P((3, -37), (12, -19, 11, -6), w=1.6)
        P((-35, -6), (-13, -10, 33, -6), (35, 2), (-1, 0, -34, 3), f=W, w=2.4)
        for u in (-26, -9, 7, 29):
            E(u, -2, 1.3)
        P((20, -5), (26, -6), (29, 17), (22, 19), f=W, w=2)
        for j in range(4):
            P((-24 + 3 * j, -16 - j), (-20 + 3 * j, -12 - j), w=1.17)


def hood(x, y, r=0):
    with at(x, y, r), layer("hood"):
        P((-18, -4), (-21, 16), (-11, 23), (5, 26), (17, 20), (21, -4), f=W, w=3.45)
        P((-9, 1), (19, -1), (21, 12), (7, 18), (-9, 11), f=W, w=3.25)
        P((-5, 6), (15, 3), w=2.35)
        E(11, 7, 2.18, 2.9)
        P((-13, 10), (2, 17, 19, 11), (18, 22), (7, 26), (-10, 21), f=W, w=2.65)
        P((-6, 17), (9, 22, 16, 16), w=1.34)
        P((-27, -5), (-20, -20, -4, -32), (3, -32), (20, -21, 26, -6), f=W, w=3.65)
        P((-8, -11), (-6, -22, -1, -28), w=1.55)
        P((3, -28), (11, -20, 12, -12), w=1.2)
        P(
            (-24, -11),
            (8, -14, 24, -13),
            (32, -7),
            (23, 1),
            (-20, 3),
            (-28, 1),
            f=W,
            w=3.8,
        )
        P((-26, -6), (1, -7, 28, -8), w=1.86)
        E(7, -3, 3.8, 3.8, 1.7)
        for i in range(3):
            P((-20 + 4 * i, -14), (-14 + 4 * i, -20), w=1.2)


def scarf(x, y, t, length=0.75, double=True, z=0.68):
    with at(x, y, 0, z), layer("silk"):

        def p(i, d):
            return (
                -length * (11 + i * 119),
                d + i * (8 + 9 * cos(t * 9)) + sin(i * 7 - t * 14) * i * 13,
            )

        def q(i, j, d):
            return (*p(i + (j - i) / 3, d), *p(j - (j - i) / 3, d), *p(j, d))

        if double:
            P(
                p(0.10, 8),
                q(0.1, 0.55, 10),
                q(0.55, 0.96, 13),
                p(0.83, 20),
                p(1.04, 24),
                q(0.94, 0.56, 26),
                q(0.56, 0.12, 15),
                f=W,
                w=2.6,
            )
        P(
            p(0, -2),
            q(0, 0.5, -2),
            q(0.5, 1, -2),
            p(0.82, 6),
            p(0.98, 14),
            q(0.98, 0.5, 14),
            q(0.5, 0, 14),
            f=W,
            w=3.1,
        )
        P(p(0.13, 8), q(0.13, 0.57, 8), w=1.6)
        if double:
            for i in (0.67, 0.72):
                P(p(i, -1), p(i + 0.035, 13), w=1.8, j=0.45)
        P((-20, -5), (6, 5, 21, -5), (18, 10), (-1, 17, -21, 7), f=W, w=3.4)
        P((-13, 3), (-9, 7, 8, 7), w=1.45)


def arrow(x, y, r=0, z=1, tip=True):
    with at(x, y, r, z), layer("shaft"):
        P((-10, 0), (-174, 0), w=4)
        if tip:
            P((1, 0), (-24, -8), (-19, 0), (-24, 8), f=W, w=3)
        for i in (1, -1):
            P((-130, 0), (-148, i * 8), (-178, i * 9), (-168, 0), f=W, w=2.2)
            for k in (0, 8):
                P((-144 - k, 0), (-154 - k, i * 7), w=1.4)


def rays(x, y, t):
    if 0 <= t < 1:
        with layer("shock"), at(x, y):
            for i in range(10):
                r = i * tau / 10 + sin(i) * 0.13
                d = 12 + (40 + 14 * sin(i * 7)) * t
                P(
                    polar((0, 0), r, d),
                    polar((0, 0), r, d + 39 * (1 - t)),
                    w=3 * (1 - t),
                )


def ground(x, y, z=1, move=0):
    with at(x, y, 0, z), layer("dryground"):
        q = random.Random(71)
        for i in range(46):
            X = (q.uniform(-700, 700) - move) % 1300 - 650
            Y = q.uniform(0, 126)
            if i % 13 == 1:
                P((X, Y), (X + 5, Y - 5), (X + 11, Y), w=1.65, j=0.48)
            elif i % 17 == 0:
                for k in [-1, 0, 1]:
                    P(
                        (X, Y),
                        (X + 2 * k, Y - 7 + 2 * k * k, X + 8 * k, Y - 12 + 3 * k * k),
                        w=1.56,
                    )
            else:
                P((X, Y), (X + q.uniform(8, 57), Y), w=q.uniform(1.15, 2.4), j=0.4)


def shadow(a):
    with layer("grounding"):
        P((-a * 0.90, 2), (-a * 0.32, 3, a * 0.24, 1), w=1.58, j=0.6)
        P((a * 0.38, 1), (a * 0.97, 0.3), w=1.6)
        P((-a * 0.43, 5), (a * 0.1, 4), w=1.2)


def archer(u, x, y, z, *, detach=False):
    lift = s(-0.07, 0.44, u)
    pull = s(0.20, 0.75, u)
    release = s(0.81, 0.91, u)
    tremor = pulse(0.81, 1.07, u)
    with at(x, y, 0, z, True), layer("marksman"):
        shadow(59)
        hip = (0, -169 - 3 * pull + 4 * tremor)
        sh = (8 - 12 * pull - 5 * tremor, hip[1] - 66 + 3 * (1 - lift))
        leg(hip, (-29, -3.3), 1.2 - 4 * tremor)
        leg(hip, (53, -8), 7.1 - 4 * pull + 3 * tremor)
        spine(hip, sh)
        with at(hip[0] - 11, hip[1] - 4, -0.41, 0.91), layer("quiver"):
            for k in range(4):
                with at((k - 2) * 3, 0, (k - 1) * 0.15):
                    P((0, 1), (0, -42), w=2)
                    P(
                        (0, -26),
                        (-4, -31),
                        (-4, -43),
                        (0, -39),
                        (4, -46),
                        (4, -34),
                        f=W,
                        w=1.55,
                    )
            P((-10, -27), (10, -26), (7, 7), (-6, 6), f=W, w=3.2)
            P((-12, -28), (11, -26), w=4.5)
            for k in range(3):
                P((-7, -21 + k * 5), (6, -15 + k * 5), w=1.8)
        hood(sh[0] + 3, sh[1] - 31, 0.14 * (1 - lift) - 0.028 * pull + 0.035 * tremor)
        angle = 0.713 * (1 - lift) - 0.047 - 0.104 * tremor
        h = polar(sh, angle, 82 + 4 * tremor)
        arm(sh, h, 1, 41)
        with at(*h, angle), layer("bow"):
            flex = pull * (1 - release)
            draw = (
                -18
                - 68 * flex
                + release * 10 * sin((u - 0.83) * 93) * exp(-max(0, u - 0.91) * 21)
            )
            span = 88 - 13 * flex
            for a in [-1, 1]:
                edge = (-17 - 19 * flex, a * span)
                P(
                    (0, 0),
                    (
                        1,
                        a * 26,
                        -8 - 19 * flex,
                        a * 55,
                        -21 - 22 * flex,
                        a * (span - 13),
                    ),
                    (-24 - 20 * flex, a * (span - 7), *edge),
                    w=6.4,
                )
                P((draw, -5), edge, w=2.92)
                P((edge[0] - 3, edge[1] - 4 * a), (edge[0] + 3, edge[1] - 2 * a), w=2)
            P((0, -11), (0, 10), w=7.5)
            if u < (0.82 if detach else 1.06):
                arrow(draw + 115 + max(0, u - 0.82) ** 2 * 4260, -5, 0, 0.683)
            E(0, 0, 4.3, 5.64)
        nock = polar(polar(h, angle, -18 - 68 * pull - 32 * release), angle - pi / 2, 5)
        elbow = (
            sh[0] - 38 * pull - 25 * release,
            sh[1] + 8 + 16 * (1 - pull) - 7 * tremor,
        )
        limb(sh, ler(chain(sh, nock, 41, 1), elbow, s(0.24, 0.82, pull)), nock, 5.33)
        E(*nock, 4.1, 4.2, 2)


def flask(x, y, a, z=1):
    with at(x, y, a, z), layer("waterskin"):
        P(
            (-6, 0),
            (-8, 16),
            (-16, 24, -42, 49, -20, 64),
            (4, 81, 31, 69, 23, 42),
            (19, 23, 7, 21),
            (6, 0),
            f=W,
            w=3.6,
        )
        P((-23, 44), (-24, 66, -3, 66), (12, 66, 17, 56), w=1.86)
        P((-9, 18), (-24, 38, -29, 54, -14, 65), w=1.5)
        P((-6, 19), (23, 41, 20, 56), w=1.3)
        for i in range(5):
            P((-19 + i * 3, 49 + i * 2), (-24 + i * 3, 52 + i * 2), w=1.25)
            P((-16 + 2 * i, 27 + i * 2), (-7 + 3 * i, 22 + i * 2), w=1.12)
        P((-9, 1), (-9, 7), (9, 7), (9, 0), f=W, w=2)
        P((-9, 13), (8, 12), w=3)
        P((-5, 11), (-42, 13, -26, 45, -36, 54), w=1.7)


def shield(x, y, a=0, z=1, hits=()):
    with at(x, y, a, z), layer("kite"):
        P(
            (-48, -59),
            (-25, -70, 44, -60),
            (55, 5, 18, 68, 5, 97),
            (-35, 59, -55, 9, -48, -59),
            join=(10, -12),
            f=W,
            w=4.5,
        )
        P(
            (-40, -60),
            (-6, -74, 49, -59),
            (54, 17, 31, 61, 6, 96),
            (-28, 47, -43, 12, -40, -60),
            f=W,
            w=3.6,
        )
        P(
            (-34, -54),
            (0, -65, 43, -54),
            (47, 21, 24, 56, 6, 82),
            (-25, 34, -35, 5, -34, -54),
            f=W,
            w=2.2,
        )
        P(
            (-4, -58),
            (12, -58),
            (11, -21),
            (43, -23),
            (44, -6),
            (12, -6),
            (12, 71),
            (6, 82),
            (-4, 63),
            (-4, -6),
            (-32, -6),
            (-34, -22),
            (-4, -21),
            f=W,
            w=3,
            j=0.72,
        )
        P((-0.5, 2), (0, 49), w=1.32)
        P((14, -17), (38, -18), w=1.2)
        for k in range(5):
            P((-2, 35 + k * 5), (8, 26 + k * 5), w=1.28)
            P((-31 + k * 0.7, -39 + k * 4), (-16 + k * 0.4, -53 + k * 4), w=1.1)
        P((-51, -49), (-52, 6, -29, 41), w=1.26)
        P((50, -58), (54, -23, 49, 3), w=1.1)
        for u, v in [
            (-36, -55),
            (3, -62),
            (45, -53),
            (45, -12),
            (-34, -13),
            (34, 33),
            (-21, 31),
            (6, 85),
        ]:
            E(u, v, 1.8)
        for i, (u, v, ang, dt) in enumerate(hits):
            if dt >= 0:
                E(u, v, 4.6)
                arrow(
                    u - 13, v, ang + pi + sin(dt * 54) * 0.3 * exp(-dt * 8), 0.86, False
                )
                rays(u, v, dt / 0.38)


def relic(x, y, a, z):
    with at(x, y, a, z), layer("relic"):
        P((-5, 0), (-5, -261), (5, -261), (5, 0), f=W, w=2.9)
        P((-6, -246), (7, -246), (8, -225), (-8, -225), f=W, w=3)
        P(
            (-10, -239),
            (-7, -291),
            (-40, -289),
            (-43, -308),
            (-7, -305),
            (-9, -334),
            (10, -334),
            (7, -305),
            (41, -308),
            (40, -289),
            (7, -291),
            (10, -239),
            f=W,
            w=3.4,
        )
        for u, v in [(0, -327), (0, -250), (-34, -298), (34, -298)]:
            E(u, v, 3)
        E(0, -298, 9, 9, 2.3)
        E(0, -298, 5, 5, 1.5)


def cross(x, y, b, a, H):
    with at(x, y):
        P(
            (-b, -a),
            (b, -a),
            (b, -b),
            (a, -b),
            (a, b),
            (b, b),
            (b, H),
            (-b, H),
            (-b, b),
            (-a, b),
            (-a, -b),
            (-b, -b),
            f=W,
            w=2.1,
            j=0.58,
        )


def spear(x, y, a):
    with at(x, y, a):
        P((0, 98), (0, -155), w=5)
        P((0, -182), (-6, -156), (0, -149), (6, -156), f=W, w=3)


def banner(x, y, t, z=1, east=False):
    with at(x, y, 0.12 + 0.024 * sin(t * 6), z), layer("banner"):
        P((0, 102 if not east else 0), (0, -226), w=5.6)
        P((0, -258), (-7, -229), (0, -222), (8, -228), f=W, w=3.8)

        def pt(i, b):
            return (144 if east else -177) * i, -215 + 56 * b + sin(
                i * 7 - t * 8
            ) * i * 13 + 17 * i

        P(
            *[pt(i / 12, 0) for i in range(13)],
            pt(0.75, 0.47),
            pt(1.05, 1),
            *[pt(i / 12, 1) for i in range(11, -1, -1)],
            f=W,
            w=3.8
        )
        if east:
            with at(33, -184):
                P(
                    *[
                        (
                            sin(j * pi / 8) * (12 if j % 2 == 0 else 6),
                            cos(j * pi / 8) * (12 if j % 2 == 0 else 6),
                        )
                        for j in range(16)
                    ],
                    w=1.94,
                    close=True,
                    j=0.5
                )
                E(0, 0, 2.1)
            for dy in (0.1, 0.9):
                P(*[pt(i / 12, dy) for i in range(10)], w=1.85)
        else:
            for dy in (0.37, 0.59):
                for a, b in ((0.01, 0.15), (0.23, 0.76)):
                    P(*[pt(a + (b - a) * k / 6, dy) for k in range(7)], w=2.3)
            for i in (0.15, 0.23):
                P(pt(i, 0.02), pt(i, 0.37), w=2.4)
                P(pt(i, 0.59), pt(i, 0.99), w=2.4)


def cycle(seq, t):
    v = t % 1 * len(seq)
    i = int(v)
    r = v - i
    return tuple(
        b
        + 0.5
        * r
        * (d - a + r * (2 * a - 5 * b + 4 * d - e + r * (3 * (b - d) + e - a)))
        for a, b, d, e in zip(*(seq[k % len(seq)] for k in range(i - 1, i + 3)))
    )


def gait(t):
    return cycle(
        [
            (46, -4),
            (23, -4),
            (0, -4),
            (-23, -4),
            (-46, -4),
            (-39, -22),
            (-6, -24),
            (35, -16),
        ],
        t,
    )


def body(t, x, y, z, p=0, job=0, wait=0, block=0, night=0, *, impacts=(), lift_at=0.15):
    """Times are local seconds. Each impact is (time, x, y, angle) in shield space."""
    with at(x, y, 0, z):
        clock = t * 0.97 + p
        stride = 1 - wait
        jolt = sum(
            s(i - 0.04, i, t) * (1 - s(i, i + 0.42, t)) for i, _, _, _ in impacts
        )
        hip = (0, -171 + stride * 4 * cos(clock * 2 * tau) + block * 17 + night * 102)
        sh = (
            4 + block * 10 - 17 * jolt + night * 11,
            hip[1] - 64 + night * 5 + sin(t * 5 + p) * 1.48,
        )
        shadow(104 if night else 78)
        for i in [0, 1]:
            with layer("leg" + str(i)):
                a, b = gait(clock + 0.5 * i)
                dest = (-48, -3) if not i else (52, -4)
                if night:
                    limb(
                        hip,
                        (-61, -57) if not i else (57, -79),
                        (-73, -3) if not i else (98, -3),
                    )
                else:
                    bend = clamp((-b - 4) / 19)
                    foot = ler(dest, (a * 0.99, b - 2 * bend), stride)
                    leg(hip, foot, bend * 30 * stride + 2.7 + block * (10 if i else -2))
        spine(hip, sh)
        if job:
            g = (sh[0] + 54, sh[1] + 46)
            if job == 2:
                relic(
                    g[0] - 9,
                    hip[1] + 135,
                    0.052 + 0.027 * sin(t * 4 + p),
                    1 if block else 1.15,
                )
            if job == 1:
                spear(*g, 0.105 + 0.043 * sin(t * 5 + p))
            if job == 3:
                banner(*g, t, 0.83)
            arm(sh, g, 1, 43)
        elif not night:
            hand = (-27 + stride * 14 * cos(tau * clock), hip[1] + 8 * block)
            arm(sh, hand, -1, 43.2)
            flask(*hand, 0.22 + stride * 0.27 * cos(tau * clock), 0.64)
        tilt = 0.13 + 0.17 * block - 0.22 * jolt + 0.027 * cos(t * 6 + p)
        if night:
            u = t - lift_at
            lift = s(0, 0.97, u) * (1 - s(1.76, 2.77, u))
            sag = s(2.28, 3.47, u)
            mx, my = 78 + 26 * lift, hip[1] - 24 - lift * 45
            aa = 0.19 + lift * 2.78 + 0.107 * pulse(0.81, 1.74, u) * sin(t * 23)
            g = polar((mx, my), aa + pi / 2, 22)
            arm(sh, g, 1, 50)
            flask(mx, my, aa, 0.78)
            with at(*g, aa, 0.77):
                P((-11, -5), (6, -8), (12, -3), (8, 7), (-7, 9), (-12, 3), f=W, w=3)
                P((-8, 1), (0, 2, 6, 0), w=1.9)
            tilt = 0.28 + 0.48 * sag - 0.46 * lift
            limb(sh, (sh[0] - 7, -88), (57, -78))
        with at(*polar(sh, tilt - pi / 2, 30.7), tilt, 0.738):
            helm(0, 0, 0, pulse(1.95, 2.35, u) if night else 0)
        scarf(*sh, t * 0.61, 1 if not job else 0.56, job == 0)
        if night:
            with at(-118, -76):
                shield(0, 0, 0.17, 0.79)
                for u, v, a in ((-4, -18, 0.87), (9, 9, 0.74)):
                    E(u, v, 4)
                    arrow(u - 5, v - 6, pi + a, 0.68, False)
        else:
            center = (
                sh[0] + 45 + 12 * block,
                sh[1] + 49 - 26 * block + 4 * sin(t * 6 + p),
            )
            arm(sh, center, 1, 42)
            hits = [(u, v, angle, t - tm) for tm, u, v, angle in impacts]
            shield(*center, -0.125 - 0.19 * block + 0.14 * jolt, 0.765, hits)
