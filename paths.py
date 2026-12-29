"""
Centrální definice všech cest používaných programem.

Struktura na disku uživatele:

~/TankSound_Configurator/
├── vendor_snapshot/      <- čistá, nedotčená kopie originálu z GitHubu
│   └── version.json      <- uložený commit hash + datum stažení
├── working_project/      <- pracovní kopie, do které se zapisují uživatelovy volby
└── config_profiles/
    └── settings.json     <- trvalá nastavení uživatele (jazyk atd.)
"""

from pathlib import Path

APP_DIR = Path.home() / "ESP32_Sound_Configurator"

VENDOR_SNAPSHOT_DIR = APP_DIR / "vendor_snapshot"
VENDOR_VERSION_FILE = VENDOR_SNAPSHOT_DIR / "version.json"

WORKING_PROJECT_DIR = APP_DIR / "working_project"

CONFIG_PROFILES_DIR = APP_DIR / "config_profiles"
SETTINGS_FILE = CONFIG_PROFILES_DIR / "settings.json"

# GitHub repozitář originálního projektu (výchozí; lze přepsat v nastavení -> settings.get_source_repo)
GITHUB_OWNER = "TheDIYGuy999"
GITHUB_REPO = "Rc_Engine_Sound_ESP32"
GITHUB_BRANCH = "master"


def repo_urls(owner: str = None, repo: str = None, branch: str = None) -> tuple[str, str]:
    """Vrátí (api_latest_commit_url, zip_url) pro zadanou (nebo uloženou) fork adresář."""
    if owner is None:
        # pozdní import: settings potrebuje paths, zabranime cyklickemu importu pri startu
        import settings as _settings
        src = _settings.get_source_repo()
        owner, repo, branch = src["owner"], src["repo"], src["branch"]
    api = f"https://api.github.com/repos/{owner}/{repo}/commits/{branch}"
    zip_url = f"https://codeload.github.com/{owner}/{repo}/zip/refs/heads/{branch}"
    return api, zip_url


GITHUB_API_LATEST_COMMIT = (
    f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/commits/{GITHUB_BRANCH}"
)
GITHUB_ZIP_URL = (
    f"https://codeload.github.com/{GITHUB_OWNER}/{GITHUB_REPO}/zip/refs/heads/{GITHUB_BRANCH}"
)


def ensure_directories() -> None:
    """Vytvoří všechny potřebné adresáře, pokud ještě neexistují."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    VENDOR_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    WORKING_PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PROFILES_DIR.mkdir(parents=True, exist_ok=True)
