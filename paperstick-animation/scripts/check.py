"""Smoke tests for fixed ink, binary output, pose changes and the reference frame."""

from pathlib import Path
import numpy as np
from PIL import Image
from pen import P, layer, page
from actors import body
from rider import horse
from render import load


def static(t):
    if t:
        with layer("unrelated"):
            P((-50, -60), (-100, -100))
    with layer("guard"):
        body(0, 540, 835, 1.8, wait=1)


def test():
    a = page(static, 0)
    if not np.array_equal(np.unique(a), [0, 255]) or not np.array_equal(
        a, page(static, 1)
    ):
        raise ValueError("Ink must be binary and stable")
    if not np.array_equal(a, page(body_static, 0)):
        raise ValueError("Unexpected impact")
    root = Path(__file__).resolve().parents[1]
    draw, n = load(root / "examples/range.py")
    frame = page(draw, 1.35)
    ref = np.asarray(Image.open(root / "references/archer.png").convert("L"))
    delta = np.mean(frame != ref)
    if n != 72 or delta > 0.003 or np.array_equal(frame, page(draw, 1.75)):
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
