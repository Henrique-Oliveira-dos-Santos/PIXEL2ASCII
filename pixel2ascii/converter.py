"""Conversão otimizada de pixels para arte ASCII e renderização."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

try:
    import numpy as np
except ImportError:  # fallback de compatibilidade
    np = None

try:  # redimensionamento C++ otimizado opcional
    import cv2
except ImportError:
    cv2 = None

try:  # módulo nativo compilado de Cython/C (opcional)
    from ._fastcore import rgb_to_ascii as _native_rgb_to_ascii
except Exception:
    _native_rgb_to_ascii = None

CHARSETS = {
    "Padrão": " .'`^\",:;Il!i~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "Blocos": " ░▒▓█",
    "Simples": " .:-=+*#%@",
}

BACKGROUND = (8, 10, 9)
CELL_W = 9
CELL_H = 16


@dataclass
class ArtFrame:
    text: str
    # NumPy array no caminho acelerado; lista de tuplas no fallback.
    colors: object
    width: int
    height: int


def backend_description() -> str:
    """Informa quais aceleradores nativos estão ativos nesta instalação."""
    parts: list[str] = []
    if cv2 is not None:
        parts.append("OpenCV/C++")
    if _native_rgb_to_ascii is not None:
        parts.append("núcleo C/Cython")
    elif np is not None:
        parts.append("NumPy")
    else:
        parts.append("Python")
    return " + ".join(parts)


def prepare_image(image: Image.Image) -> Image.Image:
    image = ImageOps.exif_transpose(image)
    if image.mode in ("RGBA", "LA") or "transparency" in image.info:
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
        image = Image.alpha_composite(background, rgba).convert("RGB")
    else:
        image = image.convert("RGB")
    return image


def image_to_art(
    image: Image.Image,
    width: int = 80,
    mode: str = "bw",
    charset: str | None = None,
    fast: bool = False,
) -> ArtFrame:
    """Converte uma imagem. Exportação usa LANCZOS; fast=True usa BILINEAR."""
    image = prepare_image(image)
    width = max(20, min(240, int(width)))
    height = max(1, int(round(image.height / image.width * width * 0.48)))
    resample = Image.Resampling.BILINEAR if fast else Image.Resampling.LANCZOS
    ramp = charset or CHARSETS["Padrão"]

    resized = None
    pixels = None
    if np is not None and cv2 is not None:
        try:
            # OpenCV executa o resize em C++ otimizado. Lanczos4 mantém bom detalhe
            # e, neste pipeline, evita o custo elevado do resize Lanczos do Pillow.
            source_pixels = np.asarray(image, dtype=np.uint8)
            interpolation = cv2.INTER_LINEAR if fast else cv2.INTER_LANCZOS4
            pixels = cv2.resize(source_pixels, (width, height), interpolation=interpolation)
            pixels = np.ascontiguousarray(pixels, dtype=np.uint8)
        except Exception:
            resized = image.resize((width, height), resample)
            pixels = np.asarray(resized, dtype=np.uint8)
    else:
        resized = image.resize((width, height), resample)
        pixels = np.asarray(resized, dtype=np.uint8) if np is not None else None

    if np is not None:
        assert pixels is not None

        # O núcleo C calcula luminância e faz o mapeamento em uma única passagem,
        # evitando matrizes float intermediárias e vários passes pelo mesmo quadro.
        if _native_rgb_to_ascii is not None and ramp.isascii() and len(ramp) >= 2:
            text = _native_rgb_to_ascii(pixels, ramp.encode("ascii"))
            luminance = None
        else:
            rgb16 = pixels.astype(np.uint32)
            luminance = (
                rgb16[:, :, 0] * 2126
                + rgb16[:, :, 1] * 7152
                + rgb16[:, :, 2] * 722
                + 5000
            ) // 10000
            indexes = (luminance * (len(ramp) - 1) + 127) // 255
            ramp_array = np.asarray(list(ramp), dtype="U1")
            text = "\n".join("".join(row.tolist()) for row in ramp_array[indexes])

        if mode == "color":
            colors = pixels
        elif mode == "matrix":
            if luminance is None:
                rgb16 = pixels.astype(np.uint32)
                luminance = (
                    rgb16[:, :, 0] * 2126
                    + rgb16[:, :, 1] * 7152
                    + rgb16[:, :, 2] * 722
                    + 5000
                ) // 10000
            factor = luminance.astype(np.uint32)
            colors = np.stack(
                (
                    (factor * 30 + 127) // 255,
                    factor,
                    (factor * 85 + 127) // 255,
                ),
                axis=2,
            ).astype(np.uint8)
        else:
            colors = []
        return ArtFrame(text, colors, width, height)

    # Fallback sem NumPy ou módulo nativo.
    pixels = resized.load()
    lines: list[str] = []
    color_rows: list[list[tuple[int, int, int]]] = []
    for y in range(height):
        chars: list[str] = []
        colors: list[tuple[int, int, int]] = []
        for x in range(width):
            r, g, b = pixels[x, y]
            luminance = (2126 * r + 7152 * g + 722 * b + 5000) // 10000
            index = (luminance * (len(ramp) - 1) + 127) // 255
            chars.append(ramp[index])
            if mode == "matrix":
                colors.append(((luminance * 30 + 127) // 255, luminance, (luminance * 85 + 127) // 255))
            elif mode == "color":
                colors.append((r, g, b))
        lines.append("".join(chars))
        if mode in {"color", "matrix"}:
            color_rows.append(colors)
    return ArtFrame("\n".join(lines), color_rows, width, height)


def save_text(art: ArtFrame, path: Path) -> None:
    path.write_text(art.text + "\n", encoding="utf-8")


def _load_font() -> ImageFont.ImageFont:
    for font_name in ("DejaVuSansMono.ttf", "consola.ttf", "LiberationMono-Regular.ttf"):
        try:
            return ImageFont.truetype(font_name, 13)
        except OSError:
            continue
    return ImageFont.load_default()


def art_to_image(art: ArtFrame, mode: str = "bw") -> Image.Image:
    """Renderiza a arte em memória usando máscara e operações vetorizadas."""
    canvas_width = art.width * CELL_W + 12
    canvas_height = art.height * CELL_H + 12
    font = _load_font()
    mask = Image.new("L", (canvas_width, canvas_height), 0)
    mask_draw = ImageDraw.Draw(mask)
    for y, line in enumerate(art.text.splitlines()):
        mask_draw.text((6, 4 + y * CELL_H), line, fill=255, font=font)

    if mode not in {"color", "matrix"} or not len(art.colors) or np is None:
        image = Image.new("RGB", (canvas_width, canvas_height), BACKGROUND)
        draw = ImageDraw.Draw(image)
        if mode in {"color", "matrix"} and len(art.colors):
            for y, line in enumerate(art.text.splitlines()):
                x = 0
                while x < len(line):
                    color = tuple(int(v) for v in art.colors[y][x])
                    end = x + 1
                    while end < len(line) and tuple(int(v) for v in art.colors[y][end]) == color:
                        end += 1
                    draw.text((6 + x * CELL_W, 4 + y * CELL_H), line[x:end], fill=color, font=font)
                    x = end
        else:
            for y, line in enumerate(art.text.splitlines()):
                draw.text((6, 4 + y * CELL_H), line, fill=(225, 225, 225), font=font)
        return image

    mask_array = np.asarray(mask, dtype=np.uint8)
    color_grid = np.asarray(art.colors, dtype=np.uint8)
    expanded = np.repeat(np.repeat(color_grid, CELL_H, axis=0), CELL_W, axis=1)
    color_canvas = np.empty((canvas_height, canvas_width, 3), dtype=np.uint8)
    color_canvas[:, :] = BACKGROUND
    x0, y0 = 6, 4
    x1, y1 = x0 + art.width * CELL_W, y0 + art.height * CELL_H
    alpha = mask_array[y0:y1, x0:x1, None].astype(np.uint16)
    bg = np.asarray(BACKGROUND, dtype=np.uint16)
    region = bg + (alpha * (expanded.astype(np.uint16) - bg) + 127) // 255
    color_canvas[y0:y1, x0:x1] = np.clip(region, 0, 255).astype(np.uint8)
    return Image.fromarray(color_canvas, mode="RGB")


def render_art_image(art: ArtFrame, path: Path, mode: str = "bw") -> None:
    image = art_to_image(art, mode)
    if path.suffix.lower() in {".jpg", ".jpeg"}:
        image.save(path, quality=95, subsampling=0)
    else:
        image.save(path)


@lru_cache(maxsize=256)
def _ansi_256(code: int) -> str:
    return f"\033[38;5;{code}m"


def _rgb_to_ansi256(rgb: tuple[int, int, int]) -> int:
    """Quantiza RGB para a paleta xterm-256, reduzindo bytes por quadro."""
    r, g, b = rgb
    r6 = max(0, min(5, (r * 5 + 127) // 255))
    g6 = max(0, min(5, (g * 5 + 127) // 255))
    b6 = max(0, min(5, (b * 5 + 127) // 255))
    return 16 + 36 * r6 + 6 * g6 + b6


def terminal_art_text(art: ArtFrame, mode: str = "bw", max_columns: int = 80) -> str:
    """Monta um quadro terminal inteiro numa string, com ANSI 256 cores em cache."""
    width = min(art.width, max(20, max_columns - 1))
    lines = art.text.splitlines()
    output: list[str] = []
    colored = mode in {"color", "matrix"} and len(art.colors) > 0
    for y, line in enumerate(lines):
        visible = line[:width]
        if not colored:
            output.append(visible)
            continue
        parts: list[str] = []
        previous = -1
        color_row = art.colors[y]
        for x, char in enumerate(visible):
            rgb = tuple(int(v) for v in color_row[x])
            code = _rgb_to_ansi256(rgb)
            if code != previous:
                parts.append(_ansi_256(code))
                previous = code
            parts.append(char)
        if parts:
            parts.append("\033[0m")
        output.append("".join(parts))
    return "\n".join(output) + "\n"


def terminal_art(art: ArtFrame, mode: str = "bw", max_columns: int = 80) -> None:
    """Exibe um quadro com uma única escrita no terminal."""
    import sys
    sys.stdout.write(terminal_art_text(art, mode, max_columns))
    sys.stdout.flush()
