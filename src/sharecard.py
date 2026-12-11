"""Creates a 1080x1080 PNG result card that students can share on WhatsApp, Instagram or LinkedIn."""
import io

from PIL import Image, ImageDraw, ImageFont

SIZE = 1080


def _font(size, bold=False):
    names = (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def make_card(display_name, matches):
    """matches: list of (domain_name, score, color_hex) for the top 3. Returns PNG bytes."""
    img = Image.new("RGB", (SIZE, SIZE))
    top, bottom = _hex("#14322B"), _hex("#2E7D6B")
    draw = ImageDraw.Draw(img)
    for y in range(SIZE):  # vertical gradient background
        t = y / SIZE
        draw.line([(0, y), (SIZE, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))

    white = (255, 255, 255)
    draw.text((80, 80), "PathFinder", font=_font(44, True), fill=_hex("#F2A541"))
    draw.text((80, 150), "My best-matching career domains", font=_font(34), fill=(207, 224, 218))
    draw.text((80, 230), display_name, font=_font(64, True), fill=white)

    y = 360
    for rank, (name, score, color) in enumerate(matches[:3], start=1):
        draw.rounded_rectangle([70, y, SIZE - 70, y + 170], radius=32, fill=white)
        draw.rounded_rectangle([70, y, 92, y + 170], radius=10, fill=_hex(color))
        draw.text((120, y + 30), f"#{rank}", font=_font(36, True), fill=(120, 120, 140))
        draw.text((200, y + 26), name, font=_font(40, True), fill=(30, 30, 50))
        bar_w = SIZE - 70 - 200 - 190
        draw.rounded_rectangle([200, y + 104, 200 + bar_w, y + 128], radius=12, fill=(230, 230, 240))
        draw.rounded_rectangle([200, y + 104, 200 + max(24, int(bar_w * score / 100)), y + 128],
                               radius=12, fill=_hex(color))
        draw.text((SIZE - 230, y + 70), f"{score:.0f}%", font=_font(56, True), fill=_hex(color))
        y += 200

    draw.text((80, SIZE - 80), "Find yours: try before you choose.", font=_font(30), fill=white)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
