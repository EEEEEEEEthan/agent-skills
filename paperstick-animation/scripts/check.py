"""Smoke tests for fixed ink, binary output, pose changes and the reference frame."""

from pathlib import Path
import numpy as np
from PIL import Image
from pen import P, W, camera, layer, page
from actors import body
from rider import horse
from render import load


def static(t):
    if t:
        with layer("unrelated"):
            P((-50, -60), (-100, -100))
    with layer("guard"):
        body(0, 540, 835, 1.8, wait=1)


def check_joins(root):
    def crossing(rear, join):
        def draw(t):
            P((100, 500), (950, 500), w=3, j=0, rear=rear)
            P((350, 300), (700, 300), (700, 700), (350, 700), w=4, f=W, join=join)

        return page(draw, 0)

    base = crossing(False, None)
    result = crossing(True, (20, -18))
    if not np.array_equal(base, crossing(False, (20, -18))) or not np.array_equal(
        base, crossing(True, None)
    ):
        raise ValueError("Only opted-in pairs should change")
    if not (result[496:504, 355:363] < base[496:504, 355:363]).any():
        raise ValueError("Missing overshoot")
    if not (result[496:504, 705:713] > base[496:504, 705:713]).any():
        raise ValueError("Missing gap")

    def clipped(t):
        with camera():
            P((100, 0), (100, 1080), w=6)
        P((200, 15), (200, 40), w=4)

    a = page(clipped, 0)
    if a[:115, :150].min() != 255 or a[895:].min() != 255 or a[:115, 180:].min() != 0:
        raise ValueError("Caption clipping or clip restoration failed")
    draw, n, width = load(root / "examples/cavalry.py")
    if (n, width) != (48, 1920):
        raise ValueError("Bad cavalry duration or width")
    frame = page(draw, 1, width)
    page(draw, 1.08, width)
    if not np.array_equal(frame, page(draw, 1, width)):
        raise ValueError("Crossings must not depend on playback order")
    # Right column of the comparison sheet: two 3x nearest-neighbour crops.
    detail = np.asarray(Image.open(root / "references/junctions.png").convert("L"))
    for y, x, top in [(473, 711, 104), (430, 969, 488)]:
        patch = frame[y - 52 : y + 52, x - 85 : x + 85]
        ref = detail[top : top + 312 : 3, 635:1145:3]
        if np.mean(patch != ref) > 0.002:
            raise ValueError("Inspect the saddle and neck against junctions.png")
    print("Overshoot, gap, clipping, seek stability and wide reference OK.")


def test():
    a = page(static, 0)
    if not np.array_equal(np.unique(a), [0, 255]) or not np.array_equal(
        a, page(static, 1)
    ):
        raise ValueError("Ink must be binary and stable")
    if not np.array_equal(a, page(body_static, 0)):
        raise ValueError("Unexpected impact")
    root = Path(__file__).resolve().parents[1]
    check_joins(root)
    draw, n, width = load(root / "examples/range.py")
    frame = page(draw, 1.35)
    ref = np.asarray(Image.open(root / "references/archer.png").convert("L"))
    delta = np.mean(frame != ref)
    if (
        width != 1080
        or n != 72
        or delta > 0.003
        or np.array_equal(frame, page(draw, 1.75))
    ):
        raise ValueError(f"Check the archer pose and reference. Difference {delta:.4%}")

    def gallop(t):
        horse(540, 820, t, 1.3, 0.2)

    if np.array_equal(page(gallop, 0), page(gallop, 0.2)):
        raise ValueError("Missing gallop")
    print(
        f"Stable black and white strokes. Reference difference {delta:.4%}. Movement OK."
    )


def body_static(t):
    with layer("guard"):
        body(t, 540, 835, 1.8, wait=1, impacts=[(2, 4, -22, 0)])


if __name__ == "__main__":
    test()
