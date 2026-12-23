"""按当前图层的关键词搜索维基百科，取回条目引用的 Wikimedia Commons 照片。"""
import hashlib
import io
import json
import re
from functools import lru_cache
from http.client import HTTPException
from itertools import zip_longest
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageOps

_AGENT = "CodingImage/1.0 (https://github.com/Jing-2237/CodingImage; visual references)"
_ERRORS = (OSError, ValueError, HTTPException, Image.DecompressionBombError)


def _read(url: str, max_bytes: int) -> bytes:
    request = Request(url, headers={"User-Agent": _AGENT})
    with urlopen(request, timeout=12) as response:
        data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"响应超过 {max_bytes} 字节")
    return data


@lru_cache(maxsize=32)
def _pages(domain: str, **params) -> list[dict]:
    args = urlencode(dict(action="query", format="json", formatversion=2, **params))
    data = json.loads(_read(f"https://{domain}/w/api.php?{args}", 512_000))
    if "error" in data:
        raise ValueError(data["error"]["info"])
    return data.get("query", {}).get("pages", [])


def _candidates(query: str) -> list[str]:
    # 用同一条目的图库补充视角，避免把消歧义页面和同名作品混入参考图。
    term, _, detail = query.partition("::")
    lang = "zh" if re.search(r"[\u3400-\u9fff]", term) else "en"
    pages = _pages(
        f"{lang}.wikipedia.org", generator="search", gsrsearch=term.strip(),
        gsrlimit=1, prop="pageimages|images", imlimit=50, piprop="name",
    )
    if not pages:
        return []
    page = pages[0]
    lead = page.get("pageimage", "").replace("_", " ")
    images = [i["title"].partition(":")[2] for i in page.get("images", [])]
    names = []
    for name in dict.fromkeys([lead] + images):
        if not name.lower().endswith((".jpg", ".jpeg", ".webp")):
            continue
        if re.search(r"\b(map|logo|flag|icon|diagram)\b|地图|地圖", name, re.I):
            continue
        if detail.strip().casefold() in name.casefold():
            names.append(name)
    return names


@lru_cache(maxsize=12)
def _picture(url: str) -> bytes:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in {"upload.wikimedia.org", "thumb.wikimedia.org"}:
        raise ValueError("缺少 Wikimedia 缩略图地址")
    data = _read(url, 4_000_000)
    with Image.open(io.BytesIO(data), formats=("JPEG", "WEBP")) as im:
        if im.width * im.height > 8_000_000 or min(im.size) < 128:
            raise ValueError(f"图片尺寸不适合观察 {im.size}")
        im.thumbnail((960, 960), Image.Resampling.LANCZOS)
        photo = ImageOps.exif_transpose(im).convert("RGB")
        buffer = io.BytesIO()
        photo.save(buffer, "JPEG", quality=90)
        return buffer.getvalue()


def search(queries: list[str], output: Path, limit: int = 3) -> list[dict]:
    """取 1–6 张参考图。例：['拙政园', "Humble Administrator's Garden::pavilion"]。

    每次最多 4 个中英文短词条。可用 :: 筛选条目图库中的文件名。
    返回 path 相对于 output，source 指向每张照片的 Commons 详情页。
    """
    terms = list(dict.fromkeys(q.strip() for q in queries if q.strip()))
    if not 1 <= limit <= 6:
        raise ValueError("参考图数量应为 1 到 6")
    if not 1 <= len(terms) <= 4 or any(len(q) > 100 or not q.partition("::")[0].strip() for q in terms):
        raise ValueError("请提供 1 到 4 个图片检索词，每个不超过 100 字符")

    errors, groups = [], []
    for q in terms:
        try:
            names = _candidates(q)
            if not names:
                errors.append(f"{q} 未找到相关照片")
            groups.append([(name, q) for name in names])
        except _ERRORS as exc:
            errors.append(f"{q} 搜索失败，{exc}")

    # 每个词优先取一张，再轮流补充其余照片。一次批量获取来源页和缩略图。
    choices = {}
    for row in zip_longest(*groups):
        for item in row:
            if item:
                choices.setdefault(*item)
    titles = list(choices)[:max(6, 2 * limit)]
    if not titles:
        raise RuntimeError("；".join(errors))
    try:
        pages = _pages(
            "commons.wikimedia.org", titles="|".join("File:" + name for name in titles),
            prop="imageinfo", iiprop="url", iiurlwidth=960, redirects=1,
        )
    except _ERRORS as exc:
        raise RuntimeError(f"Commons 照片检索失败，{exc}") from exc
    sources = {p["title"].partition(":")[2]: p["imageinfo"][0]
               for p in pages if p.get("imageinfo")}

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    results, seen = [], set()
    for name in titles:
        info = sources.get(name)
        if not info or not info.get("descriptionurl"):
            continue
        try:
            data = _picture(info.get("thumburl", ""))
        except _ERRORS as exc:
            errors.append(f"{name} 下载或解码失败，{exc}")
            continue
        key = hashlib.sha256(data).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        target = output / f"{len(results)+1:02}.jpg"
        # 上次在写来源清单前中断时，沿用已下载的相同图片。
        if not target.is_file() or target.read_bytes() != data:
            with target.open("xb") as file:
                file.write(data)
        results.append(dict(path=target.name, source=info["descriptionurl"],
                            title=name, query=choices[name], sha256=key))
        if len(results) == limit:
            break
    if not results:
        raise RuntimeError("没有可用的 Commons 参考图。" + "；".join(errors))
    return results
