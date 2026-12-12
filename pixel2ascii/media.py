"""Processamento rápido de imagens, GIFs e vídeos. Vídeos usam FFmpeg."""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import sys
import time
from io import BytesIO
from pathlib import Path
from typing import Callable, Iterator

from PIL import Image, ImageSequence

from .converter import art_to_image, image_to_art, render_art_image, save_text, terminal_art_text, ArtFrame
from .terminal import GREEN, RESET, KeyPoller, terminal_size

Progress = Callable[[int, int, str], None]


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _save_still(image: Image.Image, source: Path, output: Path, width: int, mode: str, charset: str) -> list[Path]:
    art = image_to_art(image, width, mode, charset)
    txt = output / f"{source.stem}_ascii.txt"
    png = output / f"{source.stem}_ascii.png"
    save_text(art, txt)
    render_art_image(art, png, mode)
    return [txt, png]


def convert_image(source: Path, output: Path, width: int, mode: str, charset: str) -> list[Path]:
    _ensure_dir(output)
    with Image.open(source) as image:
        return _save_still(image.copy(), source, output, width, mode, charset)


def convert_gif(source: Path, output: Path, width: int, mode: str, charset: str,
                max_frames: int = 360, progress: Progress | None = None) -> list[Path]:
    """Converte o GIF completo com amostragem controlada e pouca memória temporária."""
    _ensure_dir(output)
    frames: list[Image.Image] = []
    durations: list[int] = []
    with Image.open(source) as gif:
        total = int(getattr(gif, "n_frames", 1))
        step = max(1, (total + max_frames - 1) // max_frames)
        first_art: ArtFrame | None = None
        pending_duration = 0
        selected = 0
        for index in range(total):
            gif.seek(index)
            pending_duration += int(gif.info.get("duration", 100) or 100)
            if index % step != 0:
                continue
            art = image_to_art(gif.convert("RGB"), width, mode, charset, fast=False)
            if first_art is None:
                first_art = art
            # Renderiza em memória: evita milhares de operações de disco em GIFs longos.
            rendered_image = art_to_image(art, mode)
            frames.append(rendered_image.quantize(colors=256, method=Image.Quantize.MEDIANCUT))
            rendered_image.close()
            durations.append(max(20, pending_duration))
            pending_duration = 0
            selected += 1
            if progress:
                progress(selected, min(max_frames, (total + step - 1) // step), "Convertendo GIF")
            if selected >= max_frames:
                break
        if pending_duration and durations:
            durations[-1] += pending_duration

    if not frames or first_art is None:
        raise ValueError("Não foi possível ler os quadros deste GIF.")
    txt = output / f"{source.stem}_ascii.txt"
    save_text(first_art, txt)
    gif_path = output / f"{source.stem}_ascii.gif"
    frames[0].save(
        gif_path, save_all=True, append_images=frames[1:], duration=durations,
        loop=0, optimize=False, disposal=2,
    )
    png_path = output / f"{source.stem}_ascii.png"
    frames[0].save(png_path)
    return [txt, png_path, gif_path]


def _run_ffmpeg(args: list[str]) -> None:
    try:
        result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except FileNotFoundError as exc:
        raise RuntimeError("FFmpeg não foi encontrado. Instale o FFmpeg e tente novamente.") from exc
    if result.returncode != 0:
        message = result.stderr.strip().splitlines()
        detail = message[-1] if message else "erro desconhecido"
        raise RuntimeError(f"FFmpeg não conseguiu processar o arquivo: {detail}")


def _video_duration(source: Path) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(source)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    if probe.returncode != 0:
        return None
    try:
        duration = float(json.loads(probe.stdout)["format"]["duration"])
        return duration if duration > 0 else None
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        return None


def convert_video(source: Path, output: Path, width: int, mode: str, charset: str,
                  fps: int = 30, max_frames: int = 3600, progress: Progress | None = None) -> list[Path]:
    """Converte o vídeo usando quadros JPG já reduzidos, economizando CPU e armazenamento."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg não está instalado ou não está no PATH. Consulte o README.md.")
    if not shutil.which("ffprobe"):
        raise RuntimeError("FFprobe não foi encontrado. Instale a distribuição completa do FFmpeg.")
    _ensure_dir(output)
    effective_fps = float(fps)
    duration = _video_duration(source)
    if duration:
        effective_fps = min(effective_fps, max_frames / duration)
    if effective_fps < fps:
        print(f"\nAviso: o FPS foi ajustado de {fps} para {effective_fps:.2f} para processar o vídeo inteiro sem cortar sua duração.")

    with tempfile.TemporaryDirectory(prefix="pixel2ascii_") as temp_name:
        temp = Path(temp_name)
        extracted = temp / "input"
        rendered = temp / "rendered"
        extracted.mkdir()
        rendered.mkdir()
        pattern = str(extracted / "frame_%06d.jpg")
        # Reduz o vídeo antes de gravar os quadros; não salva PNGs enormes em resolução original.
        _run_ffmpeg([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(source),
            "-vf", f"fps={effective_fps:.5f},scale={width}:-2:flags=lanczos",
            "-frames:v", str(max_frames), "-q:v", "2", "-vsync", "0", pattern,
        ])
        input_frames = sorted(extracted.glob("frame_*.jpg"))
        if not input_frames:
            raise RuntimeError("Nenhum quadro foi extraído do vídeo.")
        first_art: ArtFrame | None = None
        for index, frame_path in enumerate(input_frames, start=1):
            with Image.open(frame_path) as frame:
                art = image_to_art(frame, width, mode, charset, fast=False)
            if first_art is None:
                first_art = art
            rendered_path = rendered / f"frame_{index:06d}.jpg"
            render_art_image(art, rendered_path, mode)
            if progress:
                progress(index, len(input_frames), "Convertendo vídeo")
        assert first_art is not None
        txt = output / f"{source.stem}_ascii.txt"
        save_text(first_art, txt)
        png = output / f"{source.stem}_ascii.png"
        # O primeiro quadro JPG é convertido para PNG para manter o nome/formato prometidos.
        with Image.open(rendered / "frame_000001.jpg") as first:
            first.save(png, format="PNG")
        mp4 = output / f"{source.stem}_ascii.mp4"
        _run_ffmpeg([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-framerate", f"{effective_fps:.5f}", "-i", str(rendered / "frame_%06d.jpg"),
            "-i", str(source), "-map", "0:v:0", "-map", "1:a?",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(mp4),
        ])
        return [txt, png, mp4]


def _iter_mjpeg(pipe, chunk_size: int = 8192) -> Iterator[Image.Image]:
    """Lê quadros JPEG diretamente do pipe do FFmpeg sem criar centenas de arquivos."""
    buffer = bytearray()
    while True:
        read = getattr(pipe, "read1", pipe.read)
        chunk = read(chunk_size)
        if not chunk:
            break
        buffer.extend(chunk)
        while True:
            start = buffer.find(b"\xff\xd8")
            if start < 0:
                if len(buffer) > 1:
                    del buffer[:-1]
                break
            if start > 0:
                del buffer[:start]
            end = buffer.find(b"\xff\xd9", 2)
            if end < 0:
                break
            data = bytes(buffer[:end + 2])
            del buffer[:end + 2]
            with Image.open(BytesIO(data)) as image:
                yield image.convert("RGB")


def preview_animated_media(source: Path, kind: str, width: int, mode: str, charset: str,
                           preview_fps: int = 24, max_frames: int = 900) -> None:
    """Pré-renderiza e repete GIF/vídeo sem parar até ENTER (ou Q)."""
    import sys
    from .terminal import BOLD, CYAN, GREEN, RESET

    columns, rows = terminal_size()
    aspect_width = max(20, min(width, columns - 2))
    frames: list[tuple[str, float]] = []
    target_fps = max(1, min(int(preview_fps), 30))

    def make_payload(frame: Image.Image) -> str:
        aspect = frame.height / max(1, frame.width)
        max_by_height = int(max(10, rows - 5) / max(0.10, aspect * 0.48))
        preview_width = max(20, min(aspect_width, max_by_height))
        art = image_to_art(frame, preview_width, mode, charset, fast=False)
        return terminal_art_text(art, mode, columns)

    if kind == "gif":
        with Image.open(source) as gif:
            total = int(getattr(gif, "n_frames", 1))
            step = max(1, (total + max_frames - 1) // max_frames)
            pending_duration = 0
            for frame_index in range(total):
                gif.seek(frame_index)
                pending_duration += int(gif.info.get("duration", 100) or 100)
                if frame_index % step != 0:
                    continue
                frame = gif.convert("RGB")
                payload = make_payload(frame)
                delay = max(1 / target_fps, pending_duration / 1000.0)
                frames.append((payload, delay))
                pending_duration = 0
                if len(frames) >= max_frames:
                    break
        if pending_duration and frames:
            payload, delay = frames[-1]
            frames[-1] = (payload, delay + pending_duration / 1000.0)

    elif kind == "video":
        if not shutil.which("ffmpeg"):
            raise RuntimeError("FFmpeg não foi encontrado para reproduzir a prévia do vídeo.")
        effective_fps = float(target_fps)
        duration = _video_duration(source)
        if duration:
            effective_fps = min(effective_fps, max_frames / duration)
        scaled_width = min(aspect_width, columns - 2)
        vf = f"fps={effective_fps:.5f},scale={scaled_width}:-2:flags=lanczos"
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(source),
            "-vf", vf, "-frames:v", str(max_frames), "-q:v", "3",
            "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
        ]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            if process.stdout is None:
                raise RuntimeError("Não foi possível iniciar a prévia do vídeo.")
            for frame in _iter_mjpeg(process.stdout):
                frames.append((make_payload(frame), 1 / max(1.0, effective_fps)))
            return_code = process.wait()
            error = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
            if return_code != 0:
                raise RuntimeError(error.strip().splitlines()[-1] if error.strip() else "Falha ao ler o vídeo.")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            if process.stdout:
                process.stdout.close()
            if process.stderr:
                process.stderr.close()
    else:
        raise ValueError("A prévia animada aceita GIF ou vídeo.")

    if not frames:
        raise RuntimeError("Não foi possível extrair quadros para a prévia animada.")

    # Um único payload por quadro: menos operações no Python e menos comandos ANSI
    # (a paleta xterm-256 é compacta e as sequências iguais são reaproveitadas).
    interactive = sys.stdin.isatty()
    heading = f"{CYAN}{BOLD}PRÉVIA ANIMADA EM LOOP{RESET} — {source.name}"
    sys.stdout.write("\033[?1049h\033[?25l")  # tela alternativa e cursor oculto
    try:
        with KeyPoller() as keys:
            index = 0
            while True:
                payload, delay = frames[index]
                status = f"{GREEN}Quadro {index + 1}/{len(frames)} • ENTER ou Q para encerrar{RESET}"
                sys.stdout.write("\033[H" + heading + "\n" + status + "\n\n" + payload + "\033[J")
                sys.stdout.flush()
                if not interactive and index + 1 >= len(frames):
                    break
                deadline = time.monotonic() + max(0.01, delay)
                while time.monotonic() < deadline:
                    key = keys.poll(0.02)
                    if key in ("\r", "\n", "q", "Q", "\x03"):
                        return
                index = (index + 1) % len(frames)
    finally:
        sys.stdout.write("\033[?25h\033[?1049l")
        sys.stdout.flush()

def DIM_COUNTER(index: int, total: int | None) -> str:
    if total:
        return f"{GREEN}Quadro {index}/{total} • ENTER para interromper{RESET}"
    return f"{GREEN}Quadro {index} • ENTER para interromper{RESET}"
