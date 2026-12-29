"""Ukládání a načítání trvalých nastavení uživatele (jazyk programu apod.)."""

import json
from pathlib import Path
from typing import Optional

from paths import SETTINGS_FILE, ensure_directories

SUPPORTED_LANGUAGES = ("cs", "en", "de", "zh")
DEFAULT_LANGUAGE = "zh"


def load_settings() -> dict:
    ensure_directories()
    if not SETTINGS_FILE.exists():
        return {}
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        # Poškozený soubor nastavení nesmí shodit celý program.
        return {}


def save_settings(data: dict) -> None:
    ensure_directories()
    SETTINGS_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def get_language() -> Optional[str]:
    lang = load_settings().get("language")
    return lang if lang in SUPPORTED_LANGUAGES else None


def set_language(lang: str) -> None:
    if lang not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {lang}")
    data = load_settings()
    data["language"] = lang
    save_settings(data)


DEFAULT_LEVEL_MODE = "green"  # green=začátečník, yellow=pokročilý, red=expert


def get_level_mode() -> str:
    mode = load_settings().get("levelMode")
    return mode if mode in ("green", "yellow", "red") else DEFAULT_LEVEL_MODE


def set_level_mode(mode: str) -> None:
    if mode not in ("green", "yellow", "red"):
        raise ValueError(f"Unsupported level mode: {mode}")
    data = load_settings()
    data["levelMode"] = mode
    save_settings(data)


def get_web_interface_choice() -> str:
    """'original' = puvodni web od autora projektu, 'new' = nas novy (zatim neni hotovy)."""
    choice = load_settings().get("webInterfaceChoice")
    return choice if choice in ("original", "new") else "original"


def set_web_interface_choice(choice: str) -> None:
    if choice not in ("original", "new"):
        raise ValueError(f"Unsupported web interface choice: {choice}")
    data = load_settings()
    data["webInterfaceChoice"] = choice
    save_settings(data)


# ---------------------------------------------------------------------------
# 固件源码仓库设置 (fork 支持): 默认指向上游原作者仓库, 用户可改为自己的 fork
# ---------------------------------------------------------------------------
DEFAULT_SOURCE_OWNER = "TheDIYGuy999"
DEFAULT_SOURCE_REPO = "Rc_Engine_Sound_ESP32"
DEFAULT_SOURCE_BRANCH = "master"


def get_source_repo() -> dict:
    data = load_settings()
    owner = data.get("sourceOwner") or DEFAULT_SOURCE_OWNER
    repo = data.get("sourceRepo") or DEFAULT_SOURCE_REPO
    branch = data.get("sourceBranch") or DEFAULT_SOURCE_BRANCH
    # 基本防呆: 非法字符直接回落默认值
    for val in (owner, repo, branch):
        if not val or any(c in val for c in ' \\@:"<>|&%$'):
            return {
                "owner": DEFAULT_SOURCE_OWNER,
                "repo": DEFAULT_SOURCE_REPO,
                "branch": DEFAULT_SOURCE_BRANCH,
            }
    return {"owner": owner, "repo": repo, "branch": branch}


def get_dash_bgr_env() -> str:
    """副板 TFT_eSPI 色彩环境: 'bgr' (默认 esp32dev) 或 'rgb' (esp32dev_rgb)."""
    env = load_settings().get("dashBgrEnv")
    return env if env in ("bgr", "rgb") else "bgr"


def set_dash_bgr_env(env: str) -> None:
    if env not in ("bgr", "rgb"):
        raise ValueError(f"Unsupported dash bgr env: {env}")
    data = load_settings()
    data["dashBgrEnv"] = env
    save_settings(data)


def set_source_repo(owner: str, repo: str, branch: str) -> None:
    if not owner or not repo or not branch:
        raise ValueError("owner/repo/branch must be non-empty")
    # branch 允许 '/' (如 feature/xxx), owner/repo 不允许
    if any(c in owner for c in ' /\\@:"<>|&%$'):
        raise ValueError(f"invalid character in owner: {owner}")
    if any(c in repo for c in ' /\\@:"<>|&%$'):
        raise ValueError(f"invalid character in repo: {repo}")
    if any(c in branch for c in ' \\@:"<>|&%$'):
        raise ValueError(f"invalid character in branch: {branch}")
    data = load_settings()
    data["sourceOwner"] = owner
    data["sourceRepo"] = repo
    data["sourceBranch"] = branch
    save_settings(data)
