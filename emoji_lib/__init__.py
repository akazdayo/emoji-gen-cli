# -*- coding: utf-8 -*-

from PIL import Image, ImageDraw, ImageFont


class String2Emoji(object):
    MODE_NOMAL = 1
    MODE_FONTSIZE_FIXED = 2
    """docstring for String2emoji"""

    def __init__(
        self,
        argText,
        argFontName,
        argFontColor=(0, 0, 0, 255),
        argBackColor=(255, 255, 255, 0),
    ):
        self.textList = argText
        self.fontName = argFontName
        self.backColor = argBackColor
        self.imageSize = (128, 128)
        self.fontColor = argFontColor

    def getFont(self, size):
        return ImageFont.truetype(self.fontName, size, encoding="utf-8")

    def setBackColor(self, color):
        self.backColor = color

    def setFontColor(self, color):
        self.fontColor = color

    def getSize(self, font, text):
        # Pillow 11対応: textlength() と font.getbbox() を組み合わせ
        # より正確な描画サイズを取得
        # 幅は textlength() で取得（より正確）
        width = int(font.getlength(text))
        # 高さは getbbox() から計算、ただし実用的な範囲に制限
        bbox = font.getbbox(text)
        height = max(
            bbox[3] - min(bbox[1], 0), font.size // 2
        )  # 最小でもフォントサイズの半分
        return width, height

    def cutEffectiveRange(self, text, wMax, hMax, size=0, stretch=True):
        if size == 0:
            if stretch:
                wt, _ = self.getSize(self.getFont(hMax), text)
                if wt > wMax:
                    wMax = wt
                hMax0 = hMax
                while self.getSize(self.getFont(hMax0), text)[1] > hMax:
                    hMax0 = hMax0 - 1
            else:
                hMax0 = hMax
                while self.getSize(self.getFont(hMax0), text)[0] > wMax:
                    hMax0 = hMax0 - 1
                while self.getSize(self.getFont(hMax0), text)[1] > hMax:
                    hMax0 = hMax0 - 1

            for i in range(hMax0, hMax0 * 3):
                font = self.getFont(i)
                w, h = self.getSize(font, text)
                img = Image.new("RGBA", (w, h), self.backColor)
                draw = ImageDraw.Draw(img)
                draw.text((0, 0), text, fill=self.fontColor, font=font)
                x0 = self.stringOverBorderX(img, text, font, h)
                y0 = self.stringOverBorderY(img, text, font, w)
                x1 = self.stringUnderBorderX(img, text, font, w, h) + x0
                y1 = self.stringUnderBorderY(img, text, font, h, w) + y0
                # print(x0,y0,x1,y1,wMax,hMax,w,h)
                if ((x1 >= wMax - 4) and (x1 < wMax)) or (
                    (y1 >= hMax - 2) and (y1 <= hMax)
                ):
                    return (i, x0, y0, x1, y1)

            # フォールバック: 適切なサイズが見つからない場合
            font = self.getFont(hMax0)
            w, h = self.getSize(font, text)
            return (hMax0, 0, 0, w, h)
        else:
            font = self.getFont(size)
            w, h = self.getSize(font, text)
            img = Image.new("RGBA", (w, h), self.backColor)
            draw = ImageDraw.Draw(img)
            draw.text((0, 0), text, fill=self.fontColor, font=font)
            x0 = self.stringOverBorderX(img, text, font, h)
            y0 = self.stringOverBorderY(img, text, font, w)
            x1 = self.stringUnderBorderX(img, text, font, w, h) + x0
            y1 = self.stringUnderBorderY(img, text, font, h, w) + y0
            return (size, x0, y0, x1, y1)

    def stringOverBorderX(self, img, text, font, h):
        # Pillow 11対応: 過度な負の値を避けるため範囲を制限
        img_width = img.size[0] if hasattr(img, "size") else 128
        max_negative = min(-img_width, -10)  # 画像幅または-10に制限

        for x in range(0, max_negative, -1):
            limitFlag = 0
            for i in range(0, h - 1):
                try:
                    color = img.getpixel((-x, i))
                    if color != self.backColor:
                        limitFlag = 1
                except:
                    break
            if limitFlag > 0:
                return x
        return 0

    def stringOverBorderY(self, img, text, font, w):
        # Pillow 11対応: 過度な負の値を避けるため範囲を制限
        img_height = img.size[1] if hasattr(img, "size") else 128
        max_negative = min(-img_height, -10)  # 画像高さまたは-10に制限

        for y in range(0, max_negative, -1):
            limitFlag = 0
            for i in range(0, w - 1, 2):
                try:
                    color = img.getpixel((i, -y))
                    if color != self.backColor:
                        limitFlag = 1
                except:
                    break
            if limitFlag > 0:
                return y
        return 0

    def stringUnderBorderX(self, img, text, font, w, h):
        for cx in range(w - 1, 0, -1):
            for cy in range(0, h - 1):
                color = img.getpixel((cx, cy))
                if color != self.backColor:
                    return cx
        return w - 1

    def stringUnderBorderY(self, img, text, font, h, w):
        for cy in range(h - 1, 0, -1):
            for cx in range(0, w - 1, 2):
                color = img.getpixel((cx, cy))
                if color != self.backColor:
                    return cy
        return h - 1

    def getEmoji(self, argMode=MODE_NOMAL, align="center", stretch="true"):
        self.mode = argMode
        img = Image.new("RGBA", self.imageSize, self.backColor)
        draw = ImageDraw.Draw(img)
        l = len(self.textList)
        fontSizeList = []
        if self.fontColor == self.backColor:
            draw.rectangle([(0, 0), self.imageSize], fill=self.backColor)
            return img
        if self.mode == self.MODE_NOMAL:
            for i in range(0, l):
                if not self.textList[i]:
                    continue
                img_str = Image.new(
                    "RGBA", (int(len(self.textList[i]) * 256 / l), 128), self.backColor
                )
                draw = ImageDraw.Draw(img_str)
                if stretch == "true":
                    (size, x0, y0, x1, y1) = self.cutEffectiveRange(
                        self.textList[i], len(self.textList[i]) * 256 / l, int(127 / l)
                    )
                else:
                    (size, x0, y0, x1, y1) = self.cutEffectiveRange(
                        self.textList[i], 127, int(127 / l), 0, stretch
                    )
                # (size,x0,y0,x1,y1) = self.cutEffectiveRange(self.textList[i],256,128/l)
                fontSizeList.append(size)
                font = self.getFont(size)
                draw.text((x0, y0), self.textList[i], fill=self.fontColor, font=font)
                img_str.crop((0, 0, x1, y1))
                if x1 > 127:
                    img_str = img_str.transform(
                        img_str.size,
                        Image.AFFINE,
                        (x1 / 127.0, 0, 0, 0, 1, 0),
                        Image.BILINEAR,
                    )
                    image_paste_x = 0
                else:
                    image_paste_x = int((127 - x1) / 2)
                    # image_paste_x = 0
                if l != 1:
                    if align == "right":
                        img.paste(
                            img_str,
                            (127 - x1, int((127 / l) * i + abs((127 / l) - y1) * 0.5)),
                        )
                    elif align == "left":
                        img.paste(
                            img_str, (0, int((127 / l) * i + abs((127 / l) - y1) * 0.5))
                        )
                    else:
                        img.paste(
                            img_str,
                            (
                                image_paste_x,
                                int((127 / l) * i + abs((127 / l) - y1) * 0.5),
                            ),
                        )
                else:
                    if align == "right":
                        img.paste(img_str, (127 - x1, int((127 - y1) / 2)))
                    elif align == "left":
                        img.paste(img_str, (0, int((127 - y1) / 2)))
                    else:
                        img.paste(img_str, (image_paste_x, int((127 - y1) / 2)))
            return img
        if self.mode == self.MODE_FONTSIZE_FIXED:
            for i in range(0, l):
                if not self.textList[i]:
                    continue
                if stretch == "true":
                    (size, x0, y0, x1, y1) = self.cutEffectiveRange(
                        self.textList[i], len(self.textList[i]) * 256 / l, int(127 / l)
                    )
                else:
                    (size, x0, y0, x1, y1) = self.cutEffectiveRange(
                        self.textList[i], 127, int(127 / l), 0, stretch
                    )
                fontSizeList.append(size)
            minFontSize = min(fontSizeList)
            font = self.getFont(minFontSize)
            for i in range(0, l):
                if not self.textList[i]:
                    continue
                img_str = Image.new(
                    "RGBA", (int(len(self.textList[i]) * 256 / l), 128), self.backColor
                )
                draw = ImageDraw.Draw(img_str)
                (size, x0, y0, x1, y1) = self.cutEffectiveRange(
                    self.textList[i],
                    len(self.textList[i]) * 256 / l,
                    int(127 / l),
                    minFontSize,
                )
                draw.text((x0, y0), self.textList[i], fill=self.fontColor, font=font)
                img_str.crop((0, 0, x1, y1))
                if x1 > 127:
                    img_str = img_str.transform(
                        img_str.size,
                        Image.AFFINE,
                        (x1 / 127.0, 0, 0, 0, 1, 0),
                        Image.BILINEAR,
                    )
                    image_paste_x = 0
                else:
                    image_paste_x = int((127 - x1) / 2)
                    # image_paste_x = 0
                if l != 1:
                    if align == "right":
                        img.paste(
                            img_str,
                            (127 - x1, int((127 / l) * i + abs((127 / l) - y1) * 0.5)),
                        )
                    elif align == "left":
                        img.paste(
                            img_str, (0, int((127 / l) * i + abs((127 / l) - y1) * 0.5))
                        )
                    else:
                        img.paste(
                            img_str,
                            (
                                image_paste_x,
                                int((127 / l) * i + abs((127 / l) - y1) * 0.5),
                            ),
                        )
                else:
                    if align == "right":
                        img.paste(img_str, (127 - x1, int((127 - y1) / 2)))
                    elif align == "left":
                        img.paste(img_str, (0, int((127 - y1) / 2)))
                    else:
                        img.paste(img_str, (image_paste_x, int((127 - y1) / 2)))
            return img
