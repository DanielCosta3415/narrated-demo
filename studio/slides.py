"""Studio's 1080p title cards. All coordinates use the final frame grid."""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INK = "#0B1727"
MINT = "#6BE8CF"
PAPER = "#F6F6EE"
CORAL = "#FF9274"


def _font(size, face="segoeui"):
    return ImageFont.truetype(str(Path(os.environ["WINDIR"]) / "Fonts" / (face + ".ttf")), size)


def _layout(text, sizes, face, max_lines):
    """Wrap only on spaces. Keep authored line breaks and reject overflow."""
    if not isinstance(text, str) or not text.strip() or len(text) > 1000:
        raise ValueError("Expected nonempty slide text up to 1000 characters")
    if not all(c == "\n" or c.isprintable() for c in text):
        raise ValueError("Invalid control character on slide")
    for size in sizes:
        font = _font(size, face)
        lines = []
        for paragraph in text.strip().split("\n"):
            row = ""
            for word in paragraph.split():
                candidate = (row + " " + word).strip()
                if row and font.getlength(candidate) > 920:
                    lines.append(row)
                    row = word
                else:
                    row = candidate
            lines.append(row)
        if len(lines) <= max_lines and all(font.getbbox(line)[2] <= 928 for line in lines):
            return font, lines
    raise ValueError("Slide text does not fit. Shorten it or use another slide.")


def _player(d):
    # Two registration rings behind the player and its timeline.
    for r in (288, 332):
        bounds = (1480-r, 517-r, 1480+r, 517+r)
        d.ellipse(bounds, outline="#264256", width=2)
    d.arc(bounds, 214, 264, fill=MINT, width=5)
    d.arc(bounds, 18, 53, fill=CORAL, width=5)
    d.rounded_rectangle((1196, 319, 1764, 697), 30, fill="#152E43", outline="#3D6175", width=3)
    d.rounded_rectangle((1220, 343, 1740, 592), 16, fill="#0C2133")
    d.ellipse((1398, 386, 1562, 550), fill=MINT)
    d.polygon([(1459, 427), (1459, 509), (1523, 468)], fill=INK)
    for x in (1250, 1690):
        for y in (370, 546):
            d.rectangle((x, y, x+19, y+19), outline="#52788A", width=3)
    wave = (6, 11, 20, 15, 9, 12, 23, 31, 21, 8, 13, 7, 4, 8, 19, 11,
            6, 13, 24, 20, 31, 16, 8, 4, 11, 17, 22, 12, 8, 4, 7, 13)
    for i, amplitude in enumerate(wave):
        x = 1232 + i*16
        d.rounded_rectangle((x, 644-amplitude, x+6, 644+amplitude), 3,
                            fill=MINT if i < 20 else "#557687")
    d.line((1547, 602, 1547, 684), fill=CORAL, width=4)
    d.polygon([(1537, 602), (1557, 602), (1547, 614)], fill=CORAL)


def draw_slide(title, body, index, total, path, panel=False):
    """Write one RGB PNG. Scene numbering is one-based."""
    if type(index) is not int or type(total) is not int or not 1 <= index <= total <= 9999:
        raise ValueError("Expected scene number between 1 and total (maximum 9999)")
    heading, titles = _layout(title, (108, 94, 82, 72), "segoeuib", 2)
    detail, lines = _layout(body, (48, 44, 40), "segoeui", 4)
    image = Image.new("RGB", (1920, 1080), INK)
    d = ImageDraw.Draw(image)
    for i, h in enumerate((9, 18, 27, 15, 7)):
        x = 120 + i*12
        d.rounded_rectangle((x, 121-h, x+6, 121+h), 3, fill=MINT)
    d.text((198, 119), "Narrated Demo Studio", fill=PAPER, font=_font(35, "seguisb"), anchor="lm")
    d.text((1800, 119), f"CENA   {index:02d}   /   {total:02d}",
           fill=MINT, font=_font(30, "seguisb"), anchor="rm")
    if panel:
        d.rounded_rectangle((1130, 192, 1820, 888), 22, fill="#0C2133", outline=MINT, width=3)
    else:
        _player(d)

    title_step, body_step = heading.size + 20, detail.size + 16
    height = title_step * len(titles) + 32 + body_step * len(lines)
    y = 510 - height // 2
    d.rounded_rectangle((120, y-30, 218, y-23), 3, fill=CORAL)
    for line in titles:
        d.text((116, y), line, font=heading, fill=PAPER, anchor="la")
        y += title_step
    y += 32
    for line in lines:
        d.text((120, y), line, font=detail, fill="#C1D7E4", anchor="la")
        y += body_step
    d.line((120, 972, 1800, 972), fill="#264256", width=5)
    d.line((120, 972, 120 + round(1680*index/total), 972), fill=MINT, width=5)
    image.save(path, format="PNG")
