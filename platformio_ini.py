"""
Automatická úprava platformio.ini v pracovním projektu.

Originální projekt má v platformio.ini řádek 'platform = espressif32'
bez čísla verze, což PlatformIO interpretuje jako "vždy nejnovější dostupná
verze". Nejnovější verze (ESP32 Arduino jádro 3.x) ale odstranila některé
starší funkce (ledcSetup, ledcAttachPin), na kterých staví knihovna
'statusLED' použitá tímto projektem - kompilace by na nich vždy selhala.

Autor projektu si je toho vědom (viz jeho vlastní zakomentovaná poznámka
v souboru), a doporučuje konkrétně ověřenou verzi 6.0.1. Tuhle verzi tady
připínáme automaticky, aby uživatel nemusel nic řešit ručně.
"""

import json
import re
from pathlib import Path

KNOWN_COMPATIBLE_VERSION = "6.0.1"

# 自动钉版标记 (识别"我们自己写过的行", 允许后续改写)
AUTO_PIN_MARK = "Configurátorem"

_platform_line_re = re.compile(
    r"^(\s*)platform\s*=\s*espressif32\s*(?:@\s*([\d.]+)\s*)?(;(.*))?$"
)


def _ver_tuple(v: str) -> tuple:
    try:
        return tuple(int(x) for x in v.split("."))
    except ValueError:
        return (0,)


def installed_platform_versions() -> list[str]:
    """扫描 ~/.platformio/platforms, 返回本机已安装(可离线使用)的
    espressif32 版本号列表, 从高到低排序."""
    import re as _re
    root = Path.home() / ".platformio" / "platforms"
    found: list[str] = []
    if not root.exists():
        return found
    for d in root.iterdir():
        if not d.is_dir() or not d.name.startswith("espressif32"):
            continue
        pj = d / "platform.json"
        if not pj.exists():
            continue
        try:
            ver = json.loads(pj.read_text(encoding="utf-8")).get("version", "")
        except (json.JSONDecodeError, OSError):
            continue
        m = _re.match(r"^(\d+\.\d+\.\d+)", ver)
        if m and m.group(1) not in found:
            found.append(m.group(1))
    found.sort(key=_ver_tuple, reverse=True)
    return found


def choose_pin_version(preferred: str = KNOWN_COMPATIBLE_VERSION) -> str:
    """钉版策略: 首选版本已缓存 -> 用它; 否则用本机已缓存的最高版本
    (离线可编译); 一个都没有 -> 仍返回首选 (联网时正常下载)."""
    installed = installed_platform_versions()
    if not installed:
        return preferred
    if preferred in installed:
        return preferred
    return installed[0]


def fallback_pin_version(current: str) -> str | None:
    """编译因网络失败时的备选: 已缓存版本里比 current 低的最高版本."""
    installed = [v for v in installed_platform_versions() if _ver_tuple(v) < _ver_tuple(current)]
    return installed[0] if installed else None


def pin_compatible_platform_version(
    platformio_ini_path: Path, version: str = None
) -> bool:
    """
    Najde řádek 'platform = espressif32' a připne ho na funkční verzi.
    version=None -> automatická volba: preferovaná verze, nebo (pokud
    lokálně není stažená) nejvyšší již nainstalovaná verze - tím pádem
    funguje i offline. Ručně připnuté verze (bez našeho markeru) se nemění.
    """
    if version is None:
        version = choose_pin_version()
    with open(platformio_ini_path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines()
    changed = False
    for i, line in enumerate(lines):
        m = _platform_line_re.match(line)
        if not m:
            continue
        indent, pinned_ver, comment = m.group(1), m.group(2), m.group(3) or ""
        # 已经是我们的自动钉版且版本相同 -> 不动
        if pinned_ver == version and AUTO_PIN_MARK in comment:
            return False
        # 用户手动钉的版本(行内有版本号但没有我们的标记) -> 尊重, 不改
        if pinned_ver and AUTO_PIN_MARK not in comment:
            return False
        lines[i] = (
            f"{indent}platform = espressif32 @ {version} "
            f"; verze automaticky připnuta TankSound Configurátorem "
            f"kvůli kompatibilitě se staršími knihovnami projektu"
        )
        changed = True
        break
    if changed:
        with open(platformio_ini_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(nl.join(lines) + nl)
    return changed
