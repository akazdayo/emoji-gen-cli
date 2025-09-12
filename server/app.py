from fastapi import FastAPI, Query
from emoji_lib import String2Emoji
import base64
from io import BytesIO

app = FastAPI()


def pil_to_base64(img, format="jpeg"):
    buffer = BytesIO()
    img.save(buffer, format)
    img_str = base64.b64encode(buffer.getvalue()).decode("ascii")

    return img_str


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/emoji")
def read_item(text: list[str] = Query(...), color: str = Query(default="000000")):
    r_color = int(color[0] + color[1], 16)
    g_color = int(color[2] + color[3], 16)
    b_color = int(color[4] + color[5], 16)
    print(text)
    emoji = String2Emoji(
        text, "./emoji_cli/NotoSansMonoCJKjp-Bold.otf", (r_color, g_color, b_color)
    )
    img = emoji.getEmoji()
    return {
        "image": pil_to_base64(img, format="PNG"),
    }
