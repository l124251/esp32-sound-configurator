"""
fork 新增: 解析/编辑 src/src/curves.h (ESC 线性补偿曲线、油门指数曲线、
变速箱齿比数组) 以及 9_Dashboard.h 的 manualGearRatios.

难点: curves.h 里同名数组按 #if 分支存在多套 (gearRatio 按档位数 3/4/6
各一套, curveLinear 按 HIGH_SLIPPINGPOINT 两套...). 解析时跟踪预处理分支
并用当前工程开关 (车辆 NumberOfAutomaticGears、4_Transmission.h /
3_ESC.h / 2_Remote.h 的 #define) 判定哪一套真正参与编译, 只允许编辑活动套,
非活动套只读展示, 避免用户改到不生效的那份.
"""

import re
from pathlib import Path
from typing import Optional

# 单行 int 数组: int32_t gearRatio[NumberOfAutomaticGears + 1] = {10, 37, ...}; // cmt
_int_array_re = re.compile(
    r'^(\s*)((?:const|volatile)\s+)?(uint8_t|uint16_t|uint32_t|int8_t|int16_t|int32_t|int)\s+'
    r'(\w+)\s*\[([^\]]*)\]\s*=\s*\{([^}]*)\}\s*;\s*(?://\s*(.*))?$'
)

# 多行 float 曲线: float curveQuicrunFusion[][2] = {
_curve_start_re = re.compile(r'^(\s*)float\s+(\w+)\s*\[\s*\]\[2\]\s*=\s*\{\s*$')
_curve_pair_re = re.compile(
    r'^(\s*)\{\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\}\s*(,?)\s*(?://\s*(.*))?$')
_curve_end_re = re.compile(r'^\s*\}\s*;\s*$')
# 最后一个元素与闭合在同一行: "    {1100, 500}};" 或带注释
_curve_last_re = re.compile(
    r'^(\s*)\{\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\}(?P<close>\s*\})?\s*;\s*(?://\s*(.*))?$')

_preproc_re = re.compile(r'^#\s*(if|ifdef|ifndef|elif|else|endif)\b(.*)$')

# 曲线数组本身不在 #if 里, 其"是否生效"取决于别处的开关
_FLAG_FOR_ARRAY = {
    "curveQuicrunFusion": "QUICRUN_FUSION",
    "curveQuicrun16BL30": "QUICRUN_16BL30",
    "curveExponentialThrottle": "EXPONENTIAL_THROTTLE",
}


# ---------------------------------------------------------------------------
# 开关收集
# ---------------------------------------------------------------------------

def collect_flags(work_dir: Path) -> dict:
    """从工作副本读取影响 curves.h 分支/生效性的全部开关."""
    flags: dict = {}
    src = work_dir / "src"

    def read(p: Path) -> str:
        try:
            return p.read_text(encoding='utf-8', errors='ignore')
        except OSError:
            return ""

    for fname, names in [
        ("4_Transmission.h", ["OVERDRIVE", "VIRTUAL_3_SPEED", "VIRTUAL_16_SPEED_SEQUENTIAL",
                              "SEMI_AUTOMATIC", "HIGH_SLIPPINGPOINT", "DOUBLE_CLUTCH",
                              "MODE1_SHIFTING", "TRANSMISSION_NEUTRAL"]),
        ("3_ESC.h", ["QUICRUN_FUSION", "QUICRUN_16BL30", "ESC_DIR", "RZ7886_DRIVER_MODE",
                     "BATTERY_PROTECTION"]),
        ("2_Remote.h", ["EXPONENTIAL_THROTTLE", "EXPONENTIAL_STEERING", "AUTO_TRANS_DEBUG"]),
    ]:
        for m in re.finditer(r'^\s*#define\s+(\w+)', read(src / fname), re.M):
            if m.group(1) in names:
                flags[m.group(1)] = True

    # 当前车辆 -> NumberOfAutomaticGears / automatic / doubleClutch
    m = re.search(r'^\s*#include\s+"(?:\./)?vehicles/([^"]+\.h)"', read(src / "1_Vehicle.h"), re.M)
    if m:
        vtext = read(src / "vehicles" / m.group(1))
        gm = re.search(r'^\s*#define\s+NumberOfAutomaticGears\s+(\d+)', vtext, re.M)
        if gm:
            flags["NumberOfAutomaticGears"] = int(gm.group(1))
        if re.search(r'^\s*automatic\s*=\s*true', vtext, re.M):
            flags["automatic"] = True
    return flags


# ---------------------------------------------------------------------------
# 预处理分支求值
# ---------------------------------------------------------------------------

def _eval_simple(cond: str, flags: dict) -> bool:
    cond = cond.strip()
    m = re.match(r'^defined\s+(\w+)$', cond)
    if m:
        return bool(flags.get(m.group(1)))
    m = re.match(r'^(\w+)\s*==\s*(\d+)$', cond)
    if m:
        return flags.get(m.group(1)) == int(m.group(2))
    m = re.match(r'^(\w+)$', cond)
    if m:
        return bool(flags.get(m.group(1)))
    return False  # 复杂条件: 保守视为不活动


class _Frame:
    __slots__ = ("parent_active", "taken", "active", "label")

    def __init__(self, parent_active: bool, active: bool, taken: bool, label: str):
        self.parent_active = parent_active
        self.active = active
        self.taken = taken
        self.label = label


def _cond_label(directive: str, rest: str) -> str:
    rest = rest.strip()
    if directive == "ifndef":
        return f"无 {rest}"
    if directive == "ifdef":
        return rest
    m = re.match(r'^defined\s+(\w+)', rest)
    if m:
        return m.group(1)
    return rest or "?"


# ---------------------------------------------------------------------------
# curves.h 解析
# ---------------------------------------------------------------------------

def parse_curves_file(curves_path: Path, flags: dict) -> list[dict]:
    lines = curves_path.read_text(encoding='utf-8').splitlines()
    arrays: list[dict] = []
    stack: list[_Frame] = []

    def cur_active() -> bool:
        return all(f.active for f in stack) if stack else True

    def cur_context() -> str:
        return " · ".join(f.label for f in stack if f.label)

    i = 0
    while i < len(lines):
        st = lines[i].strip()

        pm = _preproc_re.match(st)
        if pm:
            directive, rest = pm.group(1), pm.group(2)
            parent = stack[-1].active if stack else True
            if directive == "if":
                act = parent and _eval_simple(rest, flags)
                stack.append(_Frame(parent, act, act, _cond_label("if", rest)))
            elif directive == "ifdef":
                act = parent and bool(flags.get(rest.strip()))
                stack.append(_Frame(parent, act, act, _cond_label("ifdef", rest)))
            elif directive == "ifndef":
                act = parent and not bool(flags.get(rest.strip()))
                stack.append(_Frame(parent, act, act, _cond_label("ifndef", rest)))
            elif directive == "elif":
                if stack:
                    f = stack[-1]
                    act = f.parent_active and not f.taken and _eval_simple(rest, flags)
                    f.active = act
                    f.taken = f.taken or act
                    f.label = _cond_label("elif", rest)
            elif directive == "else":
                if stack:
                    f = stack[-1]
                    act = f.parent_active and not f.taken
                    f.active = act
                    f.taken = f.taken or act
                    f.label = f.label + " 的否则分支" if f.label else "否则"
            elif directive == "endif":
                if stack:
                    stack.pop()
            i += 1
            continue

        m = _int_array_re.match(lines[i])
        if m:
            indent, qual, ctype, name, size, body, comment = m.groups()
            raw_vals = [v.strip() for v in body.split(',') if v.strip()]
            if all(re.fullmatch(r'-?\d+', v) for v in raw_vals):
                req_flag = _FLAG_FOR_ARRAY.get(name)
                arrays.append({
                    "kind": "gear",
                    "name": name,
                    "file": "curves",
                    "lineIndex": i,
                    "values": [int(v) for v in raw_vals],
                    "sizeText": size.strip(),
                    "comment": (comment or "").strip(),
                    "active": cur_active(),
                    "usedWhen": req_flag,
                    "flagOn": bool(flags.get(req_flag)) if req_flag else None,
                    "context": cur_context(),
                })
            i += 1
            continue

        m = _curve_start_re.match(lines[i])
        if m:
            indent, name = m.groups()
            pairs: list[tuple[int, int, int]] = []  # (line, in, out)
            j = i + 1
            closed = False
            while j < len(lines):
                if _curve_end_re.match(lines[j]):
                    closed = True
                    break
                lm = _curve_last_re.match(lines[j])
                if lm:
                    pairs.append((j, float(lm.group(2)), float(lm.group(3))))
                    closed = True
                    break
                em = _curve_pair_re.match(lines[j])
                if em:
                    pairs.append((j, float(em.group(2)), float(em.group(3))))
                j += 1
            if closed and pairs:
                req_flag = _FLAG_FOR_ARRAY.get(name)
                arrays.append({
                    "kind": "curve",
                    "name": name,
                    "file": "curves",
                    "lineIndex": i,
                    "endLine": j,
                    "pairs": [[a, b] for _l, a, b in pairs],
                    "pairLines": [p[0] for p in pairs],
                    "active": cur_active(),
                    "usedWhen": req_flag,
                    "flagOn": bool(flags.get(req_flag)) if req_flag else None,
                    "context": cur_context(),
                })
                i = j + 1
                continue
        i += 1
    return arrays


# ---------------------------------------------------------------------------
# 9_Dashboard.h 的 manualGearRatios
# ---------------------------------------------------------------------------

def parse_dashboard_gears(dash_path: Path) -> Optional[dict]:
    try:
        lines = dash_path.read_text(encoding='utf-8').splitlines()
    except OSError:
        return None
    for i, line in enumerate(lines):
        m = _int_array_re.match(line)
        if m and m.group(4) == "manualGearRatios":
            body = m.group(6)
            vals = [v.strip() for v in body.split(',') if v.strip()]
            if all(re.fullmatch(r'-?\d+', v) for v in vals):
                return {
                    "kind": "gear",
                    "name": "manualGearRatios",
                    "file": "dashboard",
                    "lineIndex": i,
                    "values": [int(v) for v in vals],
                    "comment": (m.group(7) or "").strip(),
                    "active": True,
                    "context": "9_Dashboard.h",
                }
    return None


# ---------------------------------------------------------------------------
# 写回
# ---------------------------------------------------------------------------

def _valid_number(v, is_int: bool) -> bool:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return False
    if is_int and f != int(f):
        return False
    return -10000 <= f <= 100000


def _read_lines(path: Path):
    """读文件并记住换行风格, 写回时保持一致 (仓库内文件有 CRLF 也有 LF).
    注意: Path.read_text 的 newline 参数是 3.13 才有的, 这里用 open 兼容 3.9+."""
    with open(path, 'r', encoding='utf-8', newline='') as fh:
        text = fh.read()
    nl = '\r\n' if '\r\n' in text else '\n'
    return text.splitlines(), nl


def _write_lines(path: Path, lines: list, nl: str) -> None:
    path.write_text(nl.join(lines) + nl, encoding='utf-8', newline='')


def edit_array(work_dir: Path, spec: dict, new_values: list) -> bool:
    """spec: parse 结果中的一个数组; new_values: int 数组=值列表, curve=[[in,out],...]."""
    rel = "src/src/curves.h" if spec["file"] == "curves" else "src/9_Dashboard.h"
    path = work_dir / rel
    if not path.exists():
        return False
    lines, nl = _read_lines(path)

    if spec["kind"] == "gear":
        idx = spec["lineIndex"]
        m = _int_array_re.match(lines[idx])
        if not m or m.group(4) != spec["name"]:
            return False
        old = [v.strip() for v in m.group(6).split(',') if v.strip()]
        if len(new_values) != len(old) or not all(_valid_number(v, True) for v in new_values):
            return False
        indent, qual, ctype, name, size, _body, comment = m.groups()
        comment_suffix = f" // {comment}" if comment else ""
        lines[idx] = (f"{indent}{qual or ''}{ctype} {name}[{size}] = "
                      f"{{{', '.join(str(int(float(v))) for v in new_values)}}};{comment_suffix}")
        _write_lines(path, lines, nl)
        return True

    if spec["kind"] == "curve":
        pair_lines = spec["pairLines"]
        if len(new_values) != len(pair_lines):
            return False
        for pair in new_values:
            if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                    or not all(_valid_number(x, False) for x in pair)):
                return False
        for line_idx, pair in zip(pair_lines, new_values):
            m_last = _curve_last_re.match(lines[line_idx])
            if m_last:
                # 末元素与闭合同行: "{1100, 500}}; // ..."
                a = str(int(float(pair[0]))) if float(pair[0]) == int(float(pair[0])) else str(float(pair[0]))
                b = str(int(float(pair[1]))) if float(pair[1]) == int(float(pair[1])) else str(float(pair[1]))
                close = m_last.group(4) or ""
                comment_suffix = f" // {m_last.group(5)}" if m_last.group(5) else ""
                lines[line_idx] = f"{m_last.group(1)}{{{a}, {b}}}{close};{comment_suffix}"
                continue
            m = _curve_pair_re.match(lines[line_idx])
            if not m:
                return False
            a = str(int(float(pair[0]))) if float(pair[0]) == int(float(pair[0])) else str(float(pair[0]))
            b = str(int(float(pair[1]))) if float(pair[1]) == int(float(pair[1])) else str(float(pair[1]))
            comma = "," if m.group(4) else ""
            comment_suffix = f" // {m.group(5)}" if m.group(5) else ""
            lines[line_idx] = f"{m.group(1)}{{{a}, {b}}}{comma}{comment_suffix}"
        _write_lines(path, lines, nl)
        return True

    return False
