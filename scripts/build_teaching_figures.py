#!/usr/bin/env python3
"""用 Pillow 和本机中文字体重新生成随技能分发的教学图。"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "diagrams"
INK = "#111827"
BLUE = "#245271"
BLUE_FILL = "#cfe4ef"
WATER = "#edf6fb"


def draw_figures(font_path):
    title_font = ImageFont.truetype(font_path, 38)
    font = ImageFont.truetype(font_path, 29)

    def canvas(title, height):
        image = Image.new("RGB", (1040, height), "white")
        draw = ImageDraw.Draw(image)
        draw.text((45, 22), title, font=title_font, fill=INK)
        return image, draw

    def bracket(draw, left, right, y, label):
        draw.line((left, y, right, y), fill=INK, width=3)
        for x in (left, right):
            draw.line((x, y - 6, x, y + 6), fill=INK, width=3)
        draw.text(((left + right) / 2, y + 12), label, anchor="mt", font=font, fill=INK)

    for solution in (False, True):
        name = "solution" if solution else "problem"

        image, draw = canvas("把整箱容量平均分成 5 份", 300)
        left, width, y, height = 118, 160, 104, 64
        for index in range(5):
            x = left + index * width
            draw.rectangle((x, y, x + width, y + height), fill=BLUE_FILL if index < 3 else "white",
                           outline=BLUE, width=3)
            if solution:
                draw.text((x + width / 2, y + height / 2), "6 升", anchor="mm", font=font, fill=INK)
        bracket(draw, left, left + width * 3, y + height + 22, "装了 18 升")
        draw.text((left + width * 3, 247), "整箱 30 升（单位 1）" if solution else "整箱容量是多少？",
                  anchor="mt", font=font, fill=INK)
        image.save(ASSETS / f"fraction-tank-{name}.png", optimize=True)

        image, draw = canvas("把两根彩带剪成同样长的小段", 275)
        left, width, height = 220, 175, 52
        for y, pieces, length in ((99, 4, 72), (190, 3, 54)):
            draw.text((48, y + 7), f"{length} 厘米", font=font, fill=INK)
            if solution:
                for index in range(pieces):
                    x = left + index * width
                    draw.rectangle((x, y, x + width, y + height), fill=BLUE_FILL if index % 2 == 0 else "white",
                                   outline=BLUE, width=3)
                    draw.text((x + width / 2, y + height / 2), "18 厘米", anchor="mm", font=font, fill=INK)
            else:
                draw.rectangle((left, y, left + width * pieces, y + height), outline=BLUE, width=3)
        image.save(ASSETS / f"gcd-ribbons-{name}.png", optimize=True)

        image, draw = canvas("木块的一部分浸在水里", 340)
        waterline, bottom = 161, 266
        draw.rectangle((53, waterline, 485, 302), fill=WATER)
        draw.rectangle((245, 91, 404, bottom), fill="white", outline=INK, width=3)
        draw.rectangle((248, waterline, 401, bottom - 3), fill=BLUE_FILL)
        draw.line((53, waterline, 245, waterline), fill=BLUE, width=4)
        draw.line((404, waterline, 485, waterline), fill=BLUE, width=4)
        draw.line((245, waterline, 404, waterline), fill=BLUE, width=3)
        draw.text((83, waterline + 8), "水面", font=font, fill=BLUE)
        draw.text((522, 103), "木块总体积 300 cm³", font=font, fill=INK)
        draw.text((522, 180), "浸入体积 180 cm³", font=font, fill=INK)
        if solution:
            draw.text((522, 241), "排水体积 = 浸入体积", font=font, fill=BLUE)
            for y in range(waterline + 12, bottom - 8, 12):
                draw.line((254, y, 395, y), fill=BLUE, width=2)
        image.save(ASSETS / f"buoyancy-volume-{name}.png", optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", required=True, help="支持中文和西文的 TrueType 或 OpenType 字体")
    args = parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    draw_figures(args.font)
