// fork 诊断: 捕获所有前端未处理异常, 上报到后端 diag.log
window.addEventListener("error", (e) => {
  fetch("/api/diag?msg=" + encodeURIComponent((e.message || "?") + " @ " + (e.filename || "?") + ":" + (e.lineno || "?"))).catch(() => {});
});
window.addEventListener("unhandledrejection", (e) => {
  fetch("/api/diag?msg=" + encodeURIComponent("promise: " + (e.reason && e.reason.message ? e.reason.message : String(e.reason)))).catch(() => {});
});

const TIER_COLORS = {
  red: ["var(--tier-red-bg)", "var(--tier-red-text)"],
  yellow: ["var(--tier-yellow-bg)", "var(--tier-yellow-text)"],
  green: ["var(--tier-green-bg)", "var(--tier-green-text)"],
};
const NEUTRAL_CATEGORY_COLOR = ["var(--surface-neutral, #F1EDE3)", "var(--text-main)"];

let uploadJobId = null;
let uploadPollTimer = null;
let monitorJobId = null;
let monitorPollTimer = null;
let currentFilter = "green";
let currentTab = "vehicle";
let debugMode = false;
let allTabs = [];
let currentLanguage = "cs";

const HEADER_TEXTS = {
  cs: { subtitle: "Nastavení zvukového modulu bez ručního úpravování kódu", credit: "Postaveno nad projektem" },
  en: { subtitle: "Configure your sound module without editing any code by hand", credit: "Built on top of the project" },
  de: { subtitle: "Konfiguriere dein Soundmodul, ohne Code von Hand zu bearbeiten", credit: "Aufgebaut auf dem Projekt" },
  zh: { subtitle: "无需手动编辑代码即可配置您的声光模块", credit: "基于 TheDIYGuy999 项目构建" },
};


// UI 文案多语言表：cs=原文(捷克语), en=英文, zh=中文; de 复用 en
const UI_TEXTS = {
  cs: {
    quit_confirm: "Opravdu ukončit program? Zavře se i server na pozadí.",
    quit_done: "Program byl ukončen. Tohle okno prohlížeče už můžeš zavřít.",
    debug_reset_confirm: "Opravdu vymazat všechny ruční úpravy barev z ladicího režimu?",
    saved_flash: "\u2713 Uloženo",
    tab_tier_prefix: "Nastavit barvu karty na",
    cat_tier_prefix: "Nastavit barvu celé složky na",
    web_tab_header: "Webové rozhraní modulu",
    web_tab_hint: "Modul má svoje vlastní webové rozhraní (na adrese 192.168.4.1), přes které lze některé věci nastavovat i za běhu, bez nutnosti nahrávat firmware znovu. Vyber, které chceš používat:",
    web_opt_original: "Původní web (od autora projektu) - anglicky, jednoduchý vzhled",
    web_opt_new: "Nový vylepšený web (připravujeme - zatím není hotový)",
    banner_no_internet: "Není dostupný internet a zatím nemám žádnou lokální kopii originálu. Připoj se k internetu a načti stránku znovu.",
    banner_first_download: "Stahuji originální projekt poprvé...",
    banner_update_available: "Je dostupná novější verze originálu. ",
    btn_update: "Aktualizovat",
    banner_downloading_update: "Stahuji aktualizaci...",
    unused_suffix: "(nevyužito)",
    channel_map_title: "Zapojení kanálů (vždy vidět, nezávisle na úrovni)",
    channel_map_hint: "U PWM je číslo kanálu fyzický pin CHx na desce, kam přivedeš daný výstup z přijímače. U SBUS/IBUS/SUMD/PPM (jeden datový vodič) je to pořadové číslo kanálu nastavené ve vysílačce.",
    light_map_title: "Zapojení světel (vždy vidět, nezávisle na úrovni)",
    light_map_hint: "Kam na desce (GPIO pin) připojit každé světlo. Přesné hodnoty se liší podle zvoleného typu desky v kartě Obecná nastavení.",
    autozero_bulk_label: "Automatické vynulování - hromadná akce",
    autozero_bulk_btn: "Vypnout pro všechny kanály",
    unsaved: "Neuložené změny",
    saved: "Uloženo",
    dashboard_title: "无线仪表盘副板设置",
    dashboard_hint: "直接写入副板固件 dashboard_board.ino 并立即保存。修改后需重新烧录副板才生效。色彩顺序(红蓝互换时切换)在下方单独选择。",
    dashboard_missing: "当前源码仓库不包含 dashboard_board 副板工程 - 请在「源码仓库」卡片切换到 fork 的 feature/wireless-dashboard 分支并检查更新。",
    dashboard_bgr: "副板色彩顺序",
    dashboard_bgr_bgr: "BGR (默认)",
    dashboard_bgr_rgb: "RGB (红蓝互换时用)",
    dashboard_rotation_hint: "3=正常 1=上下颠倒",
    curves_title: "齿比与补偿曲线 (curves.h / 9_Dashboard.h)",
    curves_hint: "只有当前配置分支下真正参与编译的数组可以编辑; 灰色条目属于其他分支 (仅供参考)。齿比数组数值 = 实际速比 x10。",
    curves_inactive: "非活动分支, 只读",
    curves_gear_label: "速比 x10",
    curves_pts_label: "折线点 (输入, 输出)",
    curves_add_pt: "+ 加点",
    curves_del_pt: "删",
    curves_save_arr: "保存数组",
    curves_saved: "已写入 curves.h",
    curves_err: "保存失败: ",
    source_tab_header: "Zdrojový repozitář firmwaru",
    source_tab_hint: "Odkud stahujeme originální projekt (upstream nebo tvůj fork). Po změně použij tlačítko Zkontrolovat aktualizace nahoře - snapshot se stáhne znovu z nové adresy.",
    source_owner: "Vlastník (owner)",
    source_repo: "Repozitář",
    source_branch: "Větev",
    source_save: "Uložit zdroj",
    source_local: "Místní snapshot",
    source_saved: "Zdroj uložen. Nyní zkontroluj aktualizace.",
    cal_title: "通道校准表（方向 / 自动回零，随所选遥控器配置联动）",
    cal_hint: "“反向”=该通道信号方向取反；“自动回零”=开机自动记录中位（仅弹簧回中摇杆可开，开关/电位器必须关闭）。修改即时写入当前遥控器配置的数组定义。",
    cal_col_channel: "通道",
    cal_col_function: "功能",
    cal_col_reversed: "反向",
    cal_col_autozero: "自动回零",
  },
  en: {
    quit_confirm: "Really quit the program? The background server will also close.",
    quit_done: "Program has been closed. You can now close this browser window.",
    debug_reset_confirm: "Really clear all manual color edits made in tuning mode?",
    saved_flash: "\u2713 Saved",
    tab_tier_prefix: "Set tab color to",
    cat_tier_prefix: "Set whole group color to",
    web_tab_header: "Module web interface",
    web_tab_hint: "The module has its own web interface (at 192.168.4.1) where some settings can be changed live, without reflashing the firmware. Choose which one you want to use:",
    web_opt_original: "Original web (by the project author) - English, simple look",
    web_opt_new: "New improved web (work in progress - not finished yet)",
    banner_no_internet: "No internet connection and no local copy of the original project yet. Connect to the internet and reload the page.",
    banner_first_download: "Downloading the original project for the first time...",
    banner_update_available: "A newer version of the original is available. ",
    btn_update: "Update now",
    banner_downloading_update: "Downloading update...",
    unused_suffix: "(unused)",
    channel_map_title: "Channel wiring (always visible, independent of level)",
    channel_map_hint: "In PWM mode the channel number is the physical CHx pin on the board where you plug in the receiver output. In SBUS/IBUS/SUMD/PPM mode (single data wire) it is the channel order configured in your transmitter.",
    light_map_title: "Light wiring (always visible, independent of level)",
    light_map_hint: "Which GPIO pin on the board to connect each light to. Exact values depend on the board type selected in the General settings tab.",
    autozero_bulk_label: "Auto zero - bulk action",
    autozero_bulk_btn: "Disable for all channels",
    unsaved: "Unsaved changes",
    saved: "Saved",
    source_tab_header: "Firmware source repository",
    source_tab_hint: "Where the project is downloaded from (upstream or your fork). After changing it, use the update check at the top - the snapshot will be re-downloaded from the new address.",
    source_owner: "Owner",
    source_repo: "Repository",
    source_branch: "Branch",
    source_save: "Save source",
    source_local: "Local snapshot",
    source_saved: "Source saved. Now run the update check.",
    import_title: "Import snapshot from local file (offline, bypasses GitHub)",
    import_hint: "Accepts an upstream/fork ZIP or extracted folder (must contain src/src.ino and platformio.ini). Snapshot and working copy are rebuilt; previously saved settings need re-checking.",
    import_placeholder: "Path, e.g. D:\\downloads\\Rc_Engine_Sound_ESP32-master.zip",
    import_btn: "Import",
    import_ok: "Snapshot imported! Reload the page to load the new source.",
    cal_title: "Channel calibration (reversed / auto-zero, follows the selected remote profile)",
    cal_hint: "\"Reversed\" flips the channel direction; \"Auto zero\" records the neutral position at startup (only for spring-centered sticks - never for switches or pots). Edits are written into the arrays of the active remote profile.",
    cal_col_channel: "Channel",
    cal_col_function: "Function",
    cal_col_reversed: "Reversed",
    cal_col_autozero: "Auto zero",
    dashboard_title: "Wireless dashboard sub-board settings",
    dashboard_hint: "Written and saved directly into dashboard_board.ino. Reflash the sub-board to apply. Color order (switch if red/blue are swapped) is selected below.",
    dashboard_missing: "The current source repository does not contain the dashboard_board project - switch to the fork branch feature/wireless-dashboard in the Source repository tab and check for updates.",
    dashboard_bgr: "Sub-board color order",
    dashboard_bgr_bgr: "BGR (default)",
    dashboard_bgr_rgb: "RGB (use if red/blue swapped)",
    dashboard_rotation_hint: "3 = normal, 1 = upside down",
    dash_skin: "Dashboard skin (logo/colors)",
    dash_skin_apply: "Apply skin",
    dash_skin_applied: "Skin applied to working copy - reflash sub-board to take effect",
    dash_mac_title: "Main ↔ sub-board wireless pairing",
    dash_mac_read: "Read sub-board MAC",
    dash_mac_write: "Write to main board config",
    dash_mac_current: "Main board paired MAC",
    dash_mac_hint: "Lost link after swapping boards = MAC mismatch. Steps: plug sub-board USB (fill port) -> Read MAC -> Write to config -> reflash with target 'main board'.",
    wiring_title: "Sub-board wiring (0.96\" IPS screen -> ESP32 MiniKIT / Wemos D1 Mini)",
    wiring_main: "Standard wiring (single screen)",
    wiring_screen: "Screen",
    wiring_board: "Board",
    wiring_note: "Note: CS tied to GND (always enabled); BLK backlight to 3V3; VCC to 5V (on-board LDO) or 3V3.",
    wiring_note2: "Dual-screen (paused): second screen shares SCL/SDI/RES, CS to I/O5, DC to I/O2, and set dashScreen2Enabled = true in firmware.",
    curves_title: "Gear ratios & compensation curves (curves.h / 9_Dashboard.h)",
    curves_hint: "Only arrays compiled in the current configuration branch are editable; grey entries belong to other branches (reference only). Gear values = actual ratio x10.",
    curves_inactive: "Inactive branch, read-only",
    curves_gear_label: "Ratio x10",
    curves_pts_label: "Breakpoints (in, out)",
    curves_add_pt: "+ Add point",
    curves_del_pt: "del",
    curves_save_arr: "Save array",
    curves_saved: "Written to curves.h",
    curves_err: "Save failed: ",
    curves_used_when: "Requires compile flag",
    curves_flag_off: "Flag disabled - array not compiled in",
    curves_flag_on: "enabled",
    esc_tool_title: "ESC linearity measurement tool (replaces ESCLinearity.xlsx)",
    esc_tool_hint: "Steps: 1) enable ESC_DEBUG on the main board and reflash 2) measure real RPM at each pulse width 3) fill pulse-RPM pairs below 4) pick target 5) generate compensation points into curveQuicrunFusion (or your curve), optionally enabling QUICRUN_FUSION in one click.",
    esc_tool_pwm: "Pulse us",
    esc_tool_rpm: "Measured RPM",
    esc_tool_gen: "Generate points",
    esc_tool_enable_flag: "Also enable QUICRUN_FUSION flag",
    esc_tool_apply: "Write curve",
    esc_tool_target: "Target top RPM",
    esc_tool_preview: "preview",
    esc_tool_applied: "Compensation curve written to curves.h",
    esc_tool_need2: "At least 3 valid rows needed",
    esc_tool_noarr: "No writable compensation curve array found",
    esc_cap_btn: "Auto-capture from serial",
    esc_cap_stop: "Stop capture",
    esc_cap_hint: "Live pulse width shown while capturing. Hold the throttle stick at a position for ~2s, then move to the next. Detected plateaus appear below - click one to fill the nearest table row.",
    esc_cap_live: "live",
    esc_cap_plat: "detected plateaus",
    esc_cap_none: "none yet",
    cal_sem_title: "Stick semantics (FUNCTION_R / FUNCTION_L: one stick, many functions)",
    cal_sem_hint: "Each auxiliary channel distinguishes functions by [direction] x [hold style] x [DR switch]. Prerequisite: SWA set as Fly mode and CH2/CH4 Sport rate at 75% in the transmitter.",
    cal_sem_col_op: "Operation",
    cal_sem_col_dr100: "DR=100% (Normal)",
    cal_sem_col_dr75: "DR=75% (Sport)",
    cal_sem_hold: "Long hold",
    cal_sem_toggle: "Toggle",
    cal_sem_momentary: "Momentary",
  },
  zh: {
    quit_confirm: "确定要退出程序吗？后台服务器也会一并关闭。",
    quit_done: "程序已退出，现在可以关闭这个浏览器窗口了。",
    debug_reset_confirm: "确定要清除调试模式中所有手动修改的颜色吗？",
    saved_flash: "\u2713 已保存",
    tab_tier_prefix: "将卡片颜色设为",
    cat_tier_prefix: "将本组颜色设为",
    web_tab_header: "模块网页界面",
    web_tab_hint: "模块自带网页界面（地址 192.168.4.1），部分设置可在运行中实时调整，无需重新烧录固件。请选择要使用的界面：",
    web_opt_original: "原版网页（项目作者提供）- 英文，界面简洁",
    web_opt_new: "全新改进版网页（准备中 - 尚未完成）",
    banner_no_internet: "无法连接网络，且本地还没有原版项目的缓存副本。请联网后重新加载页面。",
    banner_first_download: "首次下载原版项目中……",
    banner_update_available: "发现更新的原版项目版本。",
    btn_update: "立即更新",
    banner_downloading_update: "正在下载更新……",
    unused_suffix: "（未使用）",
    channel_map_title: "通道接线（始终显示，不受级别筛选影响）",
    channel_map_hint: "PWM 模式下，通道号对应开发板上的 CHx 物理引脚，接收机对应通道直接插上即可；SBUS/IBUS/SUMD/PPM 模式（单根数据线）下，通道号是遥控器中设置的通道顺序编号。",
    light_map_title: "灯光接线（始终显示，不受级别筛选影响）",
    light_map_hint: "每路灯光应接到开发板的哪个 GPIO 引脚。具体数值取决于「通用设置」卡片中所选的板型。",
    autozero_bulk_label: "自动中位校准 - 批量操作",
    autozero_bulk_btn: "全部通道关闭",
    unsaved: "有未保存的修改",
    saved: "已保存",
    source_tab_header: "固件源码仓库",
    source_tab_hint: "从这里下载固件源码（原作者仓库或你的 fork）。修改后请点击页面顶部的“检查更新”，程序会从新地址重新下载快照。",
    source_owner: "所有者 (owner)",
    source_repo: "仓库名",
    source_branch: "分支",
    source_save: "保存仓库设置",
    source_local: "本地快照",
    source_saved: "仓库设置已保存，请接着检查更新。",
    import_title: "从本地导入快照（离线更新，绕过 GitHub）",
    import_hint: "支持上游/ fork 的 ZIP 下载包或已解压目录（需含 src/src.ino 与 platformio.ini）。导入后快照与工作副本都会重建，之前保存的参数需重新核对。",
    import_placeholder: "路径, 如 D:\\downloads\\Rc_Engine_Sound_ESP32-master.zip",
    import_btn: "导入",
    import_ok: "快照导入成功！请刷新页面加载新源码。",
    cal_title: "通道校准表（方向 / 自动回零，随所选遥控器配置联动）",
    cal_hint: "「反向」=该通道信号方向取反；「自动回零」=开机自动记录中位（仅弹簧回中摇杆可开，自锁开关/电位器必须关闭）。修改即时写入当前遥控器配置的数组定义。",
    cal_col_channel: "通道",
    cal_col_function: "功能",
    cal_col_reversed: "反向",
    cal_col_autozero: "自动回零",
    dashboard_title: "无线仪表盘副板设置",
    dashboard_hint: "直接写入副板固件 dashboard_board.ino 并即时保存，修改后需重新烧录副板才生效。色彩顺序（红蓝互换时切换）在下方单独选择。",
    dashboard_missing: "当前源码仓库不包含 dashboard_board 副板工程 - 请在「源码仓库」卡片切换到 fork 的 feature/wireless-dashboard 分支并检查更新。",
    dashboard_bgr: "副板色彩顺序",
    dashboard_bgr_bgr: "BGR（默认）",
    dashboard_bgr_rgb: "RGB（红蓝互换时用）",
    dashboard_rotation_hint: "3 = 正常，1 = 上下颠倒",
    dash_skin: "仪表盘皮肤（logo/配色）",
    dash_skin_apply: "应用皮肤",
    dash_skin_applied: "皮肤已应用到工作副本，重新烧录副板后生效",
    dash_mac_title: "主板 ↔ 副板 无线配对",
    dash_mac_read: "读取副板MAC",
    dash_mac_write: "写入主板配置",
    dash_mac_current: "主板当前配对地址",
    dash_mac_hint: "换副板后无法连接 = 配对地址不一致。步骤: 副板插USB(填串口号)→读取副板MAC→写入主板配置→选「主车板」重新烧录。",
    wiring_title: "副板接线图（0.96″ IPS 屏 → ESP32 MiniKIT / Wemos D1 Mini）",
    wiring_main: "标准接线（单屏）",
    wiring_screen: "屏",
    wiring_board: "板",
    wiring_note: "注意: CS 直接接 GND（片选常使能）; BLK 背光接 3V3; VCC 可接 5V（板载 LDO 转 3.3V）或 3V3。",
    wiring_note2: "双屏拓展（暂停中）: 第二屏 SCL/SDI/RES 与第一屏并联, CS 接 I/O5, DC 接 I/O2, 并把固件中 dashScreen2Enabled 改为 true。",
    curves_title: "齿比与补偿曲线（curves.h / 9_Dashboard.h）",
    curves_hint: "只有当前配置分支下真正参与编译的数组可以编辑；灰色条目属于其他分支，仅供参考。齿比数组数值 = 实际速比 ×10。",
    curves_inactive: "非活动分支（只读）",
    curves_gear_label: "速比 ×10",
    curves_pts_label: "折线点（输入, 输出）",
    curves_add_pt: "+ 加点",
    curves_del_pt: "删",
    curves_save_arr: "保存数组",
    curves_saved: "已写入 curves.h",
    curves_err: "保存失败：",
    curves_used_when: "需要开启编译开关",
    curves_flag_off: "该开关未启用, 数组暂不生效",
    curves_flag_on: "已启用",
    esc_tool_title: "ESC 线性实测工具 (替代 ESCLinearity.xlsx)",
    esc_tool_hint: "流程: 1) 主板打开 ESC_DEBUG 重新编译烧录 2) 用转速计实测各脉宽下的实际转速 3) 在下表填入 脉宽-实测转速 对 4) 选目标(线性度) 5) 生成补偿点并写入 curveQuicrunFusion(或你的曲线), 同时可一键打开 QUICRUN_FUSION 开关。",
    esc_tool_pwm: "脉宽 us",
    esc_tool_rpm: "实测转速",
    esc_tool_gen: "生成补偿点",
    esc_tool_enable_flag: "同时启用 QUICRUN_FUSION 开关",
    esc_tool_apply: "写入曲线",
    esc_tool_target: "目标转速上限",
    esc_tool_preview: "预览",
    esc_tool_applied: "补偿曲线已写入 curves.h",
    esc_tool_need2: "至少填 3 组有效数据",
    esc_tool_noarr: "未找到可写入的补偿曲线数组",
    esc_cap_btn: "从串口自动采集",
    esc_cap_stop: "停止采集",
    esc_cap_hint: "采集期间实时显示当前脉宽。将油门摇杆在每个位置稳定保持约 2 秒再移到下一位置，检测到的平台会列在下方，点击即可填入表格最近行。",
    esc_cap_live: "实时",
    esc_cap_plat: "已检测平台",
    esc_cap_none: "暂无",
    cal_sem_title: "摇杆操作语义速查（FUNCTION_R / FUNCTION_L 一根摇杆多个功能）",
    cal_sem_hint: "同一辅助通道按 [拨动方向] x [保持方式] x [DR 开关位置] 区分功能。前提: 遥控器已按说明把 SWA 设为 Fly mode 并把 CH2/CH4 的 Sport 行程设为 75%。",
    cal_sem_col_op: "操作",
    cal_sem_col_dr100: "DR=100% (Normal)",
    cal_sem_col_dr75: "DR=75% (Sport)",
    cal_sem_hold: "长拨保持",
    cal_sem_toggle: "短拨来回",
    cal_sem_momentary: "拨一下回中(瞬时)",
  },
};
UI_TEXTS.de = UI_TEXTS.en;
let UI = UI_TEXTS.cs;

async function applyForkBadge() {
  try {
    const src = await apiGet("/api/source-repo");
    const badge = document.querySelector(".app-header-credit-badge");
    if (badge && src.owner) {
      badge.href = `https://github.com/${src.owner}/${src.repo}`;
      const strong = badge.querySelector("strong");
      if (strong) strong.textContent = `${src.owner} / ${src.repo}`;
    }
  } catch (e) { /* 服务未就绪时忽略 */ }
}

function applyHeaderLanguage(lang) {
  const texts = HEADER_TEXTS[lang] || HEADER_TEXTS.cs;
  UI = UI_TEXTS[lang] || UI_TEXTS.cs;
  const subtitleEl = document.getElementById("app-subtitle");
  const creditEl = document.getElementById("app-credit-label");
  if (subtitleEl) subtitleEl.textContent = texts.subtitle;
  if (creditEl) creditEl.textContent = texts.credit;
}

async function apiGet(path) {
  const res = await fetch(path);
  return res.json();
}
async function apiPost(path, body) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  return res.json();
}

async function init() {
  // fork 修复: 心跳必须最先启动 —— 原代码在全部初始化(含首次下载项目,
  // 可能耗时 >45s)完成后才发心跳, 后台程序会在下载期间判定"无活动"自杀,
  // 页面从此永远卡在"正在加载车辆..."
  startHeartbeat();
  let boot;
  try {
    boot = await apiGet("/api/bootstrap");
  } catch (e) {
    // fork 修复: 后端进程已退出 (如后台标签页节流误杀) 时给出明确提示, 而不是永远卡在"正在加载车辆..."
    const sel = document.getElementById("vehicle-select");
    if (sel) sel.innerHTML = "<option>后台程序已退出</option>";
    const banner = document.getElementById("update-banner");
    if (banner) {
      banner.textContent = "后台程序已退出 (可能因页面长时间在后台被自动关闭)。请关闭本页, 重新双击启动器后再刷新。";
      banner.classList.remove("hidden");
    }
    return;
  }

  document.querySelectorAll("#language-overlay button[data-lang]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await apiPost("/api/language", { lang: btn.dataset.lang });
      currentLanguage = btn.dataset.lang;
      applyHeaderLanguage(currentLanguage);
      document.getElementById("language-overlay").classList.add("hidden");
      afterLanguageReady();
    });
  });
  const closeBtn = document.getElementById("language-overlay-close");
  if (closeBtn) {
    closeBtn.addEventListener("click", () => {
      document.getElementById("language-overlay").classList.add("hidden");
    });
  }

  if (!boot.language) {
    document.getElementById("language-overlay").classList.remove("hidden");
  } else {
    currentLanguage = boot.language;
    applyHeaderLanguage(currentLanguage);
    afterLanguageReady();
  }
}

async function afterLanguageReady() {
  applyForkBadge();
  await checkForUpdate();
  await loadVehicleList();
  await setupTierFilter();
  await setupTabs();
  setupToolbarEvents();
  setupBottomBar();
  setupMonitorOverlay();
  setupDebugMode();
  setupQuitButton();
}

function startHeartbeat() {
  // Dá programu na pozadí vědět, že je okno v prohlížeči pořád otevřené -
  // pokud tenhle signál dlouho nepřijde (zavřeš kartu/prohlížeč), program
  // se sám ukončí, ať nezůstává neviditelně běžet na pozadí.
  setInterval(() => {
    fetch("/api/heartbeat").catch(() => {});
  }, 10000);
  // fork 修复: 标签页从后台切回前台时立即补一次心跳 (后台节流期间定时器被降频)
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) fetch("/api/heartbeat").catch(() => {});
  });
}

function setupQuitButton() {
  document.getElementById("quit-button").addEventListener("click", async () => {
    if (!confirm(UI.quit_confirm)) return;
    await apiPost("/api/shutdown");
    document.body.innerHTML =
      '<div style="display:flex;align-items:center;justify-content:center;height:100vh;font-family:sans-serif;font-size:16px;color:#7A776E;">' + UI.quit_done + '</div>';
  });
}

function setupDebugMode() {
  const toggleBtn = document.getElementById("debug-toggle");
  const bar = document.getElementById("debug-bar");

  toggleBtn.addEventListener("click", () => {
    debugMode = !debugMode;
    document.body.classList.toggle("debug-mode", debugMode);
    bar.classList.toggle("hidden", !debugMode);
  });

  document.getElementById("debug-export").addEventListener("click", () => {
    window.location.href = "/api/debug/export";
  });

  document.getElementById("debug-reset").addEventListener("click", async () => {
    if (!confirm(UI.debug_reset_confirm)) return;
    await apiPost("/api/debug/clear");
    await refreshCurrentView();
  });
}

let saveFlashTimer = null;
function flashSaved() {
  const el = document.getElementById("save-flash");
  if (!el) return;
  el.textContent = UI.saved_flash;
  el.classList.add("visible");
  clearTimeout(saveFlashTimer);
  saveFlashTimer = setTimeout(() => el.classList.remove("visible"), 1200);
}

function makeTierDots(tierKey, onAfterChange) {
  const wrap = document.createElement("span");
  wrap.className = "tier-dots";
  ["green", "yellow", "red"].forEach((tier) => {
    const dot = document.createElement("button");
    dot.type = "button";
    dot.className = `tier-dot dot-${tier}`;
    dot.title = tier;
    dot.addEventListener("click", async (e) => {
      e.stopPropagation();
      await apiPost("/api/debug/set-tier", { name: tierKey, tier });
      flashSaved();
      onAfterChange(tier);
    });
    wrap.appendChild(dot);
  });
  return wrap;
}

function makeNoteInput(scope, key, currentNote) {
  const input = document.createElement("input");
  input.type = "text";
  input.className = "debug-note-input";
  input.placeholder = "备注说明 (为什么改 / 改成什么)...";
  input.value = currentNote || "";
  input.addEventListener("click", (e) => e.stopPropagation());
  input.addEventListener("change", async () => {
    await apiPost("/api/debug/set-note", { scope, key, note: input.value });
    flashSaved();
  });
  return input;
}

async function setupTabs() {
  const { tabs } = await apiGet("/api/tabs");
  allTabs = tabs;
  renderTabButtons();
  applyTabFilter(currentFilter);
}

function renderTabButtons() {
  const container = document.getElementById("tabs");
  container.innerHTML = "";

  allTabs.forEach((tab) => {
    const wrap = document.createElement("span");
    wrap.className = "tab-button-wrap";
    wrap.dataset.tier = tab.tier;

    const btn = document.createElement("button");
    btn.className = `tab-button tab-tier-${tab.tier}` + (tab.key === currentTab ? " active" : "");
    btn.textContent = tab.label;
    btn.addEventListener("click", () => switchTab(tab.key));
    btn.dataset.key = tab.key;
    wrap.appendChild(btn);

    const dots = document.createElement("span");
    dots.className = "tier-dots";
    ["green", "yellow", "red"].forEach((tier) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = `tier-dot dot-${tier}${tab.tier === tier ? " selected" : ""}`;
      dot.title = `${UI.tab_tier_prefix} ${tier}`;
      dot.addEventListener("click", async (e) => {
        e.stopPropagation();
        await apiPost("/api/debug/set-tab-tier", { key: tab.key, tier });
        flashSaved();
        await setupTabs();
      });
      dots.appendChild(dot);
    });
    wrap.appendChild(dots);

    const tabNoteInput = makeNoteInput("tab", tab.key, tab.note);
    wrap.appendChild(tabNoteInput);

    container.appendChild(wrap);
  });
}

function updateActiveTabButton() {
  document.querySelectorAll(".tab-button").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.key === currentTab);
  });
}

function applyTabFilter(mode) {
  const visibleTiers = LEVEL_INCLUDES[mode] || LEVEL_INCLUDES.red;
  let currentStillVisible = false;

  document.querySelectorAll(".tab-button-wrap").forEach((wrap) => {
    const visible = visibleTiers.includes(wrap.dataset.tier);
    wrap.classList.toggle("hidden", !visible);
    if (visible && wrap.querySelector(".tab-button").dataset.key === currentTab) {
      currentStillVisible = true;
    }
  });

  if (!currentStillVisible) {
    const firstVisible = [...document.querySelectorAll(".tab-button-wrap")].find(
      (w) => !w.classList.contains("hidden")
    );
    if (firstVisible) {
      switchTab(firstVisible.querySelector(".tab-button").dataset.key);
    }
  }
}

async function renderCurvesTab() {
  const container = document.getElementById("categories");
  container.innerHTML = "";
  const data = await apiGet("/api/curves");
  if (data.error) {
    container.innerHTML = `<p>${data.error}</p>`;
    return;
  }

  const intro = document.createElement("div");
  intro.className = "category";
  const introH = document.createElement("div");
  introH.className = "category-header";
  introH.style.background = "var(--tier-yellow-bg)";
  introH.style.color = "var(--tier-yellow-text)";
  introH.style.cursor = "default";
  introH.innerHTML = `<span>${UI.curves_title}</span>`;
  intro.appendChild(introH);
  const introB = document.createElement("div");
  introB.className = "category-body";
  introB.style.padding = "10px 14px";
  const hint = document.createElement("p");
  hint.style.fontSize = "13px";
  hint.style.color = "var(--text-muted)";
  hint.textContent = UI.curves_hint;
  introB.appendChild(hint);
  intro.appendChild(introB);
  container.appendChild(intro);

  data.groups.forEach((grp) => {
    const catDiv = document.createElement("div");
    catDiv.className = "category";
    catDiv.dataset.tier = grp.active ? "green" : "red";

    const header = document.createElement("div");
    header.className = "category-header";
    header.style.background = grp.active ? "var(--tier-green-bg)" : "var(--tier-red-bg)";
    header.style.color = grp.active ? "var(--tier-green-text)" : "var(--tier-red-text)";
    header.style.cursor = "default";
    const hLabel = document.createElement("span");
    hLabel.textContent = grp.label + (grp.context ? `  [${grp.context}]` : "");
    header.appendChild(hLabel);
    if (!grp.active) {
      const badge = document.createElement("span");
      badge.style.marginLeft = "10px";
      badge.style.fontSize = "12px";
      badge.textContent = UI.curves_inactive;
      header.appendChild(badge);
    }
    if (grp.usedWhen) {
      const ub = document.createElement("span");
      ub.style.marginLeft = "10px";
      ub.style.fontSize = "12px";
      ub.textContent = `${UI.curves_used_when}: ${grp.usedWhen} (${grp.flagOn ? UI.curves_flag_on : UI.curves_flag_off})`;
      if (!grp.flagOn) ub.style.color = "var(--tier-red-text, #a33)";
      header.appendChild(ub);
    }
    catDiv.appendChild(header);

    const body = document.createElement("div");
    body.className = "category-body";

    if (grp.kind === "gear") {
      body.appendChild(renderGearEditor(grp));
    } else {
      body.appendChild(renderCurveEditor(grp));
    }
    catDiv.appendChild(body);
    container.appendChild(catDiv);
  });

  renderEscTool(container, data.groups);
}

function renderGearEditor(grp) {
  const wrap = document.createElement("div");
  wrap.style.padding = "10px 14px";
  wrap.style.display = "flex";
  wrap.style.flexWrap = "wrap";
  wrap.style.gap = "8px";
  wrap.style.alignItems = "center";

  const inputs = [];
  grp.values.forEach((v, i) => {
    const lab = document.createElement("span");
    lab.style.fontSize = "12px";
    lab.style.color = "var(--text-muted)";
    lab.textContent = i === 0 ? (grp.name === "manualGearRatios" ? "1:" : "倒") : (i + (grp.name === "manualGearRatios" ? "" : ""));
    const inp = document.createElement("input");
    inp.type = "number";
    inp.value = v;
    inp.style.width = "72px";
    inp.disabled = !grp.active;
    inputs.push(inp);
    wrap.appendChild(lab);
    wrap.appendChild(inp);
  });

  if (grp.active) {
    const btn = document.createElement("button");
    btn.className = "primary-button";
    btn.textContent = UI.curves_save_arr;
    btn.addEventListener("click", async () => {
      const vals = inputs.map((x) => x.value);
      const res = await apiPost("/api/curve-param", { id: grp.id, values: vals });
      if (res.error) alert(UI.curves_err + res.error);
      else alert(UI.curves_saved);
    });
    wrap.appendChild(btn);
  }
  if (grp.comment) {
    const cmt = document.createElement("div");
    cmt.style.flexBasis = "100%";
    cmt.style.fontSize = "12px";
    cmt.style.color = "var(--text-muted)";
    cmt.textContent = grp.comment;
    wrap.appendChild(cmt);
  }
  return wrap;
}

function renderCurveEditor(grp) {
  const wrap = document.createElement("div");
  wrap.style.padding = "10px 14px";
  wrap.style.display = "flex";
  wrap.style.gap = "16px";
  wrap.style.flexWrap = "wrap";

  // 复制可变点数组
  const pts = grp.pairs.map((p) => [p[0], p[1]]);

  // --- SVG 折线图 ---
  const W = 260, H = 150, M = 18;
  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("width", W);
  svg.setAttribute("height", H);
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.style.background = "var(--bg-page)";
  svg.style.borderRadius = "8px";
  svg.style.flexShrink = "0";

  const draw = () => {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const xMin = Math.min(...xs), xMax = Math.max(...xs);
    const yMin = Math.min(...ys), yMax = Math.max(...ys);
    const sx = (x) => M + ((x - xMin) / (xMax - xMin || 1)) * (W - 2 * M);
    const sy = (y) => H - M - ((y - yMin) / (yMax - yMin || 1)) * (H - 2 * M);
    const path = document.createElementNS(svgNS, "polyline");
    path.setAttribute("points", pts.map((p) => `${sx(p[0])},${sy(p[1])}`).join(" "));
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "#5B7FAE");
    path.setAttribute("stroke-width", "2");
    svg.appendChild(path);
    pts.forEach((p, i) => {
      const c = document.createElementNS(svgNS, "circle");
      c.setAttribute("cx", sx(p[0]));
      c.setAttribute("cy", sy(p[1]));
      c.setAttribute("r", "3.5");
      c.setAttribute("fill", i === 0 || i === pts.length - 1 ? "#B08968" : "#7A9E7E");
      svg.appendChild(c);
    });
  };
  draw();
  wrap.appendChild(svg);

  // --- 点表 ---
  const col = document.createElement("div");
  col.style.flex = "1";
  col.style.minWidth = "220px";
  const t = document.createElement("div");
  t.style.fontSize = "12px";
  t.style.color = "var(--text-muted)";
  t.textContent = UI.curves_pts_label;
  col.appendChild(t);

  const list = document.createElement("div");
  list.style.maxHeight = "180px";
  list.style.overflowY = "auto";
  col.appendChild(list);

  const rebuildRows = () => {
    list.innerHTML = "";
    pts.forEach((p, i) => {
      const row = document.createElement("div");
      row.style.display = "flex";
      row.style.gap = "6px";
      row.style.alignItems = "center";
      row.style.margin = "3px 0";
      const ix = document.createElement("input");
      ix.type = "number"; ix.value = p[0]; ix.style.width = "80px"; ix.disabled = !grp.active;
      ix.addEventListener("change", () => { p[0] = parseFloat(ix.value) || 0; draw(); });
      const oy = document.createElement("input");
      oy.type = "number"; oy.value = p[1]; oy.style.width = "80px"; oy.disabled = !grp.active;
      oy.addEventListener("change", () => { p[1] = parseFloat(oy.value) || 0; draw(); });
      row.appendChild(ix);
      row.appendChild(oy);
      if (grp.active && i > 0 && i < pts.length - 1) {
        const del = document.createElement("button");
        del.className = "secondary-button";
        del.textContent = UI.curves_del_pt;
        del.addEventListener("click", () => { pts.splice(i, 1); rebuildRows(); draw(); });
        row.appendChild(del);
      }
      list.appendChild(row);
    });
  };
  rebuildRows();

  if (grp.active) {
    const add = document.createElement("button");
    add.className = "secondary-button";
    add.textContent = UI.curves_add_pt;
    add.style.marginTop = "4px";
    add.addEventListener("click", () => {
      const last = pts[pts.length - 1], prev = pts[pts.length - 2] || last;
      pts.splice(pts.length - 1, 0, [(last[0] + prev[0]) / 2, (last[1] + prev[1]) / 2]);
      rebuildRows(); draw();
    });
    col.appendChild(add);

    const save = document.createElement("button");
    save.className = "primary-button";
    save.textContent = UI.curves_save_arr;
    save.style.marginTop = "4px";
    save.style.marginLeft = "8px";
    save.addEventListener("click", async () => {
      const res = await apiPost("/api/curve-param", { id: grp.id, values: pts });
      if (res.error) alert(UI.curves_err + res.error);
      else alert(UI.curves_saved);
    });
    col.appendChild(save);
  }
  wrap.appendChild(col);
  return wrap;
}

function renderEscTool(container, groups) {
  const curves = groups.filter((g) => g.kind === "curve" && /quicrun/i.test(g.name));
  const box = document.createElement("div");
  box.className = "category";
  box.dataset.tier = "yellow";
  const header = document.createElement("div");
  header.className = "category-header";
  header.style.background = "var(--tier-yellow-bg)";
  header.style.color = "var(--tier-yellow-text)";
  header.style.cursor = "default";
  header.innerHTML = `<span>${UI.esc_tool_title}</span>`;
  box.appendChild(header);
  const body = document.createElement("div");
  body.className = "category-body";
  body.style.padding = "12px 14px";

  const hint = document.createElement("p");
  hint.style.fontSize = "12px";
  hint.style.color = "var(--text-muted)";
  hint.textContent = UI.esc_tool_hint;
  body.appendChild(hint);

  // 数据行: 脉宽 -> 实测转速 (前进/刹车半区对称, 只填 >1500 侧)
  const rowsData = [
    { pwm: 1600, rpm: "" }, { pwm: 1700, rpm: "" }, { pwm: 1800, rpm: "" },
    { pwm: 1900, rpm: "" }, { pwm: 1980, rpm: "" },
  ];
  const table = document.createElement("div");
  table.className = "esc-tool-table";
  const head = document.createElement("div");
  head.className = "esc-tool-row esc-tool-head";
  [UI.esc_tool_pwm, UI.esc_tool_rpm].forEach((h) => {
    const c = document.createElement("span");
    c.textContent = h;
    head.appendChild(c);
  });
  table.appendChild(head);
  rowsData.forEach((r) => {
    const row = document.createElement("div");
    row.className = "esc-tool-row";
    const p1 = document.createElement("input");
    p1.type = "number"; p1.value = r.pwm; p1.style.width = "90px";
    p1.addEventListener("change", () => { r.pwm = parseFloat(p1.value) || 0; });
    const p2 = document.createElement("input");
    p2.type = "number"; p2.placeholder = "RPM"; p2.style.width = "90px";
    p2.addEventListener("change", () => { r.rpm = parseFloat(p2.value); });
    row.appendChild(p1);
    row.appendChild(p2);
    table.appendChild(row);
  });
  body.appendChild(table);

  // 目标上限 + 生成
  const ctlRow = document.createElement("div");
  ctlRow.style.display = "flex";
  ctlRow.style.gap = "8px";
  ctlRow.style.alignItems = "center";
  ctlRow.style.marginTop = "8px";
  const tgt = document.createElement("input");
  tgt.type = "number"; tgt.value = 1400; tgt.style.width = "90px";
  const tgtLab = document.createElement("span");
  tgtLab.style.fontSize = "12px";
  tgtLab.textContent = UI.esc_tool_target;
  ctlRow.appendChild(tgtLab);
  ctlRow.appendChild(tgt);

  const genBtn = document.createElement("button");
  genBtn.className = "secondary-button";
  genBtn.textContent = UI.esc_tool_gen;
  ctlRow.appendChild(genBtn);
  body.appendChild(ctlRow);

  // ---- fork: 串口自动采集 ----
  const capRow = document.createElement("div");
  capRow.style.display = "flex";
  capRow.style.gap = "8px";
  capRow.style.alignItems = "center";
  capRow.style.marginTop = "10px";
  const capBtn = document.createElement("button");
  capBtn.className = "secondary-button";
  capBtn.textContent = UI.esc_cap_btn;
  capRow.appendChild(capBtn);
  const portInput = document.createElement("input");
  portInput.type = "text";
  portInput.placeholder = "COM7";
  portInput.style.width = "70px";
  portInput.title = "主板串口号 (留空用 pio 默认)";
  capRow.appendChild(portInput);
  const liveSpan = document.createElement("span");
  liveSpan.style.fontSize = "12px";
  liveSpan.style.color = "var(--text-muted)";
  capRow.appendChild(liveSpan);
  body.appendChild(capRow);

  const capHint = document.createElement("p");
  capHint.style.fontSize = "12px";
  capHint.style.color = "var(--text-muted)";
  capHint.style.margin = "4px 0";
  capHint.textContent = UI.esc_cap_hint;
  body.appendChild(capHint);

  const platBox = document.createElement("div");
  platBox.className = "esc-plateaus";
  body.appendChild(platBox);

  let capJob = null;
  let capTimer = null;

  const renderPlateaus = (list) => {
    platBox.innerHTML = "";
    const lab = document.createElement("span");
    lab.style.fontSize = "12px";
    lab.style.color = "var(--text-muted)";
    lab.textContent = UI.esc_cap_plat + ": ";
    platBox.appendChild(lab);
    if (!list.length) {
      const n = document.createElement("span");
      n.style.fontSize = "12px";
      n.textContent = UI.esc_cap_none;
      platBox.appendChild(n);
      return;
    }
    list.forEach((pl) => {
      const chip = document.createElement("button");
      chip.className = "esc-plateau-chip";
      chip.textContent = pl.pwm + " us";
      chip.addEventListener("click", () => {
        // 填入最接近的空行或对应行
        let best = 0, bestDiff = 1e9;
        rowsData.forEach((r, i) => {
          const d = Math.abs(r.pwm - pl.pwm);
          if (d < bestDiff) { bestDiff = d; best = i; }
        });
        rowsData[best].pwm = pl.pwm;
        const inputs = table.querySelectorAll("input");
        inputs[best * 2].value = pl.pwm;
        inputs[best * 2 + 1].focus();
        chip.classList.add("used");
      });
      platBox.appendChild(chip);
    });
  };
  renderPlateaus([]);

  capBtn.addEventListener("click", async () => {
    if (!capJob) {
      const res = await apiPost("/api/esc-capture/start", { port: portInput.value.trim() });
      if (res.error) { alert(res.error); return; }
      capJob = res.jobId;
      capBtn.textContent = UI.esc_cap_stop;
      capTimer = setInterval(async () => {
        if (!capJob) return;
        const st = await apiGet(`/api/esc-capture/${capJob}`);
        if (st.error) { clearInterval(capTimer); capJob = null; capBtn.textContent = UI.esc_cap_btn; return; }
        if (st.live) liveSpan.textContent = `${UI.esc_cap_live}: ${st.live.pwm} us`;
        if (st.plateaus) renderPlateaus(st.plateaus);
        if (st.status !== "running") {
          clearInterval(capTimer);
          capJob = null;
          capBtn.textContent = UI.esc_cap_btn;
          liveSpan.textContent = "";
        }
      }, 1000);
    } else {
      await apiPost("/api/esc-capture/stop", { jobId: capJob });
    }
  });

  // 预览
  const preview = document.createElement("div");
  preview.style.marginTop = "10px";
  body.appendChild(preview);

  // 写入目标选择 + 开关 + 应用
  const applyRow = document.createElement("div");
  applyRow.style.display = "flex";
  applyRow.style.gap = "8px";
  applyRow.style.alignItems = "center";
  applyRow.style.marginTop = "8px";
  const sel = document.createElement("select");
  sel.style.width = "220px";
  curves.forEach((c) => {
    const o = document.createElement("option");
    o.value = c.id;
    o.textContent = c.name;
    if (/Fusion/i.test(c.name)) o.selected = true;
    sel.appendChild(o);
  });
  applyRow.appendChild(sel);

  const flagLb = document.createElement("label");
  flagLb.style.fontSize = "12px";
  flagLb.style.display = "flex";
  flagLb.style.gap = "4px";
  flagLb.style.alignItems = "center";
  const flagCb = document.createElement("input");
  flagCb.type = "checkbox";
  flagCb.checked = true;
  flagLb.appendChild(flagCb);
  flagLb.appendChild(document.createTextNode(UI.esc_tool_enable_flag));
  applyRow.appendChild(flagLb);

  const applyBtn = document.createElement("button");
  applyBtn.className = "primary-button";
  applyBtn.textContent = UI.esc_tool_apply;
  applyBtn.disabled = true;
  applyRow.appendChild(applyBtn);
  body.appendChild(applyRow);

  let generated = null;

  genBtn.addEventListener("click", () => {
    const pts = rowsData
      .filter((r) => r.rpm && r.rpm > 0 && r.pwm > 1500 && r.pwm <= 2000)
      .sort((a, b) => a.pwm - b.pwm);
    if (pts.length < 3) { alert(UI.esc_tool_need2); return; }
    const target = parseFloat(tgt.value) || 1400;

    // rpm_of: 分段线性; pwm_of: 反函数(分段线性 + 端点外推钳位)
    const xs = [1500, ...pts.map((p) => p.pwm)];
    const ys = [0, ...pts.map((p) => p.rpm)];
    const interp = (arr, x) => {
      if (x <= arr[0][0]) return arr[0][1];
      for (let i = 0; i < arr.length - 1; i++) {
        const [x0, y0] = arr[i], [x1, y1] = arr[i + 1];
        if (x <= x1) return y0 + ((x - x0) / (x1 - x0)) * (y1 - y0);
      }
      return arr[arr.length - 1][1];
    };
    const fwd = xs.map((x, i) => [x, ys[i]]);
    const rev = ys.map((y, i) => [y, xs[i]]);
    const pwmFor = (rpm) => {
      const p = interp(rev, rpm);
      return Math.max(1500, Math.min(2000, p));
    };
    // 13 点: 0,1000..1400(step100 反向半区镜像),1500,1600..2000,3000
    const out = [[0, 0]];
    for (let x = 1000; x <= 1400; x += 100) {
      const desired = ((1500 - x) / 500) * target;
      const comp = pwmFor(desired);
      out.push([x, Math.round(3000 - comp)]);
    }
    out.push([1500, 1500]);
    for (let x = 1600; x <= 2000; x += 100) {
      const desired = ((x - 1500) / 500) * target;
      const comp = pwmFor(desired);
      out.push([x, Math.round(comp)]);
    }
    out.push([3000, 3000]);
    generated = out;

    // SVG 预览
    preview.innerHTML = "";
    const W = 260, H = 150, M = 18;
    const svgNS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(svgNS, "svg");
    svg.setAttribute("width", W); svg.setAttribute("height", H);
    svg.style.background = "var(--bg-page)";
    svg.style.borderRadius = "8px";
    const sx = (v) => M + ((v - 1000) / 1000) * (W - 2 * M);
    const sy = (v) => H - M - ((v - 1000) / 1000) * (H - 2 * M);
    const diag = document.createElementNS(svgNS, "line");
    diag.setAttribute("x1", sx(1000)); diag.setAttribute("y1", sy(1000));
    diag.setAttribute("x2", sx(2000)); diag.setAttribute("y2", sy(2000));
    diag.setAttribute("stroke", "#bbb"); diag.setAttribute("stroke-dasharray", "4 3");
    svg.appendChild(diag);
    const poly = document.createElementNS(svgNS, "polyline");
    poly.setAttribute("points", out.filter((_, i) => i > 0 && i < out.length - 1)
      .map(([a, b]) => `${sx(a)},${sy(b)}`).join(" "));
    poly.setAttribute("fill", "none"); poly.setAttribute("stroke", "#5B7FAE");
    poly.setAttribute("stroke-width", "2");
    svg.appendChild(poly);
    out.filter((_, i) => i > 0 && i < out.length - 1).forEach(([a, b]) => {
      const c = document.createElementNS(svgNS, "circle");
      c.setAttribute("cx", sx(a)); c.setAttribute("cy", sy(b));
      c.setAttribute("r", "3"); c.setAttribute("fill", "#7A9E7E");
      svg.appendChild(c);
    });
    preview.appendChild(svg);
    applyBtn.disabled = curves.length === 0;
    if (curves.length === 0) {
      const w = document.createElement("span");
      w.textContent = UI.esc_tool_noarr;
      w.style.fontSize = "12px";
      preview.appendChild(w);
    }
  });

  applyBtn.addEventListener("click", async () => {
    if (!generated) return;
    const targetArr = curves.find((c) => c.id === sel.value) || curves[0];
    if (targetArr.pairs.length !== generated.length) {
      alert(`${UI.curves_err}${targetArr.name} 有 ${targetArr.pairs.length} 点, 工具生成 ${generated.length} 点`);
      return;
    }
    const res = await apiPost("/api/curve-param", { id: targetArr.id, values: generated });
    if (res.error) { alert(UI.curves_err + res.error); return; }
    if (flagCb.checked) {
      await apiPost("/api/enable-flag", { file: "3_ESC.h", name: "QUICRUN_FUSION", enabled: true });
    }
    alert(UI.esc_tool_applied);
    await renderCurvesTab();
  });

  box.appendChild(body);
  container.appendChild(box);
}

async function renderSourceTab() {
  const container = document.getElementById("categories");
  container.innerHTML = "";

  const src = await apiGet("/api/source-repo");

  const box = document.createElement("div");
  box.className = "category";

  const header = document.createElement("div");
  header.className = "category-header";
  header.style.background = "var(--tier-green-bg)";
  header.style.color = "var(--tier-green-text)";
  header.style.cursor = "default";
  header.innerHTML = `<span>${UI.source_tab_header}</span>`;
  box.appendChild(header);

  const body = document.createElement("div");
  body.className = "category-body";
  body.style.padding = "12px 14px";

  const hint = document.createElement("p");
  hint.style.fontSize = "13px";
  hint.style.color = "var(--text-muted)";
  hint.textContent = UI.source_tab_hint;
  body.appendChild(hint);

  const mkRow = (labelText, value) => {
    const row = document.createElement("div");
    row.className = "param-row";
    const lab = document.createElement("span");
    lab.className = "param-label";
    lab.textContent = labelText;
    row.appendChild(lab);
    const input = document.createElement("input");
    input.type = "text";
    input.value = value || "";
    input.style.width = "220px";
    row.appendChild(input);
    body.appendChild(row);
    return input;
  };

  const ownerInput = mkRow(UI.source_owner, src.owner);
  const repoInput = mkRow(UI.source_repo, src.repo);
  const branchInput = mkRow(UI.source_branch, src.branch);

  const localRow = document.createElement("p");
  localRow.style.fontSize = "12px";
  localRow.style.color = "var(--text-muted)";
  localRow.textContent =
    src.hasLocalCopy
      ? `${UI.source_local}: ${src.localSha ? src.localSha.slice(0, 7) : "?"} (${src.localDate || "?"})`
      : `${UI.source_local}: —`;
  body.appendChild(localRow);

  const saveBtn = document.createElement("button");
  saveBtn.className = "primary-button";
  saveBtn.textContent = UI.source_save;
  saveBtn.addEventListener("click", async () => {
    const res = await apiPost("/api/source-repo", {
      owner: ownerInput.value.trim(),
      repo: repoInput.value.trim(),
      branch: branchInput.value.trim() || "master",
    });
    if (res.error) {
      alert(res.error);
      return;
    }
    alert(UI.source_saved);
    await renderSourceTab();
  });
  body.appendChild(saveBtn);

  // ---- 本地快照导入 ----
  const impWrap = document.createElement("div");
  impWrap.style.marginTop = "16px";
  impWrap.style.paddingTop = "12px";
  impWrap.style.borderTop = "1px dashed #999";
  const impTitle = document.createElement("div");
  impTitle.style.fontWeight = "600";
  impTitle.style.fontSize = "13px";
  impTitle.textContent = UI.import_title;
  impWrap.appendChild(impTitle);
  const impHint = document.createElement("p");
  impHint.style.fontSize = "12px";
  impHint.style.color = "var(--text-muted)";
  impHint.textContent = UI.import_hint;
  impWrap.appendChild(impHint);
  const impRow = document.createElement("div");
  impRow.style.display = "flex";
  impRow.style.gap = "8px";
  const impInput = document.createElement("input");
  impInput.type = "text";
  impInput.placeholder = UI.import_placeholder;
  impInput.style.flex = "1";
  impInput.style.minWidth = "260px";
  impRow.appendChild(impInput);
  const impBtn = document.createElement("button");
  impBtn.className = "primary-button";
  impBtn.textContent = UI.import_btn;
  impBtn.addEventListener("click", async () => {
    impBtn.disabled = true;
    const res = await apiPost("/api/import-snapshot", { path: impInput.value.trim() });
    impBtn.disabled = false;
    if (res.error) alert(res.error);
    else {
      alert(res.note ? (UI.import_ok + "\n" + res.note) : UI.import_ok);
      await renderSourceTab();
    }
  });
  impRow.appendChild(impBtn);
  impWrap.appendChild(impRow);
  body.appendChild(impWrap);

  box.appendChild(body);
  container.appendChild(box);
}

async function renderWebTab() {
  const container = document.getElementById("categories");
  container.innerHTML = "";

  const { choice } = await apiGet("/api/web-interface-choice");

  const box = document.createElement("div");
  box.className = "category";

  const header = document.createElement("div");
  header.className = "category-header";
  header.style.background = "var(--tier-yellow-bg)";
  header.style.color = "var(--tier-yellow-text)";
  header.style.cursor = "default";
  header.innerHTML = `<span>${UI.web_tab_header}</span>`;
  box.appendChild(header);

  const body = document.createElement("div");
  body.className = "category-body";
  body.style.padding = "12px 14px";

  const hint = document.createElement("p");
  hint.style.fontSize = "13px";
  hint.style.color = "var(--text-muted)";
  hint.textContent = UI.web_tab_hint;
  body.appendChild(hint);

  const options = [
    { value: "original", label: UI.web_opt_original },
    { value: "new", label: UI.web_opt_new },
  ];

  options.forEach((opt) => {
    const row = document.createElement("label");
    row.style.display = "flex";
    row.style.alignItems = "center";
    row.style.gap = "8px";
    row.style.padding = "8px 0";
    row.style.fontSize = "14px";

    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "web-interface-choice";
    radio.value = opt.value;
    radio.checked = choice === opt.value;
    radio.disabled = opt.value === "new";
    radio.addEventListener("change", async () => {
      await apiPost("/api/web-interface-choice", { choice: opt.value });
    });

    row.appendChild(radio);
    row.appendChild(document.createTextNode(opt.label));
    body.appendChild(row);
  });

  box.appendChild(body);
  container.appendChild(box);
}

async function switchTab(key) {
  currentTab = key;
  updateActiveTabButton();

  const vehicleSelect = document.getElementById("vehicle-select");
  vehicleSelect.style.display = key === "vehicle" ? "" : "none";

  if (key === "vehicle") {
    await selectVehicle(vehicleSelect.value);
  } else if (key === "curves") {
    renderChannelMap([]);
    renderChannelCalibration([]);
    renderDashBoardSettings(null);
    await renderCurvesTab();
  } else if (key === "source") {
    renderChannelMap([]);
    renderChannelCalibration([]);
    renderDashBoardSettings(null);
    await renderSourceTab();
  } else if (key === "web") {
    renderChannelMap([]);
    renderChannelCalibration([]);
    renderDashBoardSettings(null);
    await renderWebTab();
  } else {
    const data = await apiPost("/api/select-settings-file", { key });
    if (data.error) {
      document.getElementById("categories").innerHTML = `<p>${data.error}</p>`;
      return;
    }
    renderCategories(data);
  }
}

async function setupTierFilter() {
  const { mode } = await apiGet("/api/filter");
  currentFilter = mode;

  const radios = {
    red: document.getElementById("filter-red"),
    yellow: document.getElementById("filter-yellow"),
    green: document.getElementById("filter-green"),
  };
  radios[mode].checked = true;

  applyTierFilter(mode);

  Object.entries(radios).forEach(([tier, radio]) => {
    radio.addEventListener("change", async () => {
      if (!radio.checked) return;
      currentFilter = tier;
      await apiPost("/api/filter", { mode: tier });
      applyTierFilter(tier);
      applyTabFilter(tier);
    });
  });
}

// Úrovně jsou kumulativní: začátečník (green) vidí jen zelené, pokročilý
// (yellow) vidí zelené + žluté, expert (red) vidí úplně vše.
const LEVEL_INCLUDES = {
  green: ["green"],
  yellow: ["green", "yellow"],
  red: ["green", "yellow", "red"],
};

function applyTierFilter(mode) {
  const visibleTiers = LEVEL_INCLUDES[mode] || LEVEL_INCLUDES.red;
  document.querySelectorAll(".category").forEach((catDiv) => {
    const visible = visibleTiers.includes(catDiv.dataset.tier);
    catDiv.classList.toggle("category-hidden", !visible);
  });
}

async function checkForUpdate() {
  const result = await apiPost("/api/check-update");
  const banner = document.getElementById("update-banner");
  if (result.status === "no_internet_no_local") {
    banner.textContent = UI.banner_no_internet;
    banner.classList.remove("hidden");
  } else if (result.status === "first_download_needed") {
    banner.textContent = UI.banner_first_download;
    banner.classList.remove("hidden");
    await apiPost("/api/download-update");
    banner.classList.add("hidden");
  } else if (result.status === "update_available") {
    // fork 修复: 原实现把"下载更新"按钮塞进 init 主链 await, 网络慢时
    // 整个界面卡死在"正在加载车辆..."数分钟. 现在界面照常先加载,
    // 更新横幅按钮点击后在后台下载, 完成后自动刷新车辆列表.
    banner.innerHTML = UI.banner_update_available;
    const btn = document.createElement("button");
    btn.textContent = UI.btn_update;
    btn.addEventListener("click", async () => {
      btn.disabled = true;
      banner.textContent = UI.banner_downloading_update;
      banner.classList.remove("hidden");
      try {
        await apiPost("/api/download-update");
        banner.classList.add("hidden");
        await loadVehicleList();
      } catch (e) {
        banner.textContent = "更新下载失败 (网络问题?), 现有本地版本仍可正常使用。";
        btn.disabled = false;
      }
    });
    banner.appendChild(btn);
  }
}

async function loadVehicleList() {
  const data = await apiGet("/api/vehicles");
  const select = document.getElementById("vehicle-select");
  select.innerHTML = "";
  if (data.error) {
    select.innerHTML = `<option>${data.error}</option>`;
    return;
  }
  let activeOption = null;
  let currentGroup = null;
  let currentOptgroup = null;

  data.vehicles.forEach((v) => {
    if (v.category !== currentGroup) {
      currentGroup = v.category;
      currentOptgroup = document.createElement("optgroup");
      currentOptgroup.label = v.category;
      select.appendChild(currentOptgroup);
    }
    const opt = document.createElement("option");
    opt.value = v.filename;
    opt.textContent = v.name;
    if (v.active) activeOption = opt;
    currentOptgroup.appendChild(opt);
  });

  if (activeOption) activeOption.selected = true;
  await selectVehicle(select.value);
}

async function selectVehicle(filename) {
  const data = await apiPost("/api/select-vehicle", { filename });
  if (data.error) {
    document.getElementById("categories").innerHTML = `<p>${data.error}</p>`;
    return;
  }
  renderCategories(data);
}

function setupToolbarEvents() {
  document.getElementById("vehicle-select").addEventListener("change", (e) => {
    selectVehicle(e.target.value);
  });
  document.getElementById("language-button").addEventListener("click", () => {
    document.getElementById("language-overlay").classList.remove("hidden");
  });
}

async function refreshCurrentView() {
  if (currentTab === "vehicle") {
    await selectVehicle(document.getElementById("vehicle-select").value);
  } else {
    const data = await apiPost("/api/select-settings-file", { key: currentTab });
    renderCategories(data);
  }
}

function renderInfoTable(entries, title, hint, valueKey) {
  const wrap = document.getElementById("channel-map");
  if (!entries.length) {
    wrap.classList.add("hidden");
    wrap.innerHTML = "";
    return;
  }

  wrap.classList.remove("hidden");
  wrap.innerHTML = "";

  const titleEl = document.createElement("div");
  titleEl.className = "channel-map-title";
  titleEl.textContent = title;
  wrap.appendChild(titleEl);

  const hintEl = document.createElement("div");
  hintEl.className = "channel-map-hint";
  hintEl.textContent = hint;
  wrap.appendChild(hintEl);

  const table = document.createElement("div");
  table.className = "channel-map-table";
  entries.forEach((entry) => {
    const item = document.createElement("div");
    item.className = "channel-map-item" + (entry.unused ? " unused" : "");

    const num = document.createElement("span");
    num.className = "channel-map-number";
    num.textContent = entry.unused ? "-" : entry[valueKey];
    item.appendChild(num);

    const fn = document.createElement("span");
    fn.className = "channel-map-function";
    fn.textContent = entry.unused ? `${entry.function} ${UI.unused_suffix}` : entry.function;
    item.appendChild(fn);

    table.appendChild(item);
  });
  wrap.appendChild(table);
}

function renderChannelMap(entries) {
  renderInfoTable(
    entries,
    UI.channel_map_title,
    UI.channel_map_hint,
    "channel"
  );
}

function renderLightPinMap(entries) {
  renderInfoTable(
    entries,
    UI.light_map_title,
    UI.light_map_hint,
    "pin"
  );
}

function makeAutoZeroBulkOffButton(allParams) {
  const wrap = document.createElement("div");
  wrap.className = "param-row";
  wrap.style.background = "transparent";

  const label = document.createElement("span");
  label.className = "param-label";
  label.textContent = UI.autozero_bulk_label;
  wrap.appendChild(label);

  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "secondary-button";
  btn.textContent = UI.autozero_bulk_btn;
  btn.addEventListener("click", async () => {
    const targets = allParams.filter(
      (p) => p.name && p.name.startsWith("channelAutoZero[") && p.value === "true"
    );
    for (const p of targets) {
      await apiPost("/api/param", { index: p.index, value: "false" });
    }
    markUnsaved();
    await refreshCurrentView();
  });
  wrap.appendChild(btn);

  return wrap;
}

function renderChannelCalibration(entries) {
  const wrap = document.getElementById("channel-cal");
  if (!wrap) return;
  if (!entries.length) {
    wrap.classList.add("hidden");
    wrap.innerHTML = "";
    return;
  }
  wrap.classList.remove("hidden");
  wrap.innerHTML = "";

  const titleEl = document.createElement("div");
  titleEl.className = "channel-map-title";
  titleEl.textContent = UI.cal_title;
  wrap.appendChild(titleEl);

  const hintEl = document.createElement("div");
  hintEl.className = "channel-map-hint";
  hintEl.textContent = UI.cal_hint;
  wrap.appendChild(hintEl);

  const table = document.createElement("div");
  table.className = "channel-cal-table";

  const head = document.createElement("div");
  head.className = "channel-cal-row channel-cal-head";
  [UI.cal_col_channel, UI.cal_col_function, UI.cal_col_reversed, UI.cal_col_autozero].forEach((h) => {
    const c = document.createElement("span");
    c.textContent = h;
    head.appendChild(c);
  });
  table.appendChild(head);

  entries.forEach((e) => {
    const row = document.createElement("div");
    row.className = "channel-cal-row";

    const ch = document.createElement("span");
    ch.textContent = e.ch;
    row.appendChild(ch);

    const fn = document.createElement("span");
    fn.textContent = e.function || "-";
    if (!e.function) fn.classList.add("unused");
    row.appendChild(fn);

    const mkToggle = (checked, paramIndex) => {
      const lab = document.createElement("span");
      lab.className = "channel-cal-toggle";
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = !!checked;
      cb.disabled = paramIndex === undefined || paramIndex === null;
      cb.addEventListener("change", async () => {
        await apiPost("/api/param", { index: paramIndex, value: cb.checked ? "true" : "false" });
        markUnsaved();
      });
      lab.appendChild(cb);
      return lab;
    };

    row.appendChild(mkToggle(e.reversed, e.channelReversedIndex));
    row.appendChild(mkToggle(e.autoZero, e.channelAutoZeroIndex));

    table.appendChild(row);
  });

  wrap.appendChild(table);

  // fork: 摇杆操作语义速查表 (以 Flysky FS-i6X 类 profile 为例)
  const sem = document.createElement("details");
  sem.className = "cal-semantics";
  const semTitle = document.createElement("summary");
  semTitle.textContent = UI.cal_sem_title;
  sem.appendChild(semTitle);
  const semHint = document.createElement("p");
  semHint.style.fontSize = "12px";
  semHint.style.color = "var(--text-muted)";
  semHint.style.margin = "6px 0";
  semHint.textContent = UI.cal_sem_hint;
  sem.appendChild(semHint);
  const semTable = document.createElement("div");
  semTable.className = "cal-sem-table";
  const SEM_ROWS = [
    [UI.cal_sem_col_op, UI.cal_sem_col_dr100, UI.cal_sem_col_dr75],
    ["FUNCTION_R " + UI.cal_sem_hold + "↑", "远/近光切换", "灯光状态上翻"],
    ["FUNCTION_R " + UI.cal_sem_hold + "↓", "音量切换", "发动机开/关"],
    ["FUNCTION_R " + UI.cal_sem_momentary + "↑", "大灯闪灯", "大灯闪灯"],
    ["FUNCTION_R " + UI.cal_sem_momentary + "↓", "Jake 刹车", "Jake 刹车"],
    ["FUNCTION_L " + UI.cal_sem_hold + "←", "左转向灯", "双闪"],
    ["FUNCTION_L " + UI.cal_sem_hold + "→", "右转向灯", "5th wheel 解锁*"],
  ];
  SEM_ROWS.forEach((r, ri) => {
    const row = document.createElement("div");
    row.className = "cal-sem-row" + (ri === 0 ? " cal-sem-head" : "");
    r.forEach((cell) => {
      const c = document.createElement("span");
      c.textContent = cell;
      row.appendChild(c);
    });
    semTable.appendChild(row);
  });
  sem.appendChild(semTable);
  const note = document.createElement("p");
  note.style.fontSize = "11px";
  note.style.color = "var(--text-muted)";
  note.textContent = "* PWM模式不可用; 具体功能以当前车辆配置为准";
  sem.appendChild(note);
  wrap.appendChild(sem);
}

function renderDashBoardSettings(dash) {
  const wrap = document.getElementById("dash-settings");
  if (!wrap) return;
  wrap.innerHTML = "";

  // 非仪表盘卡片: dash === null 表示"该卡片不存在此区块"; undefined 同样隐藏
  if (currentTab !== "dashboard") {
    wrap.classList.add("hidden");
    return;
  }
  wrap.classList.remove("hidden");

  const title = document.createElement("div");
  title.className = "channel-map-title";
  title.textContent = UI.dashboard_title;
  wrap.appendChild(title);

  if (!dash) {
    const miss = document.createElement("div");
    miss.className = "channel-map-hint";
    miss.textContent = UI.dashboard_missing;
    wrap.appendChild(miss);
    return;
  }

  const hint = document.createElement("div");
  hint.className = "channel-map-hint";
  hint.textContent = UI.dashboard_hint;
  wrap.appendChild(hint);

  dash.params.forEach((param) => {
    const row = document.createElement("div");
    row.className = "param-row";

    const labelWrap = document.createElement("div");
    labelWrap.style.flex = "1";
    labelWrap.style.minWidth = "200px";
    const labelEl = document.createElement("span");
    labelEl.className = "param-label";
    labelEl.textContent = param.label;
    labelWrap.appendChild(labelEl);
    if (param.comment) {
      const expl = document.createElement("span");
      expl.className = "param-explanation";
      expl.textContent = param.comment;
      labelWrap.appendChild(expl);
    }
    row.appendChild(labelWrap);

    if (param.kind === "style_select") {
      const sel = document.createElement("select");
      sel.style.width = "220px";
      const SOPTS = [
        ["standard", "标准表盘 (Gamadril)"],
        ["frevic", "Frevic 表盘 (双圆环)"],
      ];
      SOPTS.forEach(([v, txt]) => {
        const o = document.createElement("option");
        o.value = v;
        o.textContent = txt;
        if (param.value === v) o.selected = true;
        sel.appendChild(o);
      });
      sel.addEventListener("change", async () => {
        const res = await apiPost("/api/dash-param", { name: param.name, value: sel.value });
        if (res.error) alert(res.error);
        else flashSaved();
      });
      row.appendChild(sel);
    } else if (param.kind === "logo_select") {
      const sel = document.createElement("select");
      sel.style.width = "220px";
      const OPTS = [
        ["0", "无开机画面"],
        ["1", "JY → MAN (私有皮肤)"],
        ["2", "TheDIYGuy999"],
        ["3", "斯堪尼亚 Scania"],
        ["4", "奔驰 Benz (私有皮肤)"],
        ["5", "Frevic"],
      ];
      OPTS.forEach(([v, txt]) => {
        const o = document.createElement("option");
        o.value = v;
        o.textContent = txt;
        if (param.value === v) o.selected = true;
        sel.appendChild(o);
      });
      sel.addEventListener("change", async () => {
        const res = await apiPost("/api/dash-param", { name: param.name, value: sel.value });
        if (res.error) alert(res.error);
        else flashSaved();
      });
      row.appendChild(sel);
    } else if (param.kind === "boolean_value") {
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = param.value === "true";
      cb.addEventListener("change", async () => {
        const res = await apiPost("/api/dash-param", { name: param.name, value: cb.checked ? "true" : "false" });
        if (res.error) alert(res.error);
        flashSaved();
      });
      row.appendChild(cb);
    } else {
      const input = document.createElement("input");
      input.type = "number";
      input.value = param.value;
      input.style.width = "100px";
      input.addEventListener("change", async () => {
        const res = await apiPost("/api/dash-param", { name: param.name, value: input.value });
        if (res.error) {
          alert(res.error);
          input.value = param.value;
          return;
        }
        flashSaved();
      });
      row.appendChild(input);
    }
    wrap.appendChild(row);
  });

  // 色彩顺序 (BGR/RGB 构建环境)
  const envRow = document.createElement("div");
  envRow.className = "param-row";
  const envLabel = document.createElement("span");
  envLabel.className = "param-label";
  envLabel.textContent = UI.dashboard_bgr;
  envRow.appendChild(envLabel);
  const envSel = document.createElement("select");
  envSel.style.width = "220px";
  [
    { v: "bgr", t: UI.dashboard_bgr_bgr },
    { v: "rgb", t: UI.dashboard_bgr_rgb },
  ].forEach((o) => {
    const opt = document.createElement("option");
    opt.value = o.v;
    opt.textContent = o.t;
    if (dash.bgrEnv === o.v) opt.selected = true;
    envSel.appendChild(opt);
  });
  envSel.addEventListener("change", async () => {
    const res = await apiPost("/api/dash-env", { env: envSel.value });
    if (res.error) alert(res.error);
    flashSaved();
  });
  envRow.appendChild(envSel);
  wrap.appendChild(envRow);

  // ---- 皮肤选择 (私有定制) ----
  if (dash.skins && dash.skins.length > 1) {
    const skinRow = document.createElement("div");
    skinRow.className = "param-row";
    const skinLabel = document.createElement("span");
    skinLabel.className = "param-label";
    skinLabel.textContent = UI.dash_skin;
    skinRow.appendChild(skinLabel);
    const skinSel = document.createElement("select");
    skinSel.style.width = "220px";
    dash.skins.forEach((sk) => {
      const o = document.createElement("option");
      o.value = sk.name;
      o.textContent = sk.name;
      if (dash.currentSkin === sk.name) o.selected = true;
      skinSel.appendChild(o);
    });
    skinRow.appendChild(skinSel);
    const skinBtn = document.createElement("button");
    skinBtn.className = "secondary-button";
    skinBtn.textContent = UI.dash_skin_apply;
    skinBtn.addEventListener("click", async () => {
      const res = await apiPost("/api/skin/apply", { name: skinSel.value });
      if (res.error) alert(res.error);
      else alert(UI.dash_skin_applied);
    });
    skinRow.appendChild(skinBtn);
    wrap.appendChild(skinRow);
  }

  // ---- MAC 配对工具 ----
  const macSec = document.createElement("div");
  macSec.style.marginTop = "12px";
  macSec.style.paddingTop = "10px";
  macSec.style.borderTop = "1px dashed #999";
  const macTitle = document.createElement("div");
  macTitle.style.fontWeight = "600";
  macTitle.style.fontSize = "13px";
  macTitle.textContent = UI.dash_mac_title;
  macSec.appendChild(macTitle);
  const macHint = document.createElement("p");
  macHint.style.fontSize = "12px";
  macHint.style.color = "var(--text-muted)";
  macHint.textContent = UI.dash_mac_hint;
  macSec.appendChild(macHint);

  const curRow = document.createElement("div");
  curRow.style.fontSize = "12px";
  curRow.style.margin = "4px 0";
  curRow.textContent = `${UI.dash_mac_current}: ${dash.pairedMac || "-"}`;
  macSec.appendChild(curRow);

  const macRow = document.createElement("div");
  macRow.style.display = "flex";
  macRow.style.gap = "8px";
  macRow.style.alignItems = "center";
  const macPort = document.createElement("input");
  macPort.type = "text";
  macPort.placeholder = "COM6";
  macPort.style.width = "70px";
  macRow.appendChild(macPort);
  const readBtn = document.createElement("button");
  readBtn.className = "secondary-button";
  readBtn.textContent = UI.dash_mac_read;
  macRow.appendChild(readBtn);
  const macShow = document.createElement("span");
  macShow.style.fontSize = "13px";
  macShow.style.fontWeight = "600";
  macRow.appendChild(macShow);
  const writeBtn = document.createElement("button");
  writeBtn.className = "primary-button";
  writeBtn.textContent = UI.dash_mac_write;
  writeBtn.disabled = true;
  macRow.appendChild(writeBtn);
  macSec.appendChild(macRow);
  wrap.appendChild(macSec);

  let readMac = "";
  readBtn.addEventListener("click", async () => {
    readBtn.disabled = true;
    macShow.textContent = "...";
    const res = await apiPost("/api/mac-read/start", { port: macPort.value.trim() });
    if (res.error) {
      alert(res.error);
      readBtn.disabled = false;
      macShow.textContent = "";
      return;
    }
    const jid = res.jobId;
    const timer = setInterval(async () => {
      const st = await apiGet(`/api/mac-read/${jid}`);
      if (st.error || st.status !== "running") {
        clearInterval(timer);
        readBtn.disabled = false;
        if (st.mac) {
          readMac = st.mac;
          macShow.textContent = st.mac;
          writeBtn.disabled = false;
        } else {
          macShow.textContent = "";
          alert((st.lines || []).slice(-1)[0] || "read failed");
        }
      }
    }, 1000);
  });

  writeBtn.addEventListener("click", async () => {
    const res = await apiPost("/api/mac-write", { mac: readMac });
    if (res.error) alert(res.error);
    else alert(res.hint || "OK");
  });

  // ---- 副板接线图 ----
  const wir = document.createElement("details");
  wir.style.marginTop = "12px";
  const wirSum = document.createElement("summary");
  wirSum.style.fontWeight = "600";
  wirSum.style.fontSize = "13px";
  wirSum.textContent = UI.wiring_title;
  wir.appendChild(wirSum);
  const wirBody = document.createElement("div");
  wirBody.style.fontSize = "12px";
  wirBody.style.margin = "6px 0";
  const rows = [
    ["SCL", "I/O18"], ["SDI (MOSI)", "I/O23"], ["RES", "I/O21"], ["DC", "I/O19"],
    ["CS", "GND"], ["VCC", "5V (VIN)"], ["GND", "GND"], ["BLK", "3V3"],
  ];
  let html = "<table style='border-collapse:collapse'>" +
    `<tr><td colspan='2' style='padding:4px 10px;font-weight:600'>${UI.wiring_main}</td></tr>`;
  rows.forEach(([a, b]) => {
    html += `<tr><td style='padding:2px 10px;border:1px solid #999'>${UI.wiring_screen} ${a}</td>` +
            `<td style='padding:2px 10px;border:1px solid #999'>${UI.wiring_board} ${b}</td></tr>`;
  });
  html += `</table><p style='margin-top:8px;color:var(--text-muted)'>${UI.wiring_note}</p>`;
  html += `<p style='color:var(--text-muted)'>${UI.wiring_note2}</p>`;
  wirBody.innerHTML = html;
  wir.appendChild(wirBody);
  wrap.appendChild(wir);
}

function renderCategories(data) {
  renderChannelMap(data.channelMap || []);
  renderChannelCalibration(data.channelCalibration || []);
  renderDashBoardSettings(data.dashBoardSettings);
  if (data.lightPinMap) {
    renderLightPinMap(data.lightPinMap);
  }

  const container = document.getElementById("categories");
  container.innerHTML = "";

  data.categories.forEach((cat) => {
    const [bg, text] = TIER_COLORS[cat.tier] || TIER_COLORS.yellow;

    const catDiv = document.createElement("div");
    catDiv.className = "category";
    catDiv.dataset.tier = cat.tier;

    const header = document.createElement("button");
    header.className = "category-header";
    header.style.background = bg;
    header.style.color = text;

    const headerLabel = document.createElement("span");
    headerLabel.textContent = cat.name;
    header.appendChild(headerLabel);

    const headerTools = document.createElement("span");
    headerTools.className = "category-header-tools";
    ["green", "yellow", "red"].forEach((tier) => {
      const dot = document.createElement("button");
      dot.type = "button";
      dot.className = `tier-dot dot-${tier}${cat.tier === tier ? " selected" : ""}`;
      dot.title = `${UI.cat_tier_prefix} ${tier}`;
      dot.addEventListener("click", async (e) => {
        e.stopPropagation();
        await apiPost("/api/debug/set-category-tier", { key: cat.categoryKey, tier });
        flashSaved();
        await refreshCurrentView();
      });
      headerTools.appendChild(dot);
    });
    const catNoteInput = makeNoteInput("category", cat.categoryKey, cat.note);
    headerTools.appendChild(catNoteInput);
    header.appendChild(headerTools);

    const chevron = document.createElement("span");
    chevron.className = "chevron";
    chevron.innerHTML = cat.autoExpand ? "&#9662;" : "&#9656;";
    header.appendChild(chevron);

    const body = document.createElement("div");
    body.className = cat.autoExpand ? "category-body" : "category-body collapsed";

    header.addEventListener("click", () => {
      const collapsed = body.classList.toggle("collapsed");
      chevron.innerHTML = collapsed ? "&#9656;" : "&#9662;";
    });

    let autoZeroBulkAdded = false;
    cat.params.forEach((param) => {
      if (param.name && param.name.startsWith("channelAutoZero[") && !autoZeroBulkAdded) {
        autoZeroBulkAdded = true;
        body.appendChild(makeAutoZeroBulkOffButton(cat.params));
      }
      body.appendChild(renderParamRow(param));
    });

    catDiv.appendChild(header);
    catDiv.appendChild(body);
    container.appendChild(catDiv);
  });

  applyTierFilter(currentFilter);
}

function renderParamRow(param) {
  const row = document.createElement("div");
  row.className = `param-row tier-${param.tier || "yellow"}`;
  row.dataset.tier = param.tier || "yellow";

  const labelWrap = document.createElement("div");
  labelWrap.style.flex = "1";
  labelWrap.style.minWidth = "200px";
  const labelEl = document.createElement("span");
  labelEl.className = "param-label";
  labelEl.textContent = param.label;
  labelWrap.appendChild(labelEl);
  if (param.explanation) {
    const expl = document.createElement("span");
    expl.className = "param-explanation";
    expl.textContent = param.explanation;
    labelWrap.appendChild(expl);
  }
  row.appendChild(labelWrap);

  if (param.kind === "flag" || param.kind === "boolean_value") {
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = param.kind === "flag" ? param.active : param.value === "true";
    checkbox.addEventListener("change", async () => {
      if (param.kind === "flag") {
        await apiPost("/api/param", { index: param.index, active: checkbox.checked });
      } else {
        await apiPost("/api/param", { index: param.index, value: checkbox.checked ? "true" : "false" });
      }
      markUnsaved();
    });
    row.appendChild(checkbox);
  } else if (param.kind === "percentage_slider") {
    const slider = document.createElement("input");
    slider.type = "range";
    slider.min = "0";
    slider.max = "300";
    slider.step = "1";
    slider.value = param.value;
    const readout = document.createElement("span");
    readout.className = "param-value-readout";
    readout.textContent = param.value;
    slider.addEventListener("input", () => { readout.textContent = slider.value; });
    slider.addEventListener("change", async () => {
      await apiPost("/api/param", { index: param.index, value: slider.value });
      markUnsaved();
    });
    row.appendChild(slider);
    row.appendChild(readout);
  } else if (param.kind === "number_input") {
    const input = document.createElement("input");
    input.type = "number";
    input.value = param.value;
    input.style.width = "100px";
    input.addEventListener("change", async () => {
      await apiPost("/api/param", { index: param.index, value: input.value });
      markUnsaved();
    });
    row.appendChild(input);
  } else if (param.kind === "array" || param.kind === "string") {
    const input = document.createElement("input");
    input.type = "text";
    input.value = param.value;
    input.style.width = "260px";
    input.addEventListener("change", async () => {
      await apiPost("/api/param", { index: param.index, value: input.value });
      markUnsaved();
    });
    row.appendChild(input);
  } else if (param.kind === "flag_choice") {
    const select = document.createElement("select");
    select.style.width = "260px";
    param.options.forEach((opt) => {
      const optEl = document.createElement("option");
      optEl.value = opt.name;
      optEl.textContent = opt.description || opt.name;
      if (opt.active) optEl.selected = true;
      select.appendChild(optEl);
    });
    select.addEventListener("change", async () => {
      await apiPost("/api/param", { index: param.index, choice: select.value });
      markUnsaved();
      const refreshed = await apiGet("/api/params");
      renderCategories(refreshed);
    });
    row.appendChild(select);
  } else if (param.kind === "sound_choice") {
    const select = document.createElement("select");
    select.style.width = "220px";
    param.options.forEach((opt) => {
      const optEl = document.createElement("option");
      optEl.value = opt.filename;
      optEl.textContent = opt.description || opt.filename.replace(/\.h$/, "");
      if (opt.active) optEl.selected = true;
      select.appendChild(optEl);
    });
    select.addEventListener("change", async () => {
      await apiPost("/api/param", { index: param.index, filename: select.value });
      markUnsaved();
    });

    const playButton = document.createElement("button");
    playButton.className = "play-button";
    playButton.textContent = "▶ 试听";
    playButton.addEventListener("click", () => {
      const player = document.getElementById("sound-player");
      player.src = `/api/sound/${select.value}`;
      player.play();
    });

    row.appendChild(select);
    row.appendChild(playButton);
  }

  if (param.tierKey !== undefined) {
    row.appendChild(
      makeTierDots(param.tierKey, async () => {
        await refreshCurrentView();
      })
    );
    const noteInput = makeNoteInput("param", param.tierKey, param.note);
    row.appendChild(noteInput);
  }

  return row;
}

function markUnsaved() {
  document.getElementById("save-status").textContent = UI.unsaved;
}

function setupBottomBar() {
  document.getElementById("save-button").addEventListener("click", async () => {
    await apiPost("/api/save");
    document.getElementById("save-status").textContent = UI.saved;
    setTimeout(() => { document.getElementById("save-status").textContent = ""; }, 2000);
  });

  document.getElementById("upload-button").addEventListener("click", async () => {
    await apiPost("/api/save");
    const logPanel = document.getElementById("upload-log");
    const logContent = document.getElementById("upload-log-content");
    logContent.textContent = "";
    logPanel.classList.remove("hidden");

    const targetSel = document.getElementById("upload-target");
    const target = targetSel ? targetSel.value : "main";
    const { jobId } = await apiPost("/api/upload", { target });
    uploadJobId = jobId;
    let since = 0;
    if (uploadPollTimer) clearInterval(uploadPollTimer);
    uploadPollTimer = setInterval(async () => {
      const poll = await apiGet(`/api/job/${uploadJobId}?since=${since}`);
      since = poll.total;
      if (poll.lines.length) {
        logContent.textContent += poll.lines.join("\n") + "\n";
        logContent.scrollTop = logContent.scrollHeight;
      }
      if (poll.status !== "running") {
        clearInterval(uploadPollTimer);
      }
    }, 800);
  });
}

function setupMonitorOverlay() {
  const overlay = document.getElementById("monitor-overlay");
  const logContent = document.getElementById("monitor-log-content");

  document.getElementById("monitor-button").addEventListener("click", async () => {
    overlay.classList.remove("hidden");
    logContent.textContent = "";
    const { jobId } = await apiPost("/api/monitor/start");
    monitorJobId = jobId;
    let since = 0;
    if (monitorPollTimer) clearInterval(monitorPollTimer);
    monitorPollTimer = setInterval(async () => {
      const poll = await apiGet(`/api/job/${monitorJobId}?since=${since}`);
      since = poll.total;
      if (poll.lines.length) {
        logContent.textContent += poll.lines.join("\n") + "\n";
        logContent.scrollTop = logContent.scrollHeight;
      }
      if (poll.status !== "running") {
        clearInterval(monitorPollTimer);
      }
    }, 500);
  });

  document.getElementById("monitor-close").addEventListener("click", async () => {
    if (monitorPollTimer) clearInterval(monitorPollTimer);
    if (monitorJobId) {
      await apiPost("/api/monitor/stop", { jobId: monitorJobId });
    }
    overlay.classList.add("hidden");
  });
}

init();
