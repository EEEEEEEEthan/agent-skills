"""An archer at the practice range. No external assets or fonts."""

from math import pi, sin, exp
from pen import P, E, at, camera, layer, s
from actors import archer, arrow, rays, ground

DURATION = 3.0
LOOSE = 1.4
HIT = 1.65


def target(t):
    dt = max(t - HIT, 0)
    with layer("target"), at(200, 836, 0.018 * sin(34 * dt) * exp(-6 * dt)):
        P((-60, 0), (0, -224), (58, 0), w=6)
        P((2, -4), (0, -509), w=6)
        P((-72, 3), (77, 2), w=1.8)
        with at(0, -492):
            E(-8, 0, 66, 113, 4.3)
            for r in (110, 83, 54, 23):
                E(0, 0, r * 0.55, r, 3.5)
            if t >= HIT:
                arrow(3, -2, pi + 0.048 * sin(dt * 67) * exp(-6 * dt), 1.4, False)
                rays(4, -2, dt / 0.32)


def draw(t):
    with camera(540, 540, 1 + 0.046 * s(0, LOOSE, t) - 0.046 * s(LOOSE, HIT, t)):
        with layer("land"):
            E(409, 248, 63, 63, 1.95)
            P(
                (-20, 655),
                (218, 570, 328, 498),
                (400, 557),
                (581, 613, 830, 488),
                (1148, 664),
                w=1.8,
            )
            for k in range(7):
                P((324 - k * 9, 508 + k * 6), (337 - k * 9, 522 + k * 5), w=1.5)
            ground(530, 758, 0.96)
        target(t)
        # Release at u=.82. Hand the arrow to the flight layer at release.
        with layer("archer"):
            u = 0.82 + (t - LOOSE) * (0.66 if t < LOOSE else 1.6)
            archer(min(u, 1.19), 750, 844, 2.05, detach=True)
        if LOOSE <= t < HIT:
            with layer("flight"):
                k = (t - LOOSE) / (HIT - LOOSE)
                arrow(
                    520 - 317 * k,
                    335 - 4 * k + 11 * k * k,
                    pi + (4 - 22 * k) / 317,
                    1.4,
                )
