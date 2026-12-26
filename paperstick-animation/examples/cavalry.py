"""A tracking shot. At t=1 the ridge overshoots the saddle and stops short of the neck."""

from math import sin, cos
from pen import E, P, at, layer, pulse, s
from actors import ground
from rider import horse

WIDTH = 1920
DURATION = 2.0


def hills(t, move):
    with layer("weald"):
        x = 1420 - move * 0.13
        E(x, 320, 91, 91, 1.94)
        for j in range(2):
            a = x - 133 + j * 70 + t * 4
            h = 347 + 22 * j
            P((a, h), (a + 33, h - 1, a + 63, h - 1), (a + 125, h - 2), w=1.36)
        for j in range(6):
            a = 465 + 73 * j + 22 * t - move * 0.19
            h = 264 + sin(2 * j) * 28
            v = sin(t * 5 + j) * 10
            P(
                (a - 17, h - v),
                (a - 9, h - 6, a, h + 1),
                (a + 9, h - 8, a + 14, h - v),
                w=2.4,
            )
        # Only the two ridgelines participate in imperfect occlusion.
        with at(-move * 0.18, 555):
            P(
                (-640, 22),
                (-200, -151, 146, -76),
                (430, -185, 734, -41),
                (990, -110, 1180, -42),
                (1592, -184, 1877, -83),
                (2275, -111, 3000, -31),
                w=1.67,
                rear=True,
            )
        with at(-move * 0.34, 555):
            P(
                (-605, 90),
                (0, -117, 417, 19),
                (633, -37, 986, 25),
                (1570, -88, 2021, -15),
                (2589, -74, 3030, 0),
                w=1.99,
                rear=True,
            )
            for j in range(4):
                with at(220 + j * 643, 3 + 18 * cos(j)):
                    for k in range(9):
                        a = k * 12
                        b = sin(k * 17) * 13
                        P(
                            (a, 24),
                            (a - 8, b + 10, a + 6, b - 6),
                            (a + 13, b + 1, a + 12, 24),
                            w=1.52,
                        )
                    P((-40, 30), (67, 17, 189, 34), w=1.42)


def draw(t):
    # Anchor the pose and camera to the approved Hastings close-up.
    dt = t - 1
    phase = 12 + dt
    jolt = pulse(11.84, 12.14, 12) * sin(66 * 12)
    cx = 922 + 56 * 0.58 + 22 * jolt
    cy = 550 + 9 * jolt
    zoom = 1.05 + 0.067 * s(0, 1.7, 0.58)
    pitch = -0.067 - 0.19 * pulse(11.89, 12.46, phase)
    with at(960, 510, -0.025, zoom), at(-cx, -cy):
        hills(phase, 830 * dt)
        with layer("grass"):
            ground(940, 821, 1.45, move=700 * dt)
        with at(
            768 + 236 * dt,
            857,
            pitch,
        ):
            horse(0, 0, phase, 1.82, 0.31, lance=2, chevrons=True)
