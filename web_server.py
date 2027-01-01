"""
Lokální webserver pro GUI verzi TankSound Configurátoru.

Používá jen vestavěné knihovny Pythonu (http.server) - žádné externí
závislosti navíc, stejně jako terminálová verze. Slouží dvě věci:
1. Servíruje statické soubory frontendu (web/index.html, app.js, style.css)
2. Poskytuje JSON API pod /api/..., které volá stejné moduly jako cli.py
   (vehicle_parser, updater, param_translations, pio_runner, sound_convert)

Stav (vybrané vozidlo, jeho rozparsované parametry) se drží v paměti
procesu mezi jednotlivými HTTP requesty - je to lokální nástroj pro
jednoho uživatele najednou, takže jednoduchý globální stav stačí a je
mnohem jednodušší než řešit session cookies apod.
"""

import json
import re
import shutil
import os
import tempfile
import threading
import zipfile
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, parse_qs

import pio_runner
import platformio_ini
import param_tiers
import settings
import sound_convert
import updater
import vehicle_parser as vp
import curves_parser as cvp
from i18n import Translator, get_texts
from paths import APP_DIR, VENDOR_SNAPSHOT_DIR, WORKING_PROJECT_DIR, ensure_directories
from param_translations import translate_category, translate_param_explanation
from param_labels import get_param_label, get_option_label

from app_paths import get_base_dir

WEB_DIR = get_base_dir() / "web"
PORT = 8743  # nahodne zvolene cislo portu, nepravdepodobne ze koliduje s necim jinym

# Registr "jednoduchých" nastavovacích souborů (ploché seznamy přepínačů/čísel),
# které se dají zobrazit stejným způsobem jako parametry vozidla - klíč je
# identifikátor karty v GUI, hodnota je cesta relativně k src/ adresáři
# pracovního projektu. Vozidlo (1_Vehicle.h) má vlastní speciální logiku
# (viz _api_select_vehicle) kvůli výběru ze seznamu, proto tady není.
SETTINGS_FILE_TABS: list[tuple[str, str, str]] = [
    ("remote", "遥控器设置", "2_Remote.h"),
    ("servos", "舵机输出", "7_Servos.h"),
    ("shaker", "震动马达", "5_Shaker.h"),
    ("general", "通用设置", "0_generalSettings.h"),
    ("esc", "ESC 与电池", "3_ESC.h"),
    ("transmission", "变速箱", "4_Transmission.h"),
    ("lights", "灯光", "6_Lights.h"),
    ("sound", "声音（通用）", "8_Sound.h"),
    ("dashboard", "仪表盘", "9_Dashboard.h"),
    ("trailer", "挂车", "10_Trailer.h"),
]
VEHICLE_CATEGORY_ZH = {
    "US trucks": "美式卡车",
    "EU trucks": "欧式卡车",
    "Russian trucks": "俄式卡车",
    "Russian tanks": "俄式坦克",
    "Tractors": "拖拉机",
    "Excavators": "挖掘机",
    "Dumpers": "自卸车",
    "US motorcycles": "美式摩托车",
    "US cars": "美式汽车",
    "EU cars": "欧式汽车",
    "US SUV & Pickups": "美式SUV/皮卡",
    "EU SUV": "欧式SUV",
    "Asian SUV": "亚洲SUV",
    "US locomotives": "美式机车",
    "Planes": "飞机",
    "Generic Diesels": "通用柴油机",
}

VEHICLE_DESC_REPLACE = {
    "military truck": "军用卡车",
    "firetruck": "消防车",
    "excavator": "挖掘机",
    "wheel loader": "轮式装载机",
    "loader": "装载机",
    "dumper": "自卸车",
    "truck": "卡车",
    "locomotive": "机车",
    "Diesel": "柴油",
    "diesel": "柴油",
    "petrol": "汽油",
    "military": "军用",
    "turbocharged": "涡轮增压",
    "automatic": "自动挡",
    "manual": "手动挡",
    "transmission": "变速箱",
    "engine": "发动机",
    "unknown model": "未知型号",
    "Bad quality": "音质较差",
    "bad quality": "音质较差",
    "open pipes": "直排",
    "Good bass speakers required": "需要低音好的喇叭",
    "good bass speaker required": "需要低音好的喇叭",
    "old version for comparison, don't use it": "旧版本，仅作对比，不建议使用",
    "with torque converter": "带液力变矩器",
}

SOUND_DESC_REPLACE = {
    "sound, playing": "声音（循环播放）",
    "supercharger": "机械增压器",
    "turbo": "涡轮",
    "wastegate": "泄压阀",
    "excavator": "挖掘机",
    "truck": "卡车",
    "locomotive": "机车",
    "idle": "怠速",
    "rev": "高转速",
    "start": "启动",
    "horn": "喇叭",
    "siren": "警笛",
    "brake": "刹车",
    "air brake": "气刹",
}

# --- globalni stav procesu (jednoduche, protoze jde o lokalni nastroj pro jednoho cloveka) ---
_state_lock = threading.Lock()
_current_vehicle_file: "vp.VehicleFile | None" = None

# Program běží jako neviditelný server na pozadí - i po zavření okna
# prohlížeče by jinak visel dál (viditelné jen v Aktivitě/Task Manageru).
# Prohlížeč posílá pravidelný "jsem pořád otevřený" signál (viz
# /api/heartbeat), a pokud dlouho nepřijde žádný požadavek vůbec, program
# se sám tiše ukončí.
_last_activity_time = time.time()
_HEARTBEAT_TIMEOUT_SECONDS = 180  # fork 修复: 原 45s 会被 Edge 后台标签页节流 (定时器降频到 >=60s 一次) 误杀; 放宽到 3 分钟

# fork 诊断: 访问日志 + 前端 JS 错误上报, 写入数据目录 diag.log
_diag_path = APP_DIR / "diag.log"
def _access_log(line: str):
    try:
        with open(_diag_path, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {line}\n")
    except Exception:
        pass
_current_vehicle_entry: "vp.VehicleEntry | None" = None
_current_tab_key = None  # fork: 当前卡片, 供 /api/params 决定是否附带通道校准表
_jobs: dict[str, dict] = {}  # job_id -> {"lines": [...], "status": "running"/"done"/"error", "process": Popen|None}
_job_counter = 0


def _new_job_id() -> str:
    global _job_counter
    _job_counter += 1
    return f"job{_job_counter}"


def _working_paths():
    src_dir = WORKING_PROJECT_DIR / "src"
    return {
        "src_dir": src_dir,
        "general_settings": src_dir / "0_generalSettings.h",
        "vehicle_h": src_dir / "1_Vehicle.h",
        "vehicles_dir": src_dir / "vehicles",
        "sounds_dir": src_dir / "vehicles" / "sounds",
        "platformio_ini": WORKING_PROJECT_DIR / "platformio.ini",
        "dash_board_dir": WORKING_PROJECT_DIR / "dashboard_board",
        "dash_board_ino": WORKING_PROJECT_DIR / "dashboard_board" / "src" / "dashboard_board.ino",
    }


# ---------------------------------------------------------------------------
# fork 新增: 仪表盘副板参数 (dashboard_board/src/dashboard_board.ino)
# 直接行级读写, 修改即落盘 (副板文件独立于主工程的"保存"流程)
# ---------------------------------------------------------------------------
_DASH_BOARD_PARAMS = [
    # (变量名, 类型, zh标签, en标签)
    ("dashRotation", "number", "屏幕旋转方向", "Display rotation"),
    ("dashBootLogo", "logo", "开机画面", "Boot screen"),
    ("dashIpsPanel", "bool", "IPS 屏 (关闭色彩反相, 黑底)", "IPS panel (no color inversion)"),
    ("dashSwapIndicators", "bool", "左右转向图标互换", "Swap L/R indicator icons"),
    ("linkTimeoutMs", "number", "失联判定超时 (毫秒)", "Link timeout (ms)"),
]

_dash_param_re = re.compile(
    r'^(?P<indent>\s*)(?P<type>uint8_t|uint16_t|uint32_t|int8_t|int16_t|int32_t|int|float|boolean|bool)'
    r'\s+(?P<name>\w+)\s*=\s*(?P<value>[^;]+?)\s*;(?P<gap>\s*//\s*(?P<comment>.*))?$'
)


def _dash_board_available() -> bool:
    paths = _working_paths()
    return (paths["dash_board_dir"] / "platformio.ini").exists() and paths["dash_board_ino"].exists()


def _parse_dash_board(lang: str):
    if not _dash_board_available():
        return None
    paths = _working_paths()
    lines = paths["dash_board_ino"].read_text(encoding='utf-8').splitlines()
    entries = []
    for name, kind, label_zh, label_en in _DASH_BOARD_PARAMS:
        for i, line in enumerate(lines):
            m = _dash_param_re.match(line)
            if m and m.group('name') == name:
                value = m.group('value').strip()
                entries.append({
                    "name": name,
                    "kind": "logo_select" if kind == "logo" else ("boolean_value" if value in ("true", "false") else "number_input"),
                    "label": label_zh if lang == "zh" else label_en,
                    "value": value,
                    "comment": (m.group('comment') or "").strip(),
                })
                break
    paired_mac = ""
    dash_h = WORKING_PROJECT_DIR / "src" / "9_Dashboard.h"
    if dash_h.exists():
        m = re.search(r"defaultDashBroadcastAddress\[\]\s*=\s*\{([^}]*)\}",
                      dash_h.read_text(encoding='utf-8', errors='ignore'))
        if m:
            try:
                bytes_ = [int(x.strip(), 16) for x in m.group(1).split(',')]
                if len(bytes_) == 6:
                    paired_mac = ":".join(f"{b:02X}" for b in bytes_)
            except ValueError:
                pass
    # fork: 表盘样式 = dashboard_board/src/dashboard.h 的 FREVIC_DASHBOARD 编译开关
    style = "standard"
    dash_cpp_h = paths["dash_board_dir"] / "src" / "dashboard.h"
    if dash_cpp_h.exists():
        for line in dash_cpp_h.read_text(encoding='utf-8', errors='ignore').splitlines():
            s = line.strip()
            if s.startswith('#define FREVIC_DASHBOARD'):  # 排除 #ifndef/#ifdef 干扰
                style = "frevic"
                break
    entries.append({
        "name": "dashStyle",
        "kind": "style_select",
        "label": ("表盘样式 (两种官方布局)" if lang == "zh" else "Dashboard style (2 official layouts)"),
        "value": style,
        "comment": ("标准=Gamadril 大表盘+中央档位 / Frevic=双圆环+数字盘, 切换后需重烧副板"
                    if lang == "zh" else
                    "Standard = Gamadril layout / Frevic = double-ring digital, re-flash sub-board after change"),
    })
    return {
        "params": entries,
        "bgrEnv": settings.get_dash_bgr_env(),
        "skins": _list_skins(),
        "currentSkin": _current_skin(),
        "pairedMac": paired_mac,
    }


def _set_dash_board_param(name: str, new_value: str) -> bool:
    # fork: 表盘样式切换 = 改写 dashboard.h 的 FREVIC_DASHBOARD 注释状态
    if name == "dashStyle":
        if new_value not in ("standard", "frevic"):
            return False
        paths = _working_paths()
        hdr = paths["dash_board_dir"] / "src" / "dashboard.h"
        if not hdr.exists():
            return False
        lines = hdr.read_text(encoding='utf-8').splitlines()
        done = False
        for i, line in enumerate(lines):
            if 'FREVIC_DASHBOARD' in line and 'Define this' in line:
                if new_value == "frevic":
                    lines[i] = "#define FREVIC_DASHBOARD // Define this, if you awant to use the nice alternative dashboard from Frevic"
                else:
                    lines[i] = "//#define FREVIC_DASHBOARD // Define this, if you awant to use the nice alternative dashboard from Frevic"
                done = True
                break
        if not done:
            return False
        hdr.write_text("\n".join(lines) + "\n", encoding='utf-8')
        return True
    valid = {n for n, _k, _z, _e in _DASH_BOARD_PARAMS}
    if name not in valid:
        return False
    if name in ("dashRotation",):
        if not new_value.isdigit() or not (0 <= int(new_value) <= 3):
            return False
    elif name in ("linkTimeoutMs",):
        if not new_value.isdigit() or not (300 <= int(new_value) <= 60000):
            return False
    elif name in ("dashIpsPanel", "dashSwapIndicators"):
        if new_value not in ("true", "false"):
            return False
    elif name == "dashBootLogo":
        if not new_value.isdigit() or not (0 <= int(new_value) <= 5):
            return False
    else:
        return False
    paths = _working_paths()
    if not paths["dash_board_ino"].exists():
        return False
    lines = paths["dash_board_ino"].read_text(encoding='utf-8').splitlines()
    for i, line in enumerate(lines):
        m = _dash_param_re.match(line)
        if m and m.group('name') == name:
            comment_suffix = m.group('gap') if m.group('gap') else ""
            lines[i] = f"{m.group('indent')}{m.group('type')} {name} = {new_value};{comment_suffix}"
            paths["dash_board_ino"].write_text("\n".join(lines) + "\n", encoding='utf-8')
            return True
    return False


def _get_translator() -> Translator:
    lang = settings.get_language() or "zh"
    return Translator(lang)


_LIGHT_PIN_MAP = [
    ("前灯（近光）", "HEADLIGHT_PIN", {"general": 22, "wemos": 3}),
    ("驾驶室灯", "CABLIGHT_PIN", {"general": None, "wemos": 22}),
    ("尾灯/刹车灯（合并）", "TAILLIGHT_PIN", {"general": 15, "wemos": 15}),
    ("左转向灯", "INDICATOR_LEFT_PIN", {"general": 2, "wemos": 2}),
    ("右转向灯", "INDICATOR_RIGHT_PIN", {"general": 4, "wemos": 4}),
    ("雾灯", "FOGLIGHT_PIN", {"general": 16, "wemos": 16}),
    ("倒车灯", "REVERSING_LIGHT_PIN", {"general": 17, "wemos": 17}),
    ("车顶灯/远光灯（仅 SEPARATE_FULL_BEAM）", "ROOFLIGHT_PIN", {"general": 5, "wemos": 5}),
    ("侧标灯", "SIDELIGHT_PIN", {"general": 18, "wemos": 18}),
    ("蓝色警示灯 1", "BEACON_LIGHT1_PIN", {"general": 21, "wemos": 21}),
    ("蓝色警示灯 2", "BEACON_LIGHT2_PIN", {"general": 19, "wemos": 19}),
    ("高位刹车灯", "BRAKELIGHT_PIN", {"general": 32, "wemos": 32}),
]


def _build_light_pin_map(board_is_wemos: bool) -> list[dict]:
    board_key = "wemos" if board_is_wemos else "general"
    entries = []
    for label, define_name, pins in _LIGHT_PIN_MAP:
        pin = pins[board_key]
        entries.append({
            "function": label,
            "pin": f"GPIO {pin}" if pin is not None else None,
            "defineName": define_name,
            "unused": pin is None,
        })
    return entries


def _serialize_params(vf: vp.VehicleFile, lang: str) -> dict:
    categories: list[dict] = []
    current_category_name = None
    current_category_raw = None
    current_category_params: list = []

    # Pokud tenhle soubor má na začátku "výběr profilu" (Remote/Servos/
    # Shaker), zjistíme, který profil je právě aktivní - vše, co patří
    # jinému profilu (viz .profile_owner nastavené parserem), se do
    # výstupu vůbec nezahrne, aby uživatel viděl jen to, co se ho týká.
    active_profile_name = None
    for param in vf.params:
        if param.kind == "flag_choice":
            active = param.active_option
            if active:
                active_profile_name = active.name
            break

    def flush():
        if current_category_name is not None and current_category_params:
            member_tiers = [p["tier"] for p in current_category_params]
            category_tier = param_tiers.get_category_tier(current_category_raw, member_tiers)
            display_name = current_category_name or get_texts(lang).get(
                "default_category_label", "设置"
            )
            categories.append({
                "name": display_name,
                "categoryKey": current_category_raw,
                "params": current_category_params,
                "tier": category_tier,
                "note": param_tiers.get_note("category", current_category_raw),
                "autoExpand": not current_category_name,
            })

    for idx, param in enumerate(vf.params):
        owner = getattr(param, "profile_owner", None)
        if owner is not None and owner != active_profile_name:
            continue

        cat_name = translate_category(param.category, lang)
        if cat_name != current_category_name:
            flush()
            current_category_name = cat_name
            current_category_raw = param.category
            current_category_params = []

        if param.kind == "flag":
            current_category_params.append({
                "index": idx,
                "kind": "flag",
                "name": param.name,
                "label": get_param_label(param.name, lang, param.name),
                "explanation": translate_param_explanation(param.name, param.comment, lang),
                "active": param.active,
                "tier": param_tiers.get_param_tier(param.name, "flag"),
                "tierKey": param.name,
                "note": param_tiers.get_note("param", param.name),
            })
        elif param.kind == "number":
            value = param.value.strip()
            if value in ("true", "false"):
                render_kind = "boolean_value"
            elif "percentage" in param.name.lower():
                render_kind = "percentage_slider"
            else:
                render_kind = "number_input"
            current_category_params.append({
                "index": idx,
                "kind": render_kind,
                "name": param.name,
                "label": get_param_label(param.name, lang, param.name),
                "explanation": translate_param_explanation(param.name, param.comment, lang),
                "value": value,
                "tier": param_tiers.get_param_tier(param.name, render_kind),
                "tierKey": param.name,
                "note": param_tiers.get_note("param", param.name),
            })
        elif param.kind == "flag_choice":
            texts = get_texts(lang)
            current_category_params.append({
                "index": idx,
                "kind": "flag_choice",
                "label": texts.get("param_type_choice", "请选择"),
                "options": [
                    {"name": o.name, "description": get_option_label(o.name, lang, o.description), "active": o.active}
                    for o in param.options
                ],
                "tier": param_tiers.get_param_tier(param.category, "flag_choice"),
                "tierKey": param.category,
                "note": param_tiers.get_note("param", param.category),
            })
        elif param.kind == "sound_choice":
            texts = get_texts(lang)

            def zh_sound_desc(desc: str) -> str:
                if lang != "zh" or not desc:
                    return desc
                repl = {
                    "sound, playing": "声音（循环播放）",
                    "supercharger": "机械增压器",
                    "turbo": "涡轮",
                    "wastegate": "泄压阀",
                    "excavator": "挖掘机",
                    "truck": "卡车",
                    "locomotive": "机车",
                    "idle": "怠速",
                    "rev": "高转速",
                    "start": "启动",
                    "horn": "喇叭",
                    "siren": "警笛",
                    "air brake": "气刹",
                    "brake": "刹车",
                }
                out = desc
                for en, cn in repl.items():
                    out = out.replace(en, cn)
                return out

            current_category_params.append({
                "index": idx,
                "kind": "sound_choice",
                "label": texts.get("param_type_sound_choice", "声音"),
                "options": [
                    {
                        "filename": o.filename,
                        "description": zh_sound_desc(o.description),
                        "active": o.active,
                    }
                    for o in param.options
                ],
                "tier": param_tiers.get_param_tier(param.category, "sound_choice"),
                "tierKey": param.category,
                "note": param_tiers.get_note("param", param.category),
            })
        elif param.kind == "array":
            current_category_params.append({
                "index": idx,
                "kind": "array",
                "name": param.name,
                "label": get_param_label(param.name, lang, param.name),
                "explanation": translate_param_explanation(param.name, param.comment, lang),
                "value": param.items_raw,
                "tier": param_tiers.get_param_tier(param.name, "array"),
                "tierKey": param.name,
                "note": param_tiers.get_note("param", param.name),
            })
        elif param.kind == "string":
            current_category_params.append({
                "index": idx,
                "kind": "string",
                "name": param.name,
                "label": get_param_label(param.name, lang, param.name),
                "explanation": translate_param_explanation(param.name, param.comment, lang),
                "value": param.value,
                "tier": param_tiers.get_param_tier(param.name, "string"),
                "tierKey": param.name,
                "note": param_tiers.get_note("param", param.name),
            })

    flush()
    return {
        "vehicleName": vf.vehicle_name,
        "categories": categories,
        "channelMap": _build_channel_map(vf, active_profile_name, lang),
    }


# Pořadí a názvy kanálových přiřazení, která se hledají pro vizuální
# tabulku "kanál -> funkce" (viz 2_Remote.h). Vždy viditelné nezávisle
# na zvolené úrovni (začátečník/pokročilý/expert).
_CHANNEL_FUNCTION_NAMES = [
    "STEERING", "GEARBOX", "THROTTLE", "HORN", "POT2", "MODE1", "MODE2",
    "MOMENTARY1", "HAZARDS", "INDICATOR_LEFT", "INDICATOR_RIGHT",
    "FUNCTION_L", "FUNCTION_R", "CH_14", "CH_15", "CH_16",
]


def _build_channel_map(vf: vp.VehicleFile, active_profile_name, lang: str) -> list[dict]:
    entries = []
    for param in vf.params:
        if param.kind != "number" or param.name not in _CHANNEL_FUNCTION_NAMES:
            continue
        owner = getattr(param, "profile_owner", None)
        if active_profile_name is not None and owner != active_profile_name:
            continue
        value = param.value.strip()
        function_label = get_param_label(param.name, lang, param.name)
        entries.append({
            "channel": value,  # číslo kanálu z přijímače, nebo "NONE" pokud nevyužito
            "function": function_label,
            "unused": value.upper() == "NONE",
        })

    def sort_key(e):
        try:
            return (0, int(e["channel"]))
        except ValueError:
            return (1, 0)

    entries.sort(key=sort_key)
    return entries


# fork 新增: 通道校准表 - 把当前遥控器 profile 里的 channelReversed[] /
# channelAutoZero[] 数组元素与通道功能定义合并成"每通道一行"的直观表格.
# 返回行列表: {ch, chNum, function, functionDefine, reversed, autoZero,
#              reversedIndex, autoZeroIndex}
# reversedIndex / autoZeroIndex 是 vf.params 里的下标, 前端直接 POST /api/param 修改.
def _build_channel_calibration(vf: vp.VehicleFile, active_profile_name, lang: str) -> list[dict]:
    by_name = {}
    for idx, param in enumerate(vf.params):
        if param.kind != "number":
            continue
        owner = getattr(param, "profile_owner", None)
        if active_profile_name is not None and owner != active_profile_name:
            continue
        name = param.name
        m = re.match(r"^(channelReversed|channelAutoZero)\[(CH\d+)\]$", name)
        if m:
            arr, ch = m.group(1), m.group(2)
            row = by_name.setdefault(ch, {"ch": ch, "reversed": None, "autoZero": None})
            key = "reversed" if arr == "channelReversed" else "autoZero"
            row[key] = param.value.strip() == "true"
            row[arr + "Index"] = idx
        elif name in _CHANNEL_FUNCTION_NAMES:
            ch_num = param.value.strip()
            try:
                ch = f"CH{int(ch_num)}"
            except ValueError:
                continue  # NONE 等非数字值: 该功能未分配通道
            row = by_name.setdefault(ch, {"ch": ch, "reversed": None, "autoZero": None})
            row["function"] = get_param_label(name, lang, name)
            row["functionDefine"] = name
            row["channel"] = ch_num

    def ch_key(ch: str) -> int:
        try:
            return int(ch[2:])
        except ValueError:
            return 999

    rows = []
    for ch in sorted(by_name.keys(), key=ch_key):
        r = by_name[ch]
        r.setdefault("function", "")
        r.setdefault("functionDefine", "")
        rows.append(r)
    return rows



def _ensure_working_copy_prepared():
    """Připraví working_project (kopie + připnutí verze platformy), pokud ještě neexistuje pro tento běh."""
    if WORKING_PROJECT_DIR.exists() and (WORKING_PROJECT_DIR / "platformio.ini").exists():
        return
    if WORKING_PROJECT_DIR.exists():
        _rmtree_force(WORKING_PROJECT_DIR)
    shutil.copytree(VENDOR_SNAPSHOT_DIR, WORKING_PROJECT_DIR)
    paths = _working_paths()
    if paths["platformio_ini"].exists():
        # fork: 自动选版 - 首选 6.0.1, 本机未缓存则用已缓存最高版本 (离线可编译)
        platformio_ini.pin_compatible_platform_version(paths["platformio_ini"])


def _run_job_upload(job_id: str, target: str = "main") -> None:
    job = _jobs[job_id]
    job["lines"].append(
        "正在启动固件上传（仪表盘副板）..." if target == "dash" else "正在启动固件上传（主车板）..."
    )
    try:
        _ensure_working_copy_prepared()
    except Exception as e:
        job["status"] = "error"
        job["lines"].append(f"准备工作副本失败: {e}")
        return
    if target == "dash":
        # fork 新增: 副板工程目录 (仓库内 dashboard_board/)
        project_dir = WORKING_PROJECT_DIR / "dashboard_board"
        if not (project_dir / "platformio.ini").exists():
            job["status"] = "error"
            job["lines"].append(
                "未找到 dashboard_board 工程目录。请确认源码仓库设置为包含无线仪表盘功能的分支"
                "（如 l124251/Rc_Engine_Sound_ESP32 的 feature/wireless-dashboard），并在通用页检查更新。"
            )
            return
    else:
        project_dir = WORKING_PROJECT_DIR
    pio_args = ["run", "--target", "upload"]
    if target == "dash":
        # fork: 必须显式指定环境, 否则 pio run 会编译全部环境且后烧的覆盖先烧的
        env = "esp32dev_rgb" if settings.get_dash_bgr_env() == "rgb" else "esp32dev"
        pio_args = ["run", "-e", env, "--target", "upload"]
    pio_runner.ensure_known_dependencies()
    try:
        result = pio_runner.run_pio_with_auto_dependency_fix(
            pio_args, cwd=str(project_dir)
        )
        for line in (result.stdout or "").splitlines():
            job["lines"].append(line)
        if result.returncode == 0:
            job["status"] = "done"
            job["lines"].append("--- 固件上传成功 ---")
        else:
            job["status"] = "error"
            job["lines"].append("--- 固件上传失败 ---")
            for line in (result.stderr or "").splitlines():
                job["lines"].append(line)
    except Exception as e:
        job["status"] = "error"
        job["lines"].append(f"意外错误: {e}")


def _run_job_monitor(job_id: str) -> None:
    import subprocess

    job = _jobs[job_id]
    job["lines"].append("正在连接开发板...")
    try:
        process = subprocess.Popen(
            [*pio_runner.get_pio_command(), "device", "monitor"],
            cwd=str(WORKING_PROJECT_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        job["process"] = process
        for line in process.stdout:
            job["lines"].append(line.rstrip("\n"))
            if job.get("stop_requested"):
                break
        job["status"] = "done"
    except FileNotFoundError:
        job["status"] = "error"
        job["lines"].append("无法启动 'pio' - 是否已安装 PlatformIO？")
    except Exception as e:
        job["status"] = "error"
        job["lines"].append(f"意外错误: {e}")


def _serialize_curves_card() -> dict:
    """齿比与曲线卡片: curves.h 数组 (分支感知) + 9_Dashboard.h manualGearRatios."""
    flags = cvp.collect_flags(WORKING_PROJECT_DIR)
    curves_path = WORKING_PROJECT_DIR / "src" / "src" / "curves.h"
    if not curves_path.exists():
        return {"error": "curves.h 未找到 (工作副本未就绪?)"}
    arrays = cvp.parse_curves_file(curves_path, flags)
    mg = cvp.parse_dashboard_gears(WORKING_PROJECT_DIR / "src" / "9_Dashboard.h")
    if mg:
        arrays.append(mg)
    lang = settings.get_language() or "zh"
    groups = []
    for a in arrays:
        label = get_param_label(a["name"], lang, a["name"])
        if a["kind"] == "gear":
            groups.append({
                "id": f"{a['file']}:{a['lineIndex']}:{a['name']}",
                "kind": "gear",
                "name": a["name"],
                "label": label,
                "values": a["values"],
                "comment": a.get("comment", ""),
                "context": a.get("context", ""),
                "active": a["active"],
                "usedWhen": a.get("usedWhen"),
                "flagOn": a.get("flagOn"),
            })
        else:
            groups.append({
                "id": f"{a['file']}:{a['lineIndex']}:{a['name']}",
                "kind": "curve",
                "name": a["name"],
                "label": label,
                "pairs": a["pairs"],
                "context": a.get("context", ""),
                "active": a["active"],
                "usedWhen": a.get("usedWhen"),
                "flagOn": a.get("flagOn"),
            })
    return {"groups": groups, "flags": {k: v for k, v in flags.items() if k != "NumberOfAutomaticGears"},
            "numGears": flags.get("NumberOfAutomaticGears")}


def _find_curve_group(spec_id: str):
    """按卡片 id (file:lineIndex:name) 在当前文件状态中重新定位数组."""
    flags = cvp.collect_flags(WORKING_PROJECT_DIR)
    curves_path = WORKING_PROJECT_DIR / "src" / "src" / "curves.h"
    arrays = cvp.parse_curves_file(curves_path, flags) if curves_path.exists() else []
    mg = cvp.parse_dashboard_gears(WORKING_PROJECT_DIR / "src" / "9_Dashboard.h")
    if mg:
        arrays.append(mg)
    for a in arrays:
        if f"{a['file']}:{a['lineIndex']}:{a['name']}" == spec_id:
            return a
    return None


def _rmtree_force(path: Path) -> None:
    """删除目录树, 自动处理 git 对象库的只读文件 (Windows)."""
    import stat as _stat

    def _onerr(func, pth, exc):
        try:
            os.chmod(pth, _stat.S_IWRITE | _stat.S_IREAD)
            func(pth)
        except Exception:
            raise exc

    shutil.rmtree(path, onerror=_onerr)


_ESC_PWM_RE = re.compile(r"escPulseWidth:\s+(\d+)")


def _esc_capture_feed_line(job: dict, line: str) -> None:
    """从一行 ESC_DEBUG 输出提取 escPulseWidth 并做平台(plateau)检测.

    平台 = 脉宽在 ±30us 内连续保持 >=4 个样本 (约 1.2s). 新平台开始时结算
    上一个平台; 只保留前进半区 (>1510us) 的平台, 去重相邻近似值.
    """
    m = _ESC_PWM_RE.search(line)
    if not m:
        return
    pwm = int(m.group(1))
    now = time.time()
    job["live"] = {"pwm": pwm, "t": now}
    cur = job.get("cur")
    if cur is not None and abs(pwm - cur["sum"] / cur["n"]) <= 30 and (now - cur["t0"]) < 5:
        cur["sum"] += pwm
        cur["n"] += 1
        cur["t0"] = now
        return
    # 结算旧平台, 开新平台
    if cur is not None and cur["n"] >= 4:
        avg = round(cur["sum"] / cur["n"])
        if 1510 < avg <= 2000:
            pls = job["plateaus"]
            if not pls or abs(pls[-1]["pwm"] - avg) > 30:
                pls.append({"pwm": avg, "n": cur["n"]})
    job["cur"] = {"sum": pwm, "n": 1, "t0": now}


def _run_job_esc_capture(job_id: str, port: Optional[str]) -> None:
    job = _jobs[job_id]
    job["plateaus"] = []
    job["live"] = None
    job["cur"] = None
    if not port:
        try:
            import serial.tools.list_ports
            ports = [pp.device for pp in serial.tools.list_ports.comports()]
        except Exception:
            ports = []
        if len(ports) == 1:
            port = ports[0]
            job["lines"].append(f"未填端口, 自动使用唯一串口: {port}")
        else:
            job["status"] = "error"
            job["lines"].append("请指定主板串口号 (检测到: " + (", ".join(ports) or "无") + ")")
            return
    job["lines"].append(f"正在采集 {port} 的 ESC_DEBUG 输出 (需主板已烧调试固件)...")
    try:
        ser = _open_serial(port)
        job["process"] = ser
        deadline = time.time() + 600  # 上限 10 分钟, 可提前点停止
        pending = b""
        while time.time() < deadline and not job.get("stop_requested"):
            pending += ser.read(4096)
            while b"\n" in pending:
                raw, pending = pending.split(b"\n", 1)
                _esc_capture_feed_line(job, raw.decode("utf-8", errors="ignore"))
        # 结束时结算最后一个平台
        cur = job.get("cur")
        if cur is not None and cur["n"] >= 4:
            avg = round(cur["sum"] / cur["n"])
            if 1510 < avg <= 2000:
                pls = job["plateaus"]
                if not pls or abs(pls[-1]["pwm"] - avg) > 30:
                    pls.append({"pwm": avg, "n": cur["n"]})
        try:
            ser.close()
        except Exception:
            pass
        job["status"] = "done"
        job["lines"].append("采集结束。")
    except Exception as e:
        job["status"] = "error"
        job["lines"].append(f"串口错误: {e}")


# ---------------------------------------------------------------------------
# fork 私有功能: 仪表盘皮肤 (含用户自制 logo/配色, 仅存本机, 不进 git 仓库)
# 皮肤目录: ~/ESP32_Sound_Configurator/skins/<名称>/dashboard.{cpp,h} + dashLogos.h
# ---------------------------------------------------------------------------
SKINS_DIR = Path.home() / "ESP32_Sound_Configurator" / "skins"
_SKIN_FILES = ("dashboard.cpp", "dashboard.h", "dashLogos.h")


def _list_skins() -> list[dict]:
    out = []
    if SKINS_DIR.exists():
        for d in sorted(SKINS_DIR.iterdir()):
            if d.is_dir() and any((d / f).exists() for f in _SKIN_FILES):
                n = sum(1 for f in _SKIN_FILES if (d / f).exists())
                out.append({"name": d.name, "files": n})
    out.insert(0, {"name": "默认(上游)", "files": 0})
    return out


def _apply_skin(name: str) -> dict:
    """皮肤文件复制到 working_project 的主板 src/src 与副板 dashboard_board/src."""
    targets = []
    if name in ("", "默认(上游)", "default"):
        # 还原: 从 vendor_snapshot 复制原版
        src_dir = VENDOR_SNAPSHOT_DIR / "src" / "src"
        dsts = [WORKING_PROJECT_DIR / "src" / "src"]
        dash = WORKING_PROJECT_DIR / "dashboard_board" / "src"
        if dash.exists():
            dsts.append(dash)
        for dst in dsts:
            for f in _SKIN_FILES:
                sp = src_dir / f
                if sp.exists():
                    shutil.copy2(sp, dst / f)
            targets.append(str(dst))
        return {"ok": True, "targets": targets, "restored": True}
    skin_dir = SKINS_DIR / name
    if not skin_dir.exists() or not any((skin_dir / f).exists() for f in _SKIN_FILES):
        return {"error": f"皮肤 '{name}' 不存在或文件不全"}
    dsts = [WORKING_PROJECT_DIR / "src" / "src"]
    dash = WORKING_PROJECT_DIR / "dashboard_board" / "src"
    if dash.exists():
        dsts.append(dash)
    for dst in dsts:
        for f in _SKIN_FILES:
            sp = skin_dir / f
            if sp.exists():
                shutil.copy2(sp, dst / f)
        targets.append(str(dst))
    return {"ok": True, "targets": targets}


def _current_skin() -> str:
    """比较 working_project 当前皮肤文件与本机皮肤目录, 返回匹配名."""
    cur = WORKING_PROJECT_DIR / "src" / "src" / "dashLogos.h"
    if not cur.exists():
        return ""
    data = cur.read_bytes()
    if SKINS_DIR.exists():
        for d in SKINS_DIR.iterdir():
            f = d / "dashLogos.h"
            if f.exists() and f.read_bytes() == data:
                return d.name
    return "默认(上游)"


# ---------------------------------------------------------------------------
# fork 私有功能: 副板 MAC 读取 + 写入主板配置
# ---------------------------------------------------------------------------
_MAC_RE = re.compile(r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}")


def _open_serial(port: str):
    """pyserial 直开串口 (pio monitor 需交互终端, 后台服务不可用)."""
    import serial
    return serial.Serial(port, 115200, timeout=0.3)


def _reset_esp32(s) -> None:
    """DTR/RTS 时序复位 ESP32 (esptool 同款), 触发开机打印."""
    try:
        s.dtr = False
        s.rts = True
        time.sleep(0.1)
        s.rts = False
    except Exception:
        pass


def _run_job_mac_read(job_id: str, port: Optional[str]) -> None:
    job = _jobs[job_id]
    job["mac"] = None
    if not port:
        # 未指定端口: 自动扫唯一可用串口
        try:
            import serial.tools.list_ports
            ports = [pp.device for pp in serial.tools.list_ports.comports()]
        except Exception:
            ports = []
        if len(ports) == 1:
            port = ports[0]
            job["lines"].append(f"未填端口, 自动使用唯一串口: {port}")
        elif not ports:
            job["status"] = "error"
            job["lines"].append("系统当前没有任何串口设备 - 请插好副板 USB")
            return
        else:
            job["status"] = "error"
            job["lines"].append("检测到多个串口 " + ", ".join(ports) + " - 请在输入框指定")
            return
    job["lines"].append(f"正在连接 {port} 并复位副板 (读取开机 MAC 打印)...")
    try:
        ser = _open_serial(port)
        job["process"] = ser
        _reset_esp32(ser)
        deadline = time.time() + 20
        buf = b""
        while time.time() < deadline and not job.get("stop_requested"):
            buf += ser.read(4096)
            txt = buf.decode("utf-8", errors="ignore")
            # 只在 "Dashboard board MAC" 上下文附近取, 避免误抓 WiFi 本机 MAC
            m = re.search(r"Dashboard board MAC[\s\S]{0,80}?([0-9A-Fa-f]{2}[:-]:?){5}[0-9A-Fa-f]{2}", txt)
            if not m:
                m2 = _MAC_RE.search(txt)
                if m2 and "fill it into" in txt:
                    job["mac"] = m2.group(0).upper().replace("-", ":")
                    break
            else:
                mm = _MAC_RE.search(txt[m.start():m.start() + 120])
                if mm:
                    job["mac"] = mm.group(0).upper().replace("-", ":")
                    break
        for l in txt.splitlines()[-6:]:
            if l.strip():
                job["lines"].append(l.strip()[:100])
        try:
            ser.close()
        except Exception:
            pass
        job["status"] = "done" if job["mac"] else "error"
        if not job["mac"]:
            job["lines"].append("超时未读到 MAC - 该板可能不是仪表盘副板固件, 或已被烧成其他程序")
    except Exception as e:
        job["status"] = "error"
        job["lines"].append(f"串口错误: {e} (端口被占用? 关闭串口监视器后重试)")


def _write_dash_mac_to_main(mac: str) -> bool:
    path = WORKING_PROJECT_DIR / "src" / "9_Dashboard.h"
    if not path.exists():
        return False
    with open(path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    parts = mac.split(":")
    if len(parts) != 6:
        return False
    arr = ", ".join("0x" + b.upper() for b in parts)
    new_text, n = re.subn(
        r"(uint8_t\s+defaultDashBroadcastAddress\[\]\s*=\s*)\{[^}]*\}",
        lambda mm: mm.group(1) + "{" + arr + "}",
        text)
    if n != 1:
        return False
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(nl.join(new_text.splitlines()) + nl)
    return True


# ---------------------------------------------------------------------------
# fork: 本地快照导入 (ZIP 或已解压目录), 绕开 GitHub 连通性问题
# ---------------------------------------------------------------------------
_IMPORT_REQUIRED = ["src/src.ino", "src/1_Vehicle.h", "platformio.ini"]


def _validate_repo_root(root: Path) -> bool:
    return all((root / rel).exists() for rel in _IMPORT_REQUIRED)


def _find_repo_root(base_dir: Path) -> Optional[Path]:
    """支持 直接仓库目录 / 双层同名目录 (GitHub ZIP 解包形态)."""
    if _validate_repo_root(base_dir):
        return base_dir
    for d in sorted(base_dir.iterdir()):
        if d.is_dir() and _validate_repo_root(d):
            return d
    return None


def import_local_snapshot(path_str: str) -> dict:
    src = Path(path_str.strip().strip('"'))
    if not src.exists():
        return {"error": f"路径不存在: {src}"}
    ensure_directories()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        if src.is_file() and src.suffix.lower() == ".zip":
            zip_path = tmp_dir / "repo.zip"
            shutil.copy2(src, zip_path)
            extract_dir = tmp_dir / "extracted"
            extract_dir.mkdir()
            try:
                with zipfile.ZipFile(zip_path) as zf:
                    zf.extractall(extract_dir)
            except (zipfile.BadZipFile, OSError) as e:
                return {"error": f"ZIP 解析失败: {e}"}
            search_root = extract_dir
        elif src.is_dir():
            search_root = src
        else:
            return {"error": "请提供 .zip 文件或已解压的仓库目录"}
        repo_root = _find_repo_root(search_root)
        if repo_root is None:
            return {"error": "目录中未找到有效固件仓库结构 (需含 src/src.ino, src/1_Vehicle.h, platformio.ini)"}
        version_data = {
            "sha": "local-import",
            "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "source": str(src),
        }
        # 替换快照: 目录导入一律 copytree (绝不移动/污染用户原目录), ZIP 用 move
        if VENDOR_SNAPSHOT_DIR.exists():
            _rmtree_force(VENDOR_SNAPSHOT_DIR)
        if src.is_dir():
            shutil.copytree(repo_root, VENDOR_SNAPSHOT_DIR)
        else:
            (repo_root / "version.json").write_text(
                json.dumps(version_data, indent=2), encoding="utf-8")
            shutil.move(str(repo_root), str(VENDOR_SNAPSHOT_DIR))
        if src.is_dir():
            (VENDOR_SNAPSHOT_DIR / "version.json").write_text(
                json.dumps(version_data, indent=2), encoding="utf-8")
    # 快照变了 -> 强制重建 working_project
    wp = WORKING_PROJECT_DIR
    if wp.exists():
        _rmtree_force(wp)
    note = "快照已更新, 工作副本将按新源码重建 (你已保存的参数需要重新检查)"
    if not (VENDOR_SNAPSHOT_DIR / "dashboard_board").exists():
        note += " | 警告: 该源码不含 dashboard_board 副板工程 (上游 master 无无线仪表盘功能), 副板烧录将不可用"
    return {"ok": True, "imported": str(src), "note": note}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # ztlumeni defaultniho logovani do konzole

    def _send_json(self, data: dict, status: int = 200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, data: bytes, content_type: str):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    # ---------------------------------------------------------------- GET
    def do_GET(self):
        global _last_activity_time
        _last_activity_time = time.time()
        _access_log(f"GET {self.path} UA={self.headers.get('User-Agent','?')[:60]}")
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            return self._serve_static("index.html", "text/html; charset=utf-8")
        if path == "/app.js":
            return self._serve_static("app.js", "application/javascript; charset=utf-8")
        if path == "/style.css":
            return self._serve_static("style.css", "text/css; charset=utf-8")
        if path == "/icon.png":
            return self._serve_static("icon.png", "image/png")

        if path == "/api/bootstrap":
            return self._api_bootstrap()
        if path == "/api/vehicles":
            return self._api_vehicles()
        if path == "/api/board":
            return self._api_get_board()
        if path == "/api/params":
            return self._api_get_params()
        if path == "/api/filter":
            return self._api_get_filter()
        if path == "/api/tabs":
            return self._api_get_tabs()
        if path == "/api/debug/export":
            return self._api_debug_export()
        if path == "/api/heartbeat":
            return self._send_json({"ok": True})
        if path == "/api/diag":
            # fork 诊断: 前端 JS 错误上报
            try:
                q = parse_qs(parsed.query)
                msg = (q.get("msg", ["?"])[0])[:500]
            except Exception:
                msg = "?"
            _access_log(f"JSERR {msg}")
            return self._send_json({"ok": True})
        if path == "/api/web-interface-choice":
            return self._api_get_web_interface_choice()
        if path == "/api/source-repo":
            return self._api_get_source_repo()
        if path.startswith("/api/esc-capture/"):
            job_id = path[len("/api/esc-capture/"):]
            return self._api_esc_capture_status(job_id)
        if path == "/api/skins":
            return self._api_get_skins()
        if path.startswith("/api/mac-read/"):
            job_id = path[len("/api/mac-read/"):]
            job = _jobs.get(job_id)
            if job is None:
                return self._send_json({"error": "job 不存在"}, 404)
            return self._send_json({"status": job["status"], "mac": job.get("mac"),
                                    "lines": job["lines"][-5:]})
        if path == "/api/curves":
            _ensure_working_copy_prepared()
            return self._send_json(_serialize_curves_card())
        if path.startswith("/api/sound/"):
            return self._api_sound(path[len("/api/sound/"):])
        if path.startswith("/api/job/"):
            job_id = path[len("/api/job/"):]
            since = int(query.get("since", ["0"])[0])
            return self._api_job_poll(job_id, since)

        self._send_json({"error": "not found"}, 404)

    def _serve_static(self, filename: str, content_type: str):
        file_path = WEB_DIR / filename
        if not file_path.exists():
            self._send_json({"error": f"missing static file {filename}"}, 404)
            return
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        # Bez tohohle si prohlížeč občas nechá starou verzi HTML/JS v
        # keši, i když se soubory na disku mezitím změnily (např. po
        # aktualizaci programu) - pak si nový JS a starý HTML "nerozumí".
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.end_headers()
        self.wfile.write(data)

    # --------------------------------------------------------------- POST
    def do_POST(self):
        global _last_activity_time
        _last_activity_time = time.time()
        _access_log(f"POST {urlparse(self.path).path}")
        path = urlparse(self.path).path
        try:
            body = self._read_json_body()
        except (json.JSONDecodeError, ValueError):
            return self._send_json({"error": "invalid JSON body"}, 400)

        routes = {
            "/api/language": self._api_set_language,
            "/api/check-update": self._api_check_update,
            "/api/download-update": self._api_download_update,
            "/api/board": self._api_set_board,
            "/api/select-vehicle": self._api_select_vehicle,
            "/api/select-settings-file": self._api_select_settings_file,
            "/api/param": self._api_set_param,
            "/api/save": self._api_save,
            "/api/filter": self._api_set_filter,
            "/api/debug/set-tier": self._api_debug_set_tier,
            "/api/debug/set-category-tier": self._api_debug_set_category_tier,
            "/api/debug/set-tab-tier": self._api_debug_set_tab_tier,
            "/api/debug/set-note": self._api_debug_set_note,
            "/api/web-interface-choice": self._api_set_web_interface_choice,
            "/api/source-repo": self._api_set_source_repo,
            "/api/dash-param": self._api_set_dash_param,
            "/api/dash-env": self._api_set_dash_env,
            "/api/curve-param": self._api_set_curve_param,
            "/api/enable-flag": self._api_set_flag,
            "/api/skin/apply": self._api_apply_skin,
            "/api/mac-read/start": self._api_mac_read_start,
            "/api/mac-write": self._api_mac_write,
            "/api/import-snapshot": self._api_import_snapshot,
            "/api/esc-capture/start": self._api_esc_capture_start,
            "/api/esc-capture/stop": self._api_esc_capture_stop,
            "/api/shutdown": self._api_shutdown,
            "/api/debug/clear": self._api_debug_clear,
            "/api/upload": self._api_start_upload,
            "/api/monitor/start": self._api_start_monitor,
            "/api/monitor/stop": self._api_stop_monitor,
        }
        handler = routes.get(path)
        if handler is None:
            return self._send_json({"error": "not found"}, 404)
        handler(body)

    # ------------------------------------------------------------ handlery

    def _api_bootstrap(self):
        lang = settings.get_language()
        self._send_json({
            "language": lang,
            "hasLocalCopy": updater.has_local_copy(),
        })

    def _api_set_language(self, body):
        lang = body.get("lang")
        if lang not in ("cs", "en", "de", "zh"):
            return self._send_json({"error": "unsupported language"}, 400)
        settings.set_language(lang)
        self._send_json({"ok": True})

    def _api_check_update(self, body):
        remote_info = updater.check_internet_and_get_latest_commit()
        if remote_info is None:
            if updater.has_local_copy():
                return self._send_json({"status": "no_internet_using_local"})
            return self._send_json({"status": "no_internet_no_local"})
        if not updater.has_local_copy():
            return self._send_json({"status": "first_download_needed", "remoteDate": remote_info.date})
        if updater.is_up_to_date(remote_info):
            return self._send_json({"status": "up_to_date"})
        local = updater.load_local_version() or {}
        self._send_json({
            "status": "update_available",
            "remoteDate": remote_info.date,
            "localDate": local.get("date", "?"),
        })

    def _api_download_update(self, body):
        remote_info = updater.check_internet_and_get_latest_commit()
        if remote_info is None:
            return self._send_json({"ok": False, "error": "no internet"}, 400)
        try:
            updater.download_and_replace_snapshot(remote_info)
        except Exception as e:
            return self._send_json({"ok": False, "error": str(e)}, 500)
        self._send_json({"ok": True})

    def _api_get_filter(self):
        self._send_json({"mode": settings.get_level_mode()})

    def _api_set_filter(self, body):
        mode = body.get("mode")
        if mode not in ("green", "yellow", "red"):
            return self._send_json({"error": "neplatny rezim"}, 400)
        settings.set_level_mode(mode)
        self._send_json({"ok": True})

    def _api_debug_set_tier(self, body):
        name = body.get("name")
        tier = body.get("tier")
        if name is None or tier not in ("red", "yellow", "green", "default"):
            return self._send_json({"error": "neplatny pozadavek"}, 400)
        param_tiers.set_debug_override(name, tier)
        self._send_json({"ok": True})

    def _api_debug_set_category_tier(self, body):
        key = body.get("key")
        tier = body.get("tier")
        if key is None or tier not in ("red", "yellow", "green", "default"):
            return self._send_json({"error": "neplatny pozadavek"}, 400)
        param_tiers.set_category_tier_override(key, tier)
        self._send_json({"ok": True})

    def _api_debug_set_tab_tier(self, body):
        key = body.get("key")
        tier = body.get("tier")
        if key is None or tier not in ("red", "yellow", "green", "default"):
            return self._send_json({"error": "neplatny pozadavek"}, 400)
        param_tiers.set_tab_tier_override(key, tier)
        self._send_json({"ok": True})

    def _api_debug_set_note(self, body):
        scope = body.get("scope")
        key = body.get("key")
        note = body.get("note", "")
        if key is None or scope not in ("param", "category", "tab"):
            return self._send_json({"error": "neplatny pozadavek"}, 400)
        if scope == "param":
            param_tiers.set_param_note(key, note)
        elif scope == "category":
            param_tiers.set_category_note(key, note)
        else:
            param_tiers.set_tab_note(key, note)
        self._send_json({"ok": True})

    def _api_get_web_interface_choice(self):
        self._send_json({"choice": settings.get_web_interface_choice()})

    def _api_set_web_interface_choice(self, body):
        choice = body.get("choice")
        if choice not in ("original", "new"):
            return self._send_json({"error": "neplatna volba"}, 400)
        settings.set_web_interface_choice(choice)
        self._send_json({"ok": True})

    def _api_debug_clear(self, body):
        param_tiers.clear_debug_overrides()
        self._send_json({"ok": True})

    def _api_debug_export(self):
        overrides = param_tiers.export_overrides()
        body = json.dumps(overrides, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Disposition", "attachment; filename=tier_overrides.json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _api_shutdown(self, body):
        self._send_json({"ok": True})

        def _do_shutdown():
            time.sleep(0.3)  # dej strihanci cas odeslat odpoved prohlizeci
            self.server.shutdown()

        threading.Thread(target=_do_shutdown, daemon=True).start()

    def _api_vehicles(self):
        ensure_directories()
        if not updater.has_local_copy():
            return self._send_json({"error": "no local copy yet"}, 400)

        lang = settings.get_language() or "zh"
        source_vehicle_h = VENDOR_SNAPSHOT_DIR / "src" / "1_Vehicle.h"
        entries = vp.parse_vehicle_list(source_vehicle_h)

        def zh_text(text: str) -> str:
            if lang != "zh" or not text:
                return text
            out = text
            for en, cn in VEHICLE_DESC_REPLACE.items():
                out = out.replace(en, cn)
            return out

        vehicles = []
        for i, e in enumerate(entries):
            name = e.description or e.filename[:-2]
            category = e.category
            if lang == "zh":
                name = zh_text(name)
                category = VEHICLE_CATEGORY_ZH.get(category, category)
            vehicles.append({
                "index": i,
                "filename": e.filename,
                "name": name,
                "category": category,
                "active": e.active,
            })

        self._send_json({"vehicles": vehicles})

    def _api_esc_capture_start(self, body):
        _ensure_working_copy_prepared()
        port = (body.get("port") or "").strip() or None  # 空 -> 自动检测唯一串口
        if port and not re.fullmatch(r"COM\d+|/dev/[\w./-]+", port):
            return self._send_json({"error": "端口名不合法"}, 400)
        job_id = _new_job_id()
        _jobs[job_id] = {"lines": [], "status": "running", "process": None,
                         "plateaus": [], "live": None, "cur": None}
        thread = threading.Thread(target=_run_job_esc_capture, args=(job_id, port), daemon=True)
        thread.start()
        self._send_json({"jobId": job_id})

    def _api_esc_capture_status(self, job_id: str):
        job = _jobs.get(job_id)
        if job is None:
            return self._send_json({"error": "job 不存在"}, 404)
        self._send_json({
            "status": job["status"],
            "live": job.get("live"),
            "plateaus": job.get("plateaus", []),
            "lines": job["lines"][-3:],
        })

    def _api_esc_capture_stop(self, body):
        job = _jobs.get(body.get("jobId"))
        if job is None:
            return self._send_json({"error": "job 不存在"}, 404)
        job["stop_requested"] = True
        handle = job.get("process")
        if handle is not None:
            try:
                handle.close()
            except Exception:
                try:
                    handle.terminate()
                except Exception:
                    pass
        self._send_json({"ok": True})

    def _api_set_flag(self, body):
        # fork: 打开/关闭指定设置文件里的 #define 开关 (如 QUICRUN_FUSION)
        fname = body.get("file")
        name = body.get("name")
        enabled = bool(body.get("enabled"))
        allowed_files = {"3_ESC.h", "4_Transmission.h", "2_Remote.h", "0_generalSettings.h",
                         "6_Lights.h", "8_Sound.h", "9_Dashboard.h", "10_Trailer.h"}
        if fname not in allowed_files or not name or not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            return self._send_json({"error": "参数不合法"}, 400)
        _ensure_working_copy_prepared()
        path = WORKING_PROJECT_DIR / "src" / fname
        if not path.exists():
            return self._send_json({"error": f"{fname} 不存在"}, 404)
        with open(path, 'r', encoding='utf-8', newline='') as fh:
            text = fh.read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.splitlines()
        pat = re.compile(rf'^(\s*)(//\s*)?(#define\s+{name}\b.*?)(\s*)$')
        hit = False
        for i, line in enumerate(lines):
            m = pat.match(line)
            if m:
                indent, commented, define_part = m.group(1), m.group(2), m.group(3)
                if enabled:
                    lines[i] = f"{indent}{define_part}" if commented else line
                else:
                    lines[i] = f"{indent}// {define_part}" if not commented else line
                hit = True
                break
        if not hit:
            return self._send_json({"error": f"未找到 #define {name}"}, 404)
        with open(path, 'w', encoding='utf-8', newline='') as fh:
            fh.write(nl.join(lines) + nl)
        self._send_json({"ok": True, "saved": True})

    def _api_get_skins(self):
        self._send_json({"skins": _list_skins(), "current": _current_skin()})

    def _api_apply_skin(self, body):
        _ensure_working_copy_prepared()
        res = _apply_skin(body.get("name", ""))
        if res.get("ok"):
            self._send_json(res)
        else:
            self._send_json(res, 400)

    def _api_mac_read_start(self, body):
        _ensure_working_copy_prepared()
        port = (body.get("port") or "").strip() or None
        if port and not re.fullmatch(r"COM\d+|/dev/[\w./-]+", port):
            return self._send_json({"error": "端口名不合法"}, 400)
        job_id = _new_job_id()
        _jobs[job_id] = {"lines": [], "status": "running", "process": None, "mac": None}
        threading.Thread(target=_run_job_mac_read, args=(job_id, port), daemon=True).start()
        self._send_json({"jobId": job_id})

    def _api_mac_write(self, body):
        mac = (body.get("mac") or "").strip().upper()
        if not re.fullmatch(r"([0-9A-F]{2}:){5}[0-9A-F]{2}", mac):
            return self._send_json({"error": "MAC 格式不合法 (应为 XX:XX:XX:XX:XX:XX)"}, 400)
        _ensure_working_copy_prepared()
        if not _write_dash_mac_to_main(mac):
            return self._send_json({"error": "9_Dashboard.h 未找到配对地址定义 (源码仓库需为 fork 分支)"}, 404)
        self._send_json({"ok": True, "mac": mac,
                         "hint": "已写入工作副本, 请选「主车板」重新烧录后生效"})

    def _api_import_snapshot(self, body):
        path_str = (body.get("path") or "").strip()
        if not path_str:
            return self._send_json({"error": "缺少路径"}, 400)
        try:
            res = import_local_snapshot(path_str)
        except Exception as e:
            return self._send_json({"error": f"导入失败: {e}"}, 500)
        if res.get("ok"):
            self._send_json(res)
        else:
            self._send_json(res, 400)

    def _api_set_curve_param(self, body):
        spec_id = body.get("id")
        if not spec_id:
            return self._send_json({"error": "missing id"}, 400)
        _ensure_working_copy_prepared()
        spec = _find_curve_group(spec_id)
        if spec is None:
            return self._send_json({"error": "数组已被上游代码变动或不存在, 请刷新页面"}, 404)
        if not spec["active"]:
            return self._send_json({"error": "该数组在当前配置分支下不参与编译, 不可编辑"}, 400)
        values = body.get("values")
        if not isinstance(values, list) or not values:
            return self._send_json({"error": "missing values"}, 400)
        with _state_lock:
            ok = cvp.edit_array(WORKING_PROJECT_DIR, spec, values)
        if not ok:
            return self._send_json({"error": "取值不合法或格式已变化"}, 400)
        self._send_json({"ok": True, "saved": True})

    def _api_set_dash_param(self, body):
        name = body.get("name")
        value = str(body.get("value", "")).strip()
        if not name:
            return self._send_json({"error": "missing name"}, 400)
        _ensure_working_copy_prepared()
        if not _dash_board_available():
            return self._send_json({"error": "当前源码仓库不包含 dashboard_board 副板工程，请先在「源码仓库」卡片切换到 fork 分支并检查更新"}, 400)
        if not _set_dash_board_param(name, value):
            return self._send_json({"error": f"参数或取值不合法: {name} = {value}"}, 400)
        self._send_json({"ok": True, "saved": True})

    def _api_set_dash_env(self, body):
        env = body.get("env")
        if env not in ("bgr", "rgb"):
            return self._send_json({"error": "unknown env"}, 400)
        settings.set_dash_bgr_env(env)
        self._send_json({"ok": True, "saved": True})

    def _api_get_tabs(self):
        tabs = [{"key": "vehicle", "label": "车辆"}]
        # fork 新增: 齿比/曲线编辑卡 (curves.h + 9_Dashboard.h)
        tabs.append({"key": "curves", "label": "齿比与曲线"})
        tabs += [{"key": key, "label": label} for key, label, _rel_path in SETTINGS_FILE_TABS]
        tabs.append({"key": "source", "label": "源码仓库"})
        tabs.append({"key": "web", "label": "网页"})
        for tab in tabs:
            tab["tier"] = param_tiers.get_tab_tier(tab["key"])
            tab["note"] = param_tiers.get_note("tab", tab["key"])
        self._send_json({"tabs": tabs})

    def _api_select_settings_file(self, body):
        global _current_vehicle_file, _current_vehicle_entry, _current_tab_key
        key = body.get("key")
        match = next((t for t in SETTINGS_FILE_TABS if t[0] == key), None)
        if match is None:
            return self._send_json({"error": f"未知的配置卡片: '{key}'"}, 400)

        _ensure_working_copy_prepared()
        if key == "curves":
            # fork: 齿比/曲线卡走独立解析 (curves.h 分支感知)
            self._send_json(_serialize_curves_card())
            return
        _, _label, rel_path = match
        file_path = WORKING_PROJECT_DIR / "src" / rel_path
        if not file_path.exists():
            return self._send_json({"error": f"soubor {rel_path} nenalezen"}, 404)

        with _state_lock:
            if key == "remote":
                _current_vehicle_file = vp.parse_remote_file(file_path)
            elif key == "servos":
                _current_vehicle_file = vp.parse_servos_file(file_path)
            elif key == "shaker":
                _current_vehicle_file = vp.parse_shaker_file(file_path)
            else:
                _current_vehicle_file = vp.parse_vehicle_file(file_path)
            _current_vehicle_entry = None
            _current_tab_key = key

        lang = settings.get_language() or "zh"
        response = _serialize_params(_current_vehicle_file, lang)
        if key == "remote":
            # fork 新增: 通道校准表 (方向/自动回零 与通道功能合并展示)
            active_profile = None
            for prm in _current_vehicle_file.params:
                if prm.kind == "flag_choice":
                    act = prm.active_option
                    if act:
                        active_profile = act.name
                    break
            response["channelCalibration"] = _build_channel_calibration(
                _current_vehicle_file, active_profile, lang
            )
        if key == "dashboard":
            # fork: 仪表盘卡片附带副板参数 (仓库支持无线仪表盘时)
            response["dashBoardSettings"] = _parse_dash_board(lang)
            # fork: 无线模式下主板不驱动屏幕 -> SPI_DASHBOARD / FREVIC_DASHBOARD
            # 两个勾选框对主板完全无效 (Frevic 布局实际由副板工程决定, 已在
            # 下方"表盘样式"下拉提供), 隐藏以免重复误导.
            dash_h = WORKING_PROJECT_DIR / "src" / "9_Dashboard.h"
            wireless_on = False
            if dash_h.exists():
                for line in dash_h.read_text(encoding='utf-8', errors='ignore').splitlines():
                    if line.strip().startswith('#define WIRELESS_DASHBOARD'):
                        wireless_on = True
                        break
            if wireless_on:
                drop = {"SPI_DASHBOARD", "FREVIC_DASHBOARD"}
                for cat in response.get("categories", []):
                    cat["params"] = [p for p in cat.get("params", [])
                                     if p.get("name") not in drop]
                response["categories"] = [c for c in response["categories"] if c.get("params")]
        if key == "lights":
            general_settings_path = _working_paths()["general_settings"]
            board_is_wemos = bool(vp.read_board_flag(general_settings_path))
            response["lightPinMap"] = _build_light_pin_map(board_is_wemos)
        self._send_json(response)

    def _api_get_board(self):
        _ensure_working_copy_prepared()
        paths = _working_paths()
        enabled = vp.read_board_flag(paths["general_settings"])
        self._send_json({"enabled": bool(enabled)})

    def _api_set_board(self, body):
        _ensure_working_copy_prepared()
        paths = _working_paths()
        vp.set_board_flag(paths["general_settings"], bool(body.get("enabled")))
        self._send_json({"ok": True})

    def _api_select_vehicle(self, body):
        global _current_vehicle_file, _current_vehicle_entry, _current_tab_key
        filename = body.get("filename")
        if not filename:
            return self._send_json({"error": "missing filename"}, 400)
        _current_tab_key = "vehicle"

        _ensure_working_copy_prepared()
        paths = _working_paths()
        vp.set_active_vehicle(paths["vehicle_h"], filename)

        vehicle_file_path = paths["vehicles_dir"] / filename
        if not vehicle_file_path.exists():
            return self._send_json({"error": f"soubor vozidla {filename} nenalezen"}, 404)

        with _state_lock:
            _current_vehicle_file = vp.parse_vehicle_file(vehicle_file_path)
            _current_vehicle_entry = filename

        lang = settings.get_language() or "zh"
        self._send_json(_serialize_params(_current_vehicle_file, lang))

    def _api_get_params(self):
        if _current_vehicle_file is None:
            return self._send_json({"error": "zadne vozidlo zatim neni vybrane"}, 400)
        lang = settings.get_language() or "zh"
        response = _serialize_params(_current_vehicle_file, lang)
        if _current_tab_key == "dashboard":
            response["dashBoardSettings"] = _parse_dash_board(lang)
        if _current_tab_key == "remote":
            # fork: 与 select-settings-file 保持同样的校准表输出
            active_profile = None
            for prm in _current_vehicle_file.params:
                if prm.kind == "flag_choice":
                    act = prm.active_option
                    if act:
                        active_profile = act.name
                    break
            response["channelCalibration"] = _build_channel_calibration(
                _current_vehicle_file, active_profile, lang
            )
        self._send_json(response)

    def _api_set_param(self, body):
        if _current_vehicle_file is None:
            return self._send_json({"error": "zadne vozidlo zatim neni vybrane"}, 400)
        idx = body.get("index")
        if idx is None or not (0 <= idx < len(_current_vehicle_file.params)):
            return self._send_json({"error": "neplatny index parametru"}, 400)

        param = _current_vehicle_file.params[idx]
        with _state_lock:
            if param.kind == "flag":
                _current_vehicle_file.set_flag_active(param, bool(body.get("active")))
            elif param.kind == "number":
                new_value = str(body.get("value"))
                _current_vehicle_file.set_number_value(param, new_value)
            elif param.kind == "sound_choice":
                _current_vehicle_file.set_sound_choice(param, body.get("filename"))
            elif param.kind == "flag_choice":
                _current_vehicle_file.set_flag_choice(param, body.get("choice"))
            elif param.kind == "array":
                _current_vehicle_file.set_array_value(param, str(body.get("value", "")))
            elif param.kind == "string":
                _current_vehicle_file.set_string_value(param, str(body.get("value", "")))
            else:
                return self._send_json({"error": "neznamy typ parametru"}, 400)

        self._send_json({"ok": True})

    def _api_save(self, body):
        if _current_vehicle_file is None:
            return self._send_json({"error": "zadne vozidlo zatim neni vybrane"}, 400)
        _current_vehicle_file.save()
        self._send_json({"ok": True})

    def _api_sound(self, rest_path: str):
        # rest_path je "<sound_filename>", napr. "IS3TankStart.h"
        filename = rest_path
        if not filename.endswith(".h"):
            return self._send_json({"error": "neplatny nazev souboru"}, 400)
        paths = _working_paths()
        sound_path = sound_convert.find_sound_header(paths["sounds_dir"], filename)
        if sound_path is None:
            # Fallback na vendor_snapshot, kdyby working_project jeste nebyl pripraveny
            sound_path = sound_convert.find_sound_header(
                VENDOR_SNAPSHOT_DIR / "src" / "vehicles" / "sounds", filename
            )
        if sound_path is None:
            return self._send_json({"error": "zvukovy soubor nenalezen"}, 404)
        try:
            wav_bytes = sound_convert.sound_header_to_wav_bytes(sound_path)
        except Exception as e:
            return self._send_json({"error": str(e)}, 500)
        self._send_bytes(wav_bytes, "audio/wav")

    def _api_start_upload(self, body):
        target = body.get("target", "main")
        if target not in ("main", "dash"):
            return self._send_json({"error": "unknown upload target"}, 400)
        job_id = _new_job_id()
        _jobs[job_id] = {"lines": [], "status": "running", "process": None}
        thread = threading.Thread(target=_run_job_upload, args=(job_id, target), daemon=True)
        thread.start()
        self._send_json({"jobId": job_id})

    def _api_get_source_repo(self):
        src = settings.get_source_repo()
        src["hasLocalCopy"] = updater.has_local_copy()
        local = updater.load_local_version() or {}
        src["localSha"] = local.get("sha", "")
        src["localDate"] = local.get("date", "")
        self._send_json(src)

    def _api_set_source_repo(self, body):
        owner = (body.get("owner") or "").strip()
        repo = (body.get("repo") or "").strip()
        branch = (body.get("branch") or "master").strip()
        try:
            settings.set_source_repo(owner, repo, branch)
        except ValueError as e:
            return self._send_json({"error": f"格式不合法: {e}"}, 400)
        # 换源后强制重新校验更新 (旧 snapshot 的 version.json 属于别的仓库)
        self._send_json({"ok": True})

    def _api_start_monitor(self, body):
        job_id = _new_job_id()
        _jobs[job_id] = {"lines": [], "status": "running", "process": None, "stop_requested": False}
        thread = threading.Thread(target=_run_job_monitor, args=(job_id,), daemon=True)
        thread.start()
        self._send_json({"jobId": job_id})

    def _api_stop_monitor(self, body):
        job_id = body.get("jobId")
        job = _jobs.get(job_id)
        if job is None:
            return self._send_json({"error": "job nenalezen"}, 404)
        job["stop_requested"] = True
        process = job.get("process")
        if process is not None:
            try:
                process.terminate()
            except Exception:
                pass
        self._send_json({"ok": True})

    def _api_job_poll(self, job_id: str, since: int):
        job = _jobs.get(job_id)
        if job is None:
            return self._send_json({"error": "job nenalezen"}, 404)
        new_lines = job["lines"][since:]
        self._send_json({
            "status": job["status"],
            "lines": new_lines,
            "total": len(job["lines"]),
        })


def run_server():
    ensure_directories()
    url = f"http://127.0.0.1:{PORT}/"

    try:
        class _Server(ThreadingHTTPServer):
            # fork 关键修复: Windows 下 allow_reuse_address=True 会让多个进程
            # 同时绑定 8743, 浏览器请求被随机分给旧僵尸服务 (旧代码/旧心跳),
            # 造成"重启了但问题依旧". 关闭后重复启动会明确报"已在运行".
            allow_reuse_address = False

        server = _Server(("127.0.0.1", PORT), Handler)
    except OSError as e:
        # fork 修复: 原判定只认 macOS 的 errno 48; Windows 是 10048 且中文
        # 系统报错文本不含 "in use" -> 重复启动时判定失败, 留下一个立刻死掉
        # 的僵尸进程 (还会把浏览器标签开到无服务的地址上, 表现为永远加载)
        already_running = e.errno in (48, 10048) or "10048" in str(e) or "in use" in str(e).lower()
        if already_running:
            # Program uz jednou bezi na pozadi (napr. z minuleho spusteni,
            # kdyz se jen zavrelo okno prohlizece) - misto padu proste
            # otevreme prohlizec na tu uz bezici instanci.
            print(f"程序已在后台运行 - 正在打开浏览器 {url}")
            webbrowser.open(url)
            return
        raise

    def _open_browser_delayed():
        time.sleep(0.6)
        webbrowser.open(url)

    threading.Thread(target=_open_browser_delayed, daemon=True).start()

    def _watch_for_inactivity():
        global _last_activity_time
        # Dá prohlížeči čas se poprvé načíst a začít posílat heartbeat,
        # než začneme počítat neaktivitu.
        _last_activity_time = time.time()
        while True:
            time.sleep(5)
            idle_seconds = time.time() - _last_activity_time
            if idle_seconds > _HEARTBEAT_TIMEOUT_SECONDS:
                print("浏览器长时间无活动 - 程序自动退出。")
                server.shutdown()
                return

    threading.Thread(target=_watch_for_inactivity, daemon=True).start()

    print(f"ESP32 Sound Configurator 图形界面运行于: {url}")
    print("在此窗口按 Ctrl+C 可退出程序。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n正在关闭服务器...")
        server.shutdown()


if __name__ == "__main__":
    run_server()
