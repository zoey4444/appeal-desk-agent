"""Read user-selected chat screenshots with DeepSeek vision."""

import base64
import io

from PIL import Image, ImageOps, UnidentifiedImageError
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

MAX_IMAGES = 3
MAX_UPLOAD_BYTES = 8 * 1024 * 1024
MAX_SIDE = 2200


def prepare_image(uploaded_file) -> str:
    raw = uploaded_file.getvalue()
    if not raw or len(raw) > MAX_UPLOAD_BYTES:
        raise ValueError("每张截图应小于 8 MB，且不能是空文件。")
    try:
        with Image.open(io.BytesIO(raw)) as image:
            if image.format not in {"PNG", "JPEG", "WEBP"}:
                raise ValueError("请上传 PNG、JPG 或 WebP 图片。")
            if image.width * image.height > 30_000_000:
                raise ValueError("图片像素过大，请裁剪聊天区域后重试。")
            image = ImageOps.exif_transpose(image)
            image.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
            clean = Image.new("RGB", image.size, "white")
            rgba = image.convert("RGBA")
            clean.paste(rgba, mask=rgba.getchannel("A"))
            output = io.BytesIO()
            clean.save(output, format="JPEG", quality=90, optimize=True)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("图片无法读取，请换一张清晰的截图。") from exc
    return "data:image/jpeg;base64," + base64.b64encode(output.getvalue()).decode("ascii")
