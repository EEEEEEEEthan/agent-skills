"""PaperStick v1.3 • restored dip pen. Width and worn edges, no fill tones."""

import cairocffi as ca, random, zlib, numpy as np
from math import *
from functools import lru_cache
from contextlib import contextmanager
from PIL import Image

W = 1


def clamp(u):
    return min(1, max(0, u))


def s(a, b, t):
    u = clamp((t - a) / (b - a))
    return u * u * (3 - 2 * u)


def pulse(a, b, t):
    return s(a, (a + b) / 2, t) * s(b, (a + b) / 2, t)


def ler(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def polar(a, r, L):
    return a[0] + L * cos(r), a[1] + L * sin(r)


def chain(a, b, L, side):
    x, y = b[0] - a[0], b[1] - a[1]
    d = max(0.001, hypot(x, y))
    k = side * sqrt(max(0, L * L - 0.25 * d * d)) / d
    return a[0] + x * 0.5 - y * k, a[1] + y * 0.5 + x * k


@contextmanager
def at(x=0, y=0, r=0, z=1, flip=False, sy=None):
    c.save()
    c.translate(x, y)
    c.rotate(r)
    c.scale(-z if flip else z, sy if sy != None else z)
    try:
        yield
    finally:
        c.restore()


@contextmanager
def camera(x=540, y=540, z=1, r=0, clip=True):
    c.save()
    if clip:
        c.rectangle(0, 115, 1080, 780)
        c.clip()
    with at(540, 540, r, z), at(-x, -y):
        yield
    c.restore()


@contextmanager
def layer(name):
    global key, count
    old = key, count
    key = zlib.crc32(str(name).encode(), key)
    count = 0
    try:
        yield
    finally:
        key, count = old


@lru_cache(50000)
def rand(seed):
    a = random.Random(seed)
    return [a.uniform(-1, 1) for _ in range(20)]


def trace(ps):
    x, y = ps[0]
    c.move_to(x, y)
    for v in ps[1:]:
        if len(v) == 2:
            c.line_to(*v)
        elif len(v) == 4:
            a, b, u, h = v
            c.curve_to(
                (x + 2 * a) / 3, (y + 2 * b) / 3, (u + 2 * a) / 3, (h + 2 * b) / 3, u, h
            )
        else:
            c.curve_to(*v)
        x, y = v[-2:]


def P(*ps, w=3, f=None, j=1, close=False):
    global count
    count += 1
    if f:
        trace(ps)
        c.close_path()
        c.set_source_rgb(1, 1, 1)
        c.fill()
        close = True
    if not w:
        return
    c.set_source_rgb(0, 0, 0)
    if close and ps[0] != ps[-1][-2:]:
        ps = (*ps, ps[0])
    x, y = ps[0]
    for seg, v in enumerate(ps[1:]):
        u, h = v[-2:]
        dx = u - x
        dy = h - y
        d = hypot(dx, dy)
        if d < 0.01:
            x, y = u, h
            continue
        R = rand(key * 7933 + count * 391 + seg * 4073)
        ax = ay = bx = by = 0
        mx = dx
        my = dy
        if len(v) == 4:
            mx = 2 * (v[0] - x)
            my = 2 * (v[1] - y)
            bx = dx - mx
            by = dy - my
        if len(v) == 6:
            mx = 3 * (v[0] - x)
            my = 3 * (v[1] - y)
            bx = 3 * (x - 2 * v[0] + v[2])
            by = 3 * (y - 2 * v[1] + v[3])
            ax = dx - bx - mx
            ay = dy - by - my
        drag = min(d * 0.17, w * 0.84 + 1.5, 9) * j

        def end(a):
            return (
                0.23 * w
                if d < 13
                else drag * (-0.79 if a < -0.71 else (0.23 if a < 0.26 else 2.12 * a))
            )

        start, stop = end(R[0]), end(R[1])
        n = max(5, min(78, ceil(d / 4) + 3))
        L = []
        B = []
        extra = []
        weight = w * (0.93 + 0.13 * R[6]) * (0.88 if w > 5 else 1)
        for i in range(n + 1):
            r = i / n
            t = r + ((start + stop) * r - start) / d
            tx = (3 * ax * t + 2 * bx) * t + mx
            ty = (3 * ay * t + 2 * by) * t + my
            l = max(0.01, hypot(tx, ty))
            nx = -ty / l
            ny = tx / l
            q = j * (
                0.75 * R[2] * (1 - t)
                + R[3] * 0.85 * t
                + 4 * t * (1 - t) * R[4] * min(2.2, d * 0.021)
                + 0.16 * sin(8 * t + R[5] * pi)
            )
            xx = x + t * (mx + t * (bx + t * ax)) + nx * q
            yy = y + t * (my + t * (by + t * ay)) + ny * q
            a = (
                weight
                * 0.5
                * (1 + 0.18 * sin(5.7 * t + R[7] * pi) + 0.05 * sin(12 * t + R[8]))
            )
            if not i or i == n:
                a *= 0.14 if d > 17 else 0.64
            elif (i == 1 or i == n - 1) and n > 8:
                a *= 0.77
            L.append((xx + a * nx, yy + a * ny))
            B.append((xx - a * nx, yy - a * ny))
            if d > 25 and R[9] > 0.02 and 0.14 + R[10] * 0.12 < r < 0.83 + R[11] * 0.14:
                e = (
                    (1 if R[12] > 0 else -1)
                    * j
                    * (weight * 0.66 + 1.08 + 0.6 * sin(6 * t))
                )
                extra.append((xx + nx * e, yy + ny * e))
        trace(L + B[::-1])
        c.fill()
        if len(extra) > 1 and w >= 2:
            trace(extra)
            c.set_line_width(min(1.35, 0.45 + 0.10 * w))
            c.stroke()
        if R[14] > 0.29 and d > 25 and w > 2:
            a, b = L[-2]
            trace(
                [
                    (a, b),
                    (a - ny * min(10, d * 0.2) * j, b + nx * min(10, d * 0.2) * j),
                    B[-2],
                ]
            )
            c.fill()
        x, y = u, h


def E(x, y, a, b=None, w=0):
    b = a if b != None else a
    if w:
        with at(x, y):
            P(
                (a, 0),
                (a, 0.56 * b, 0.55 * a, b, 0, b),
                (-0.57 * a, b, -a, 0.52 * b, -a, 0),
                (-a, -0.57 * b, -0.54 * a, -b, 0, -b),
                (0.57 * a, -b, a, -0.53 * b, a, 0),
                w=w,
                f=W,
                j=0.7,
            )
    elif min(a, b) > 0.01:
        with at(x, y, 0, a, sy=b):
            c.set_source_rgb(0, 0, 0)
            c.arc(0, 0, 1, 0, tau)
            c.fill()


def label(text, x, y, size):
    with at(x, y):
        c.select_font_face("Noto Serif CJK SC", 0, 1)
        c.set_font_size(size)
        a, b, u, h, _, _ = c.text_extents(text)
        c.move_to(-a - u * 0.5, -b - h * 0.5)
        c.set_source_rgb(0, 0, 0)
        c.show_text(text)


def star(x, y, z):
    with at(x, y, 0, z / 10):
        P((0, -14), (0.2, 14), w=3.1)
        P((-10, 0), (10, 0), w=2.6)


def legend(date, txt):
    with layer("date"):
        label(date, 540, 77, 36)
        for i in [-1, 1]:
            P((540 + 214 * i, 77), (540 + 328 * i, 77), w=2.7)
            star(540 + 196 * i, 77, 6.5)
        label(txt, 540, 969, min(49, 951 / len(txt)))


# The same fibers affect the boundary of each stroke throughout the film.
rng = np.random.default_rng(3019111)
grain = rng.normal(0, 17, (1080, 1080))
paper = np.clip(
    141 + grain + rng.normal(0, 11, (540, 540)).repeat(2, 0).repeat(2, 1), 60, 223
).astype("uint8")


def page(draw, t):
    global c, key, count
    key = 103
    count = 0
    # Opaque RGB surface for white knockouts
    surf = ca.ImageSurface(ca.FORMAT_RGB24, 2160, 2160)
    c = ca.Context(surf)
    c.scale(2, 2)
    c.set_source_rgb(1, 1, 1)
    c.paint()
    c.set_line_join(1)
    c.set_line_cap(1)
    draw(t)
    surf.flush()
    img = (
        Image.frombuffer("RGB", (2160, 2160), surf.get_data(), "raw", "BGRX", 0, 1)
        .getchannel("G")
        .resize((1080, 1080), Image.Resampling.BOX)
    )
    return (np.asarray(img) > paper).astype("uint8") * 255
