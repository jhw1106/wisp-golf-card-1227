import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 768
CREAM = (250, 246, 231)
GREEN = (18, 77, 52)
GREEN2 = (35, 122, 76)
GOLD = (232, 184, 75)
INK = (28, 38, 34)
MUTED = (96, 110, 102)
WHITE = (255, 255, 255)

HOLES = [
    (1, "Hello, Wisp", 14),
    (2, "Fizz Buzz Fairway", 22),
    (3, "Reverse the River", 31),
    (4, "Prime Pines", 18),
    (5, "Palindrome Pond", 27),
    (6, "Sorting Sands", 41),
    (7, "Fibonacci Falls", 35),
    (8, "Word-Count Woods", 24),
    (9, "The Maze Bunker", 52),
    (10, "Final Boss Green", 38),
]


def font(size, bold=False):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in names:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


def centered(draw, xy, text, fnt, fill):
    x, y = xy
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((x - (box[2] - box[0]) / 2, y), text, font=fnt, fill=fill)


def draw_wisp(draw, cx, cy, scale=1.0):
    # A friendly ghost-wisp caddie holding the flag.
    r = 52 * scale
    draw.ellipse([cx - r, cy - r, cx + r, cy + r * 0.75], fill=WHITE)
    draw.rectangle([cx - r, cy, cx + r, cy + r * 0.95], fill=WHITE)
    for i in range(4):
        x = cx - r + i * (2 * r / 3)
        draw.polygon(
            [(x, cy + r * 0.95), (x + r / 3, cy + r * 1.28),
             (x + 2 * r / 3, cy + r * 0.95)],
            fill=WHITE,
        )
    for dx in (-19, 19):
        draw.ellipse(
            [cx + dx * scale - 6 * scale, cy - 14 * scale,
             cx + dx * scale + 6 * scale, cy + 6 * scale],
            fill=INK,
        )
    draw.arc(
        [cx - 15 * scale, cy + 2 * scale, cx + 15 * scale, cy + 26 * scale],
        start=15, end=165, fill=INK, width=max(2, int(3 * scale)),
    )
    for dx in (-34, 34):
        draw.ellipse(
            [cx + dx * scale - 9 * scale, cy + 4 * scale,
             cx + dx * scale + 9 * scale, cy + 16 * scale],
            fill=(246, 190, 170),
        )


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")

    # Fairway backdrop: layered rolling greens along the bottom.
    for i, col in enumerate([(168, 214, 160), (116, 190, 125), (72, 160, 98)]):
        base = 640 + i * 38
        pts = [(0, H)]
        for x in range(0, W + 1, 32):
            pts.append((x, base + 22 * math.sin(x / 150 + i * 1.7)))
        pts.append((W, H))
        d.polygon(pts, fill=col)

    # Header band.
    d.rectangle([0, 0, W, 168], fill=GREEN)
    d.rectangle([0, 168, W, 176], fill=GOLD)
    centered(d, (430, 26), "THE WISP OPEN", font(64, True), WHITE)
    centered(d, (430, 104), "OFFICIAL SCORECARD  •  CODE GOLF, TEN HOLES",
             font(25, True), GOLD)
    draw_wisp(d, 905, 78, 0.82)
    # Flag pole in the wisp's hand.
    d.line([(852, 118), (852, 34)], fill=GOLD, width=5)
    d.polygon([(852, 34), (806, 48), (852, 64)], fill=(220, 72, 72))

    # Player strip.
    d.rounded_rectangle([48, 196, 976, 262], radius=18, fill=WHITE,
                        outline=(214, 205, 178), width=2)
    d.text((76, 204), "PLAYER", font=font(18, True), fill=MUTED)
    d.text((76, 222), "jh-w", font=font(30, True), fill=INK)
    total = sum(b for _, _, b in HOLES)
    d.text((560, 204), "HOLES SOLVED", font=font(18, True), fill=MUTED)
    d.text((560, 222), "10 / 10", font=font(30, True), fill=GREEN)
    d.text((780, 204), "TOTAL", font=font(18, True), fill=MUTED)
    d.text((780, 222), f"{total} bytes", font=font(30, True), fill=GREEN)

    # Score table, two columns of five holes.
    d.rounded_rectangle([48, 282, 976, 632], radius=18, fill=WHITE,
                        outline=(214, 205, 178), width=2)
    col_x = [72, 532]
    for col in range(2):
        x = col_x[col]
        d.text((x, 300), "HOLE", font=font(19, True), fill=MUTED)
        d.text((x + 330, 300), "BYTES", font=font(19, True), fill=MUTED)
        d.line([(x, 330), (x + 408, 330)], fill=GOLD, width=3)
        for row in range(5):
            hole, name, size = HOLES[col * 5 + row]
            y = 346 + row * 56
            if row % 2 == 0:
                d.rounded_rectangle([x - 12, y - 6, x + 420, y + 42],
                                    radius=10, fill=(243, 248, 238))
            d.ellipse([x, y + 2, x + 38, y + 40], fill=GREEN2)
            centered(d, (x + 19, y + 8), str(hole),
                     font(17 if hole == 10 else 21, True), WHITE)
            d.text((x + 52, y + 5), name, font=font(25, True), fill=INK)
            label = str(size)
            box = d.textbbox((0, 0), label, font=font(28, True))
            d.text((x + 408 - (box[2] - box[0]), y + 3), label,
                   font=font(28, True), fill=GREEN)

    # Dotted ball flight arcing toward the flag, and the cup itself.
    for i in range(15):
        t = i / 14
        x = 120 + 700 * t
        y = 694 - 44 * math.sin(math.pi * t)
        r = 4 + 3 * t
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 220))
    d.ellipse([828, 678, 876, 696], fill=INK)
    d.line([(852, 686), (852, 612)], fill=WHITE, width=5)
    d.polygon([(852, 612), (898, 626), (852, 642)], fill=(220, 72, 72))

    # Footer motto over the fairway.
    centered(d, (512, 700), "Short programs. Long shadows. One very smug wisp.",
             font(27, True), WHITE)

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
