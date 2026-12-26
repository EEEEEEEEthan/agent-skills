"""PaperStick 1.4 — single-stroke Gaussian ink on fixed paper."""

import cairocffi as ca, random, zlib, numpy as np
from math import *
from functools import lru_cache
from contextlib import contextmanager
import ctypes as ct
from pathlib import Path
import subprocess
import tempfile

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
def camera(x=None, y=540, z=1, r=0, clip=True):
    """Match the Cairo knockout and native ink clips at the caption margins."""
    global clip_rows
    previous = clip_rows
    c.save()
    try:
        if clip:
            clip_rows = (115, 895)
            dll.clipping(*clip_rows)
            c.rectangle(0, 115, canvas_width, 780)
            c.clip()
        mid = canvas_width / 2
        with at(mid, 540, r, z), at(-(mid if x is None else x), -y):
            yield
    finally:
        c.restore()
        clip_rows = previous
        dll.clipping(*previous)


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


def _native_ink():
    """Build once per process in a private directory, even on read-only installs."""
    src = Path(__file__).resolve().with_name("ink.cpp")
    with tempfile.TemporaryDirectory(prefix="paperstick-") as tmp:
        lib = Path(tmp) / "ink.so"
        try:
            subprocess.run(
                [
                    "g++",
                    "-std=c++17",
                    "-O3",
                    "-ffast-math",
                    "-fPIC",
                    "-shared",
                    str(src),
                    "-o",
                    str(lib),
                ],
                check=True,
            )
        except FileNotFoundError as exc:
            raise RuntimeError("PaperStick needs g++ with C++17 support") from exc
        return ct.CDLL(str(lib))


dll = _native_ink()
D = ct.c_double
I = ct.c_int
dp = ct.POINTER(D)
dll.sheet.argtypes = [ct.c_void_p, I, I]
dll.clipping.argtypes = [I, I]
dll.stroke.argtypes = [dp, D, D, I, dp, D, D, dp, I]
dll.prepare.argtypes = [dp, I, D, D]
dll.markline.argtypes = [I]
dll.stats.restype = ct.c_longlong
dll.reink.argtypes = []
for _fn in (dll.sheet, dll.clipping, dll.stroke, dll.prepare, dll.markline, dll.reink):
    _fn.restype = None


@lru_cache(60000)
def values(seed):
    return (D * 20)(*rand(seed))


def P(*ps, w=3, f=None, j=1, close=False, simple=False, rear=False, join=None):
    """Mark selected background paths with rear. Signed join lengths at a
    white mask apply at entry and exit in the direction of the rear path."""
    global count
    if join is not None and (
        not f or len(join) != 2 or not all(isfinite(n) and abs(n) <= 1920 for n in join)
    ):
        raise ValueError("join requires a filled outline and two signed pixel lengths")
    if not simple:
        count += 1
    if f:
        trace(ps)
        c.close_path()
        c.set_source_rgb(1, 1, 1)
        if join:
            # Flatten the actual foreground mask in screen coordinates.
            c.save()
            c.identity_matrix()
            edge = [v for op, pt in c.copy_path_flat() if op in (0, 1) for v in pt]
            c.restore()
            surf.flush()
            dll.prepare((D * len(edge))(*edge), len(edge) // 2, *join)
            surf.mark_dirty()
        c.fill()
        if join:
            surf.flush()
            dll.reink()
            surf.mark_dirty()
        close = True
    if not w:
        return
    if close and ps[0] != ps[-1][-2:]:
        ps = (*ps, ps[0])
    x, y = ps[0]
    matrix = (D * 6)(*c.get_matrix())
    surf.flush()
    if rear:
        dll.markline(1)
    try:
        for seg, v in enumerate(ps[1:]):
            if len(v) not in (2, 4, 6):
                raise ValueError("Need a line, quadratic or cubic segment")
            R = values(key * 7933 + count * 391 + seg * 4073 if not simple else 1)
            dll.stroke(matrix, x, y, len(v), (D * 6)(*v), w, j, R, simple)
            x, y = v[-2:]
    finally:
        if rear:
            dll.markline(0)
        surf.mark_dirty()


def E(x, y, a, b=None, w=0, join=None):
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
                join=join,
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
    mid = canvas_width / 2
    with layer("date"):
        label(date, mid, 77, 36)
        for i in [-1, 1]:
            P((mid + 214 * i, 77), (mid + 328 * i, 77), w=2.7)
            star(mid + 196 * i, 77, 6.5)
        label(txt, mid, 969, min(49, 951 / len(txt)))


# The same fibers affect the boundary of each stroke throughout the film.
@lru_cache(2)
def _paper(width):
    rng = np.random.default_rng(3019111)
    grain = rng.normal(0, 28, (1080, width))
    fibers = rng.normal(0, 18, (540, width // 2)).repeat(2, 0).repeat(2, 1)
    return np.clip(139 + grain + fibers, 58, 221).astype("uint8")


def page(draw, t, width=1080):
    global c, key, count, surf, canvas_width, clip_rows
    if width not in (1080, 1920):
        raise ValueError("Use 1080 or 1920 for WIDTH")
    canvas_width = width
    clip_rows = (0, 1080)
    key = 103
    count = 0
    pixels = np.full((1080, width), 0xFFFFFFFF, dtype=np.uint32)
    surf = ca.ImageSurface.create_for_data(
        pixels.view(np.uint8), ca.FORMAT_RGB24, width, 1080
    )
    c = ca.Context(surf)
    dll.sheet(pixels.ctypes.data, width, 1080)
    draw(t)
    surf.flush()
    return ((pixels & 255) > _paper(width)).astype("uint8") * 255
