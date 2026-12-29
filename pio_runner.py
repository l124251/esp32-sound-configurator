"""
Automatická správa Python závislostí, které potřebuje PlatformIO pro
kompilaci nejnovějších verzí ESP32 platformy (littlefs-python, fatfs-ng,
pyyaml a případně další, které se objeví v budoucnu).

Cíl: uživatel nikdy nemusí sám spouštět žádný 'pip install' příkaz -
program si všechno potřebné zjistí a doinstaluje sám, tiše, na pozadí.
"""

import re
import shutil
import subprocess
from pathlib import Path
from typing import Optional

# Známé případy, kdy se jméno Python modulu (to, co se objeví v chybové
# hlášce "No module named 'xxx'") liší od jména balíčku pro pip install.
MODULE_TO_PIP_PACKAGE = {
    "littlefs": "littlefs-python",
    "fatfs": "fatfs-ng",
    "yaml": "pyyaml",
}

_module_not_found_re = re.compile(r"No module named '([\w.]+)'")


def get_pio_command() -> list[str]:
    """返回可执行的 pio 命令。PATH 找不到时回退到默认安装位置。"""
    pio_path = shutil.which("pio")
    if pio_path:
        return ["pio"]
    home = Path.home()
    for cand in (
        home / ".platformio" / "penv" / "Scripts" / "pio.exe",   # Windows
        home / ".platformio" / "penv" / "bin" / "pio",            # macOS/Linux
    ):
        if cand.exists():
            return [str(cand)]
    return ["pio"]  # 让后续报错信息保持原样


def get_platformio_python() -> Optional[str]:
    """
    Zjistí cestu k Python interpretu, pod kterým reálně běží příkaz 'pio'.
    To je důležité proto, že na macOS/Windows může být PlatformIO nainstalované
    pod úplně jiným Pythonem, než je ten, co spouští náš vlastní program
    (např. přímo pod python.org instalací, ne pod tou z Homebrew).
    Zjišťujeme to přečtením 'shebang' řádku souboru 'pio' (u konzolových
    Python skriptů první řádek vždy ukazuje na interpret, pod kterým byly
    nainstalovány).
    """
    pio_path = shutil.which("pio")
    if not pio_path:
        home = Path.home()
        for cand in (
            home / ".platformio" / "penv" / "Scripts" / "pio.exe",
            home / ".platformio" / "penv" / "bin" / "pio",
        ):
            if cand.exists():
                pio_path = str(cand)
                break
    if not pio_path:
        return None
    # Windows 的 pio.exe 是二进制, 无 shebang - 直接用 penv 自带 python
    if pio_path.lower().endswith(".exe"):
        py = Path(pio_path).parent / "python.exe"
        if py.exists():
            return str(py)
    try:
        with open(pio_path, "r", encoding="utf-8", errors="ignore") as f:
            first_line = f.readline().strip()
    except (OSError, UnicodeDecodeError):
        return None
    if first_line.startswith("#!"):
        candidate = first_line[2:].strip()
        if Path(candidate).exists():
            return candidate
    return None


def pip_install(python_exe: str, pip_package: str) -> bool:
    """Nainstaluje balíček do daného Python interpretu. Vrátí True při úspěchu."""
    result = subprocess.run(
        [python_exe, "-m", "pip", "install", "--quiet", pip_package],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def ensure_known_dependencies() -> None:
    """
    Preventivně doinstaluje balíčky, o kterých už víme, že je nejnovější
    verze espressif32 platformy potřebuje. Bezpečné volat opakovaně -
    pokud už balíček nainstalovaný je, pip to jen rychle přeskočí.
    """
    python_exe = get_platformio_python()
    if not python_exe:
        return
    for pip_package in set(MODULE_TO_PIP_PACKAGE.values()):
        pip_install(python_exe, pip_package)


_platform_dl_fail_re = re.compile(
    r"(Could not process command|Failed to connect|Connection was reset|"
    r"unable to access|git.*clone.*failed|TimeoutError)", re.I)


def _lib_name_from_url(url: str) -> str:
    """从 GitHub 库 URL 提取本地缓存目录名 (与 lib_cache 目录约定一致)."""
    u = url.split("?")[0].rstrip("/")
    parts = [x for x in u.split("/") if x]
    if "archive" in parts:
        i = parts.index("archive")
        if i >= 1:
            return parts[i - 1]
    return parts[-1] if parts else ""


def _rewrite_lib_deps_to_cache(text: str) -> tuple[str, int]:
    """lib_deps 里的 https 库 -> 本地 ~/ESP32_Sound_Configurator/lib_cache/<name>."""
    from pathlib import Path as _P
    cache = _P.home() / "ESP32_Sound_Configurator" / "lib_cache"
    if not cache.exists():
        return text, 0
    count = 0

    def repl(mm):
        nonlocal count
        indent, url, tail = mm.group(1), mm.group(2), mm.group(3) or ""
        name = _lib_name_from_url(url)
        cand = cache / name
        if name and cand.exists() and any(cand.iterdir()):
            count += 1
            return f"{indent}file://{cand.as_posix()}{tail}"
        return mm.group(0)

    new_text = re.sub(r"^(\s*)(https?://\S+)(\s*(?:;.*)?)$", repl, text, flags=re.M)
    return new_text, count


def _try_pin_fallback(cwd: str) -> bool:
    """编译疑似因网络下载失败: platformio.ini 回退已缓存平台版本 +
    库依赖改指本地 lib_cache (存在才改)."""
    from pathlib import Path as _P
    import platformio_ini
    ini = _P(cwd) / "platformio.ini"
    if not ini.exists():
        return False
    with open(ini, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    changed = False

    m = re.search(r"^\s*platform\s*=\s*espressif32\s*@\s*([\d.]+)", text, re.M)
    if m:
        current = m.group(1)
        fb = platformio_ini.fallback_pin_version(current)
        if fb:
            new_text = re.sub(
                r"^(\s*platform\s*=\s*)espressif32\s*@\s*[\d.]+\s*(?:;[^\n]*)?$",
                lambda mm: f"{mm.group(1)}espressif32 @ {fb} ; 已回退到本地缓存版本 {fb} (原目标 {current} 下载失败)",
                text, count=1, flags=re.M)
            if new_text != text:
                text = new_text
                changed = True

    text2, nlibs = _rewrite_lib_deps_to_cache(text)
    if nlibs:
        text = text2
        changed = True

    if changed:
        with open(ini, "w", encoding="utf-8", newline="") as fh:
            fh.write(nl.join(text.splitlines()) + nl)
    return changed


def run_pio_with_auto_dependency_fix(
    args: list[str], cwd: str, max_attempts: int = 5
) -> subprocess.CompletedProcess:
    """
    Spustí 'pio' s danými argumenty. Pokud selže na 'ModuleNotFoundError',
    automaticky doinstaluje chybějící balíček do správného Python interpretu
    a zkusí to znovu - bez nutnosti čehokoliv ze strany uživatele.
    """
    python_exe = get_platformio_python()
    already_tried: set[str] = set()

    result = None
    for _attempt in range(max_attempts):
        result = subprocess.run(
            [*get_pio_command(), *args], cwd=cwd, capture_output=True, text=True
        )
        if result.returncode == 0:
            return result

        combined_output = (result.stdout or "") + (result.stderr or "")
        # fork: 平台/库下载失败 (网络不通) -> 回退到已缓存版本再试一次
        if _platform_dl_fail_re.search(combined_output) and "No module named" not in combined_output:
            if _try_pin_fallback(cwd):
                result = subprocess.run(
                    [*get_pio_command(), *args], cwd=cwd, capture_output=True, text=True
                )
                return result
            return result
        match = _module_not_found_re.search(combined_output)
        if not match or not python_exe:
            return result

        module_name = match.group(1).split(".")[0]
        if module_name in already_tried:
            # Už jsme to zkusili a nepomohlo to - dál by to jen zacyklilo.
            return result
        already_tried.add(module_name)

        pip_package = MODULE_TO_PIP_PACKAGE.get(module_name, module_name)
        pip_install(python_exe, pip_package)
        # ... a smyčka zkusí 'pio' spustit znovu.

    return result
