"""Render one trusted episode and check every decoded frame against its source."""

import argparse
import hashlib
import importlib.util
import json
import subprocess as sp
import sys
import tempfile
from pathlib import Path
from PIL import Image
from pen import page

FPS = 24
HEIGHT = 1080


def load(path):
    sys.path.insert(1, str(path.parent.resolve()))
    spec = importlib.util.spec_from_file_location("episode", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    n = round(module.DURATION * FPS)
    if n < 1 or not callable(module.draw):
        raise ValueError("Episode needs DURATION in seconds and draw(t)")
    width = getattr(module, "WIDTH", 1080)
    if type(width) is not int or width not in (1080, 1920):
        raise ValueError("Use 1080 or 1920 for WIDTH")
    return module.draw, n, width


def verify(file, n, audio, expected, width):
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(file)]
        )
    )["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    if (video["width"], video["height"], video["avg_frame_rate"]) != (
        width,
        HEIGHT,
        "24/1",
    ) or abs(float(video["duration"]) - n / FPS) > 0.001:
        raise ValueError("Bad dimensions, rate or duration")
    if audio:
        sound = next(s for s in streams if s["codec_type"] == "audio")
        if abs(float(sound["duration"]) - n / FPS) > 1 / FPS:
            raise ValueError("Audio duration mismatch")
    digest = hashlib.sha256()
    with sp.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(file),
            "-an",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    ) as p:
        for i in range(n):
            data = p.stdout.read(width * HEIGHT * 3)
            if len(data) != width * HEIGHT * 3:
                raise ValueError(f"Short decode at {i}")
            digest.update(data)
        if p.stdout.read() or p.wait() or digest.digest() != expected:
            raise ValueError("Decoded RGB differs from the binary source")
    print(f"Verified {n} frames at 24 fps. Decoded RGB SHA256 {digest.hexdigest()}")


def render(draw, n, out, audio, master, width):
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        dest = Path(tmp) / "film.mp4"
        args = f"ffmpeg -nostdin -v error -f rawvideo -pix_fmt gray -video_size {width}x{HEIGHT} -framerate 24 -i pipe:0".split()
        if audio:
            args += [
                "-i",
                str(audio),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-af",
                "apad",
                "-t",
                str(n / FPS),
            ]
            args += ["-c:a", "alac"] if master else ["-c:a", "aac", "-b:a", "224k"]
        args += ["-c:v", "libx264", "-preset", "fast", "-threads", "3"]
        if master:
            args += "-vf scale=out_range=tv,format=yuv420p -qp 0".split()
        else:
            # Quantization errors fall outside the visible limited range.
            # Verify pixel identity after decoding instead of trusting the flags.
            args += "-vf scale=in_range=full:out_range=full,format=yuv420p,setparams=range=limited -color_range tv -profile:v high -qp 5 -x264-params no-deblock=1:psy=0".split()
        with sp.Popen(
            args + ["-movflags", "+faststart", str(dest)], stdin=sp.PIPE
        ) as proc:
            for i in range(n):
                im = Image.fromarray(page(draw, i / FPS, width))
                digest.update(im.convert("RGB").tobytes())
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("Encoding failed")
        verify(dest, n, audio, digest.digest(), width)
        dest.replace(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("episode", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--audio", type=Path)
    p.add_argument("--master", action="store_true")
    p.add_argument("--still", type=float, metavar="SECONDS")
    a = p.parse_args()
    if a.out.exists():
        p.error("Choose a fresh output path")
    if a.out.suffix.lower() != (".mp4" if a.still is None else ".png"):
        p.error("Use .png for --still and .mp4 for video")
    draw, n, width = load(a.episode)
    a.out.parent.mkdir(exist_ok=True, parents=True)
    if a.still is None:
        render(draw, n, a.out, a.audio, a.master, width)
    else:
        if not 0 <= a.still < n / FPS:
            p.error("Time outside episode")
        Image.fromarray(page(draw, a.still, width)).convert(
            "1", dither=Image.Dither.NONE
        ).save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
