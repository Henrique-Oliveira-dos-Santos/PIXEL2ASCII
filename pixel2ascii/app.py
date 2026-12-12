"""Aplicação interativa do PIXEL2ASCII."""
from __future__ import annotations

import time
from pathlib import Path

from .converter import CHARSETS, backend_description, image_to_art, terminal_art, terminal_art_text
from .media import convert_gif, convert_image, convert_video, preview_animated_media
from .terminal import (BOLD, CYAN, DIM, GREEN, RED, RESET, YELLOW, KeyPoller,
                       _skull_frame, animate_skull, ask_int, ask_yes_no, banner, clear, enable_ansi, pause, terminal_size, terminal_width)

ROOT = Path(__file__).resolve().parent.parent
EXPORTS = ROOT / "exports"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
GIF_EXTS = {".gif"}
VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v"}
SKULL_GIF = ROOT / "assets" / "skull.gif"
SUPPORTED = IMAGE_EXTS | GIF_EXTS | VIDEO_EXTS


def _clean_path(raw: str) -> Path:
    return Path(raw.strip().strip('"').strip("'")).expanduser()


def _choose_file() -> tuple[Path, str] | None:
    print(f"\n{CYAN}Onde está o arquivo? Você pode informar o caminho completo ou uma pasta.{RESET}")
    raw = input(f"{GREEN}Caminho > {RESET}").strip()
    if not raw:
        print(f"{YELLOW}Nenhum caminho informado.{RESET}")
        return None
    path = _clean_path(raw)
    if not path.exists():
        print(f"{RED}Caminho não encontrado: {path}{RESET}")
        return None
    if path.is_dir():
        files = sorted(p for p in path.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED)
        if not files:
            print(f"{YELLOW}Não encontrei imagens, GIFs ou vídeos nessa pasta.{RESET}")
            return None
        print(f"\n{BOLD}Arquivos encontrados:{RESET}")
        for i, item in enumerate(files[:50], 1):
            print(f"  [{i}] {item.name}")
        if len(files) > 50:
            print(f"  {DIM}... e mais {len(files) - 50} arquivo(s).{RESET}")
        choice = ask_int("\nEscolha o número do arquivo: ", 1, 1, min(len(files), 50))
        path = files[choice - 1]
    if not path.is_file() or path.suffix.lower() not in SUPPORTED:
        print(f"{RED}Formato não reconhecido ou não suportado: {path.suffix or '(sem extensão)'}{RESET}")
        return None
    ext = path.suffix.lower()
    kind = "gif" if ext in GIF_EXTS else "video" if ext in VIDEO_EXTS else "image"
    return path, kind


def _choose_mode() -> str:
    print(f"\n{BOLD}ESCOLHA O VISUAL:{RESET}")
    print("  [1] Preto e branco")
    print("  [2] Colorido (cores originais)")
    print("  [3] Verde Matrix")
    option = ask_int("\nEstilo [1-3, padrão 1]: ", 1, 1, 3)
    return {1: "bw", 2: "color", 3: "matrix"}[option]


def _choose_charset() -> str:
    print(f"\n{BOLD}CONJUNTO DE CARACTERES:{RESET}")
    for index, (name, chars) in enumerate(CHARSETS.items(), 1):
        sample = chars[:22].replace(" ", "·")
        print(f"  [{index}] {name:<10} {DIM}{sample}{RESET}")
    print("  [4] Personalizado")
    option = ask_int("\nConjunto [1-4, padrão 1]: ", 1, 1, 4)
    if option == 4:
        custom = input("Digite os caracteres do mais escuro ao mais claro: ").rstrip("\n")
        if len(custom) < 3:
            print(f"{YELLOW}Poucos caracteres; usando o conjunto padrão.{RESET}")
            return CHARSETS["Padrão"]
        return custom
    return list(CHARSETS.values())[option - 1]


def _progress(done: int, total: int, label: str) -> None:
    total = max(total, 1)
    percent = min(100, int(done * 100 / total))
    size = 24
    filled = int(size * percent / 100)
    bar = "█" * filled + "░" * (size - filled)
    print(f"\r{CYAN}{label}: [{bar}] {percent:3d}% ({done}/{total}){RESET}", end="", flush=True)
    if done >= total:
        print()


def _preview_image(path: Path, width: int, mode: str, charset: str) -> None:
    try:
        from PIL import Image
        with Image.open(path) as image:
            art = image_to_art(image.copy(), width, mode, charset)
        clear()
        banner()
        print(f"\n{BOLD}PRÉVIA ASCII{RESET} — {path.name}\n")
        terminal_art(art, mode, terminal_width())
    except Exception as exc:
        print(f"{YELLOW}Não foi possível exibir a prévia: {exc}{RESET}")


def run_conversion(expected_kind: str | None = None) -> None:
    selected = _choose_file()
    if not selected:
        pause()
        return
    source, kind = selected
    if expected_kind and kind != expected_kind:
        labels = {"image": "imagem", "gif": "GIF animado", "video": "vídeo"}
        print(f"{RED}Você escolheu {labels[expected_kind]}, mas o arquivo informado é do tipo {labels[kind]}.{RESET}")
        pause()
        return
    print(f"\n{GREEN}Arquivo selecionado:{RESET} {source}")
    mode = _choose_mode()
    charset = _choose_charset()
    default_width = min(80, max(40, terminal_width() - 2))
    width = ask_int(f"\nLargura em caracteres [padrão {default_width}, 20-240]: ", default_width, 20, 240)
    fps = 30
    if kind == "video":
        fps = ask_int("\nFPS da conversão [padrão 30, 1-60]: ", 30, 1, 60)
    output_raw = input(f"\nPasta de saída [ENTER = {EXPORTS}]: ").strip()
    output = _clean_path(output_raw) if output_raw else EXPORTS
    try:
        output.mkdir(parents=True, exist_ok=True)
        existing = list(output.glob(f"{source.stem}_ascii.*"))
        if existing and not ask_yes_no("Já existem arquivos de saída com esse nome. Deseja sobrescrever?", default=False):
            print(f"{YELLOW}Conversão cancelada para preservar os arquivos existentes.{RESET}")
            pause()
            return
        print(f"\n{CYAN}Iniciando conversão...{RESET}")
        if kind == "image":
            results = convert_image(source, output, width, mode, charset)
        elif kind == "gif":
            results = convert_gif(source, output, width, mode, charset, progress=_progress)
        else:
            results = convert_video(source, output, width, mode, charset, fps=fps, progress=_progress)
        print(f"\n{GREEN}{BOLD}CONVERSÃO CONCLUÍDA!{RESET}")
        for result in results:
            print(f"  {GREEN}✓{RESET} {result}")
        if ask_yes_no("\nExibir a prévia ASCII no terminal?", default=True):
            if kind == "image":
                _preview_image(source, width, mode, charset)
            else:
                print(f"\n{CYAN}Prévia animada em loop contínuo. Pressione ENTER ou Q para encerrar.{RESET}")
                try:
                    preview_animated_media(source, kind, width, mode, charset, preview_fps=min(fps, 30))
                except KeyboardInterrupt:
                    print(f"\n{YELLOW}Prévia interrompida.{RESET}")
        print(f"\n{GREEN}Arquivos exportados com sucesso.{RESET}")
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Conversão interrompida pelo usuário.{RESET}")
    except Exception as exc:
        print(f"\n{RED}{BOLD}ERRO:{RESET} {exc}")
    pause()


def _load_skull_frames() -> list[tuple[str, float]]:
    """Carrega o GIF personalizado da caveira, caso o usuário o disponibilize."""
    if not SKULL_GIF.is_file():
        return []
    try:
        from PIL import Image
        frames: list[tuple[str, float]] = []
        with Image.open(SKULL_GIF) as gif:
            total = int(getattr(gif, "n_frames", 1))
            step = max(1, (total + 79) // 80)
            for index in range(0, total, step):
                gif.seek(index)
                frame = gif.convert("RGB")
                columns, rows = terminal_size()
                aspect = frame.height / max(1, frame.width)
                max_width = max(20, min(34, columns - 2, int(max(8, rows - 16) / max(0.10, aspect * 0.48))))
                art = image_to_art(frame, width=max_width, mode="bw", fast=True)
                frames.append((terminal_art_text(art, "bw", 38), max(0.04, (gif.info.get("duration", 100) or 100) / 1000)))
        return frames
    except Exception as exc:
        print(f"{YELLOW}Não consegui carregar assets/skull.gif: {exc}{RESET}")
        return []


def _animated_menu_choice(skull_frames: list[tuple[str, float]]) -> str:
    """Mantém a caveira animada no menu enquanto aguarda ENTER."""
    import sys
    columns, _ = terminal_size()
    angle = 0.0
    frame_index = 0
    frame_elapsed = 0.0
    typed = ""
    if not sys.stdin.isatty():
        clear()
        banner()
        print(_skull_frame(0.0, width=min(35, columns - 2), height=10))
        print("\n  [1] Converter imagem\n  [2] Converter GIF animado\n  [3] Converter vídeo\n  [4] Detectar automaticamente\n  [0] Sair")
        return input("\nSelecione uma opção e pressione ENTER > ").strip()

    sys.stdout.write("\033[?25l")
    try:
        with KeyPoller() as keys:
            while True:
                if skull_frames:
                    art, delay = skull_frames[frame_index % len(skull_frames)]
                    frame_elapsed += 0.066
                    if frame_elapsed >= delay:
                        frame_index = (frame_index + 1) % len(skull_frames)
                        frame_elapsed = 0.0
                else:
                    art = _skull_frame(angle, width=min(35, columns - 2), height=10)
                    angle += 0.22

                menu = [
                    f"{GREEN}[1]{RESET} Converter imagem",
                    f"{GREEN}[2]{RESET} Converter GIF animado",
                    f"{GREEN}[3]{RESET} Converter vídeo",
                    f"{GREEN}[4]{RESET} Detectar automaticamente pelo arquivo",
                    f"{GREEN}[0]{RESET} Sair",
                ]
                width_line = "━" * max(20, min(columns, 72) - 4)
                top = f"{GREEN}{BOLD}{width_line}{RESET}\n{GREEN}{BOLD}  PIXEL2ASCII {RESET}{DIM}v1.2.0 • IMAGE / GIF / VIDEO{RESET}\n{GREEN}{BOLD}{width_line}{RESET}\n"
                screen = "\033[H\033[2J" + top + "\n" + art.rstrip() + "\n\n" + "\n".join("  " + item for item in menu)
                screen += f"\n\n{DIM}Digite uma opção e pressione ENTER. A caveira fica em animação contínua.{RESET}"
                screen += f"\n{DIM}Aceleração ativa: {backend_description()}{RESET}"
                screen += f"\n{GREEN}Seleção: {typed or '_'}{RESET}"
                sys.stdout.write(screen)
                sys.stdout.flush()

                key = keys.poll(0.0)
                if key in ("\r", "\n"):
                    if typed in {"0", "1", "2", "3", "4"}:
                        return typed
                elif key in ("\x7f", "\b"):
                    typed = typed[:-1]
                elif key in {"0", "1", "2", "3", "4"}:
                    typed = key
                elif key in ("q", "Q"):
                    return "0"
                time.sleep(0.066)
    finally:
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()


def main() -> None:
    enable_ansi()
    skull_frames = _load_skull_frames()
    try:
        animate_skull(seconds=1.4, skull_frames=skull_frames)
        while True:
            option = _animated_menu_choice(skull_frames)
            if option == "0":
                clear()
                print(f"{GREEN}Obrigado por usar o PIXEL2ASCII! Até a próxima. 👋{RESET}")
                return
            if option not in {"1", "2", "3", "4"}:
                print(f"{YELLOW}Opção inválida.{RESET}")
                time.sleep(1)
                continue
            expected = {"1": "image", "2": "gif", "3": "video"}.get(option)
            run_conversion(expected_kind=expected)
    except (KeyboardInterrupt, EOFError):
        print(f"\n{YELLOW}PIXEL2ASCII encerrado.{RESET}")

if __name__ == "__main__":
    main()
