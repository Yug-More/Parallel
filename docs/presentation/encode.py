"""Encode the rendered editorial timeline and lossless stills with Pillow."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw


def encode(folder, output, phone=False):
    prefix = "phone-" if phone else ""
    edit = folder / "edit"
    frames = json.loads((edit / "timeline.json").read_text())
    durations = [frame["duration"] for frame in frames]
    images = []
    for i in range(len(frames)):
        with Image.open(edit / f"{prefix}{i}.png") as source:
            images.append(source.convert("RGB"))
    # A shared palette avoids color flicker and allows GIF to store only changes.
    samples = Image.new("RGB", (450, 90 * len(images)))
    for i, image in enumerate(images):
        samples.paste(image.resize((450, 90)), (0, 90 * i))
    # Preserve flat surfaces, fine type and progress colors even when the
    # downsampled histogram contains more antialiased grays than accents.
    solid = [
        ImageColor.getrgb("#" + value)
        for value in (
            "ffffff 161b22 ff736a 76dac6 48515d f6f8fa 18212a e6f1f3 "
            "19242e 52616f 126678 d0dae5 81929e c5ceda 18212b 1b2630"
        ).split()
    ]
    palette = samples.quantize(colors=256 - len(solid), method=Image.Quantize.MEDIANCUT)
    palette.putpalette(
        palette.getpalette()[: 3 * (256 - len(solid))]
        + [v for rgb in solid for v in rgb]
    )
    indexed = [
        image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images
    ]
    # The encoder maps nearby colors together. Pin the resulting color
    # indices for the dominant backgrounds and the two editorial accents.
    colors = palette.getpalette()

    def slot(color):
        return (
            Image.new("RGB", (1, 1), color)
            .quantize(palette=palette, dither=Image.Dither.NONE)
            .getpixel((0, 0))
        )

    for color in solid[:14]:
        start = slot(color) * 3
        colors[start : start + 3] = color
    for frame in indexed:
        frame.putpalette(colors)
    red, teal = slot(solid[2]), slot(solid[3])
    # Animate only the editorial progress line during reading holds.
    ticks, times = [], []
    elapsed = previous = 0
    for frame, image, duration in zip(frames, indexed, durations, strict=True):
        step = frame["step"]
        total = sum(f["duration"] for f in frames if f["step"] == step)
        if not elapsed or step != previous:
            elapsed = 0
        previous = step
        chunks = max(1, round(duration / 130))
        for n in range(chunks):
            end = round(duration * (n + 1) / chunks / 10) * 10
            delay = end - round(duration * n / chunks / 10) * 10
            tick = image.copy()
            x = 534 + (step - 1) * 56 if phone else round((603 + (step - 1) * 53) * 1.5)
            y = 52 if phone else 57
            width = max(2, round((elapsed + end) / total * (46 if phone else 69)))
            fill = teal if step == 5 else red
            ImageDraw.Draw(tick).rounded_rectangle(
                (x, y, x + width - 1, y + 5), radius=3, fill=fill
            )
            ticks.append(tick)
            times.append(delay)
        elapsed += duration
    output.mkdir(exist_ok=True, parents=True)
    gif = output / ("walkthrough-mobile.gif" if phone else "walkthrough.gif")
    ticks[0].save(
        gif,
        save_all=True,
        append_images=ticks[1:],
        optimize=True,
        disposal=1,
        loop=0,
        duration=times,
    )
    with Image.open(gif) as decoded:
        elapsed = 0
        for i in range(decoded.n_frames):
            decoded.seek(i)
            elapsed += decoded.info["duration"]
        assert elapsed == sum(durations)
        print(
            decoded.size, decoded.n_frames, elapsed, "ms", gif.stat().st_size, "bytes"
        )
    if phone:
        return
    for name, filename in [
        ("poster", "walkthrough-static"),
        ("phone-0", "walkthrough-mobile-static"),
        ("decision", "decision-sources"),
        ("receipt", "executed-plan"),
    ]:
        with Image.open(edit / f"{name}.png") as image:
            image.save(output / f"{filename}.png", optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    encode(args.frames, args.output)
    encode(args.frames, args.output, phone=True)
