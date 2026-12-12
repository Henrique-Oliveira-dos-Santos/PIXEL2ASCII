"""Interface de terminal e animação ASCII do PIXEL2ASCII."""
from __future__ import annotations

import math
import os
import shutil
import sys
import time

RESET = "\033[0m"
GREEN = "\033[92m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RED = "\033[91m"
DIM = "\033[2m"
BOLD = "\033[1m"


def enable_ansi() -> None:
    if os.name == "nt":
        try:
            from colorama import just_fix_windows_console
            just_fix_windows_console()
        except Exception:
            pass


def clear() -> None:
    if os.name == "nt":
        os.system("cls")
    elif not os.environ.get("TERM"):
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()
    else:
        os.system("clear")


def terminal_size() -> tuple[int, int]:
    size = shutil.get_terminal_size((80, 24))
    return max(40, size.columns), max(12, size.lines)


def terminal_width(default: int = 80) -> int:
    return max(40, shutil.get_terminal_size((default, 24)).columns)


def _skull_frame(angle: float, width: int = 43, height: int = 19) -> str:
    """Caveira sombreada com órbitas profundas, nariz, maçãs do rosto e dentes."""
    width = max(25, width)
    height = max(12, height)
    grid = [[" " for _ in range(width)] for _ in range(height)]
    c = math.cos(angle)
    scale = 0.28 + 0.72 * abs(c)
    shades = " .,:-~=+*#%@"
    center = (width - 1) / 2

    for row in range(height):
        y = (row / (height - 1)) * 2.0 - 1.0
        for col in range(width):
            screen_x = (col - center) / (width * 0.39)
            x = screen_x / max(scale, 0.28)

            # Crânio arredondado no topo, afunilando até a mandíbula.
            vertical = (y + 0.035) / 0.99
            if abs(vertical) >= 1:
                continue
            head_limit = 0.92 * math.sqrt(max(0.0, 1 - vertical * vertical))
            if y > 0.30:
                head_limit *= 1.0 - 0.23 * min(1.0, (y - 0.30) / 0.67)
            if abs(x) > head_limit:
                continue

            edge = head_limit - abs(x)
            light = 0.56 - 0.23 * x + 0.17 * (-y) - 0.12 * abs(x) ** 1.5
            light += 0.035 * math.cos(angle)
            char = shades[max(0, min(len(shades) - 1, int(light * (len(shades) - 1))))]
            if edge < 0.055:
                char = "#"

            # Arcadas supraorbitais e duas cavidades oculares bem marcadas.
            eye_hit = False
            for eye_x in (-0.34, 0.34):
                projected_eye = eye_x * scale
                dx = (screen_x - projected_eye) / max(0.10, 0.235 * scale)
                dy = (y + 0.16) / 0.285
                socket = dx * dx + dy * dy
                if socket < 0.68:
                    char = " "
                    eye_hit = True
                    break
                if socket < 1.12:
                    char = "." if socket > 0.88 else ":"
                    eye_hit = True
                    break
            if eye_hit:
                grid[row][col] = char
                continue

            # Ponte nasal e cavidade triangular central.
            if -0.02 < y < 0.18 and abs(screen_x) < 0.075 * scale:
                char = ":"
            if 0.16 < y < 0.50:
                nose_width = max(0.012, (0.51 - y) * 0.31)
                if abs(screen_x) < nose_width * scale:
                    char = " " if y > 0.27 else "."

            # Relevos das maçãs do rosto.
            if 0.12 < y < 0.46 and 0.38 * scale < abs(screen_x) < 0.69 * scale:
                char = ":" if y < 0.31 else "."

            # Linha da boca e dentes individuais da mandíbula.
            if 0.54 < y < 0.88 and abs(screen_x) < 0.54 * scale:
                tooth = int((screen_x / max(scale, 0.2) + 0.56) * 9)
                if y < 0.63:
                    char = "-" if tooth % 2 == 0 else "="
                elif y < 0.80:
                    char = "|" if tooth % 2 == 0 else ":"
                else:
                    char = "_" if tooth % 2 == 0 else "."
            grid[row][col] = char

    # Uma pequena curva inferior fecha a mandíbula, inclusive em tamanhos compactos.
    bottom = width // 2
    for offset, char in zip(range(-2, 3), "_._._"):
        grid[-1][bottom + offset] = char
    return "\n".join("".join(line).rstrip() for line in grid)


def skull_logo(width: int = 37, height: int = 15) -> str:
    return _skull_frame(0.10, width=width, height=height)


def animate_skull(seconds: float = 2.0, skull_frames: list[tuple[str, float]] | None = None) -> None:
    """Anima a caveira antes do menu, usando o GIF personalizado quando presente."""
    enable_ansi()
    frames = 32
    delay = seconds / frames
    columns, _ = terminal_size()
    skull_width = min(43, columns - 2)
    skull_height = 19 if skull_width >= 40 else 16
    sys.stdout.write("\033[?25l\033[2J\033[H")
    try:
        for i in range(frames):
            if skull_frames:
                skull = skull_frames[i % len(skull_frames)][0]
            else:
                angle = (i / frames) * math.tau
                skull = _skull_frame(angle, width=skull_width, height=skull_height)
            title = f"{GREEN}{BOLD}PIXEL2ASCII{RESET}  {DIM}v1.2.0{RESET}"
            sys.stdout.write("\033[H" + title + "\n\n" + GREEN + skull + RESET + "\n")
            sys.stdout.flush()
            time.sleep(delay)
    finally:
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()
    time.sleep(0.12)


def banner() -> None:
    width = min(terminal_width(), 72)
    line = "━" * max(20, width - 4)
    print(f"{GREEN}{BOLD}{line}{RESET}")
    print(f"{GREEN}{BOLD}  PIXEL2ASCII {RESET}{DIM}v1.2.0 • IMAGE / GIF / VIDEO{RESET}")
    print(f"{GREEN}{BOLD}{line}{RESET}")


def pause() -> None:
    try:
        input(f"\n{DIM}Pressione ENTER para continuar...{RESET}")
    except (EOFError, KeyboardInterrupt):
        pass


def ask_int(prompt: str, default: int, minimum: int, maximum: int) -> int:
    while True:
        raw = input(prompt).strip()
        if not raw:
            return default
        try:
            value = int(raw)
            if minimum <= value <= maximum:
                return value
        except ValueError:
            pass
        print(f"{YELLOW}Digite um número entre {minimum} e {maximum}.{RESET}")


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    suffix = "S/n" if default else "s/N"
    raw = input(f"{prompt} ({suffix}): ").strip().lower()
    if not raw:
        return default
    return raw in {"s", "sim", "y", "yes"}

class KeyPoller:
    """Leitor de teclas sem bloquear a animação (Termux/Linux/macOS/Windows)."""
    def __init__(self) -> None:
        self._fd = None
        self._old_settings = None

    def __enter__(self):
        if os.name != "nt" and sys.stdin.isatty():
            try:
                import termios
                self._fd = sys.stdin.fileno()
                self._old_settings = termios.tcgetattr(self._fd)
                new_settings = termios.tcgetattr(self._fd)
                new_settings[3] &= ~(termios.ICANON | termios.ECHO)
                new_settings[6][termios.VMIN] = 1
                new_settings[6][termios.VTIME] = 0
                termios.tcsetattr(self._fd, termios.TCSADRAIN, new_settings)
            except Exception:
                self._fd = None
                self._old_settings = None
        return self

    def poll(self, timeout: float = 0.0) -> str | None:
        if os.name == "nt":
            try:
                import msvcrt
                if msvcrt.kbhit():
                    key = msvcrt.getwch()
                    if key in ("\x00", "\xe0"):
                        if msvcrt.kbhit():
                            msvcrt.getwch()
                        return None
                    return key
            except Exception:
                return None
            return None

        try:
            import select
            target = self._fd if self._fd is not None else sys.stdin
            ready, _, _ = select.select([target], [], [], max(0.0, timeout))
            if ready:
                if self._fd is not None:
                    return os.read(self._fd, 1).decode("utf-8", errors="ignore")
                return sys.stdin.read(1)
        except Exception:
            return None
        return None

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._fd is not None and self._old_settings is not None:
            try:
                import termios
                termios.tcsetattr(self._fd, termios.TCSADRAIN, self._old_settings)
            except Exception:
                pass
