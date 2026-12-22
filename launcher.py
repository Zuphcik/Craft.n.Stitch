import os
import re
import sys
import json
import math
import time
import uuid
import struct
import random
import shutil
import socket
import threading
import subprocess
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Tuple
import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk


APP_VERSION = "1.1.0"
APP_TITLE = "Craft & Stitch"
DEFAULT_DISCORD_CLIENT_ID = "1584916589092802594"


def resolve_root_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


@dataclass(frozen=True)
class AppPaths:
    root: str = field(default_factory=resolve_root_dir)

    # === PS3 (RPCS3) ===
    @property
    def ps3_emu_dir(self) -> str:
        return os.path.join(self.root, "eml")

    @property
    def ps3_emu_exe(self) -> str:
        return os.path.join(self.ps3_emu_dir, "rpcs3.exe")

    @property
    def ps3_cfg_dir(self) -> str:
        return os.path.join(self.ps3_emu_dir, "config")

    @property
    def ps3_cfg_file(self) -> str:
        nested = os.path.join(self.ps3_cfg_dir, "config.yml")
        return nested if os.path.exists(nested) else os.path.join(self.ps3_emu_dir, "config.yml")

    @property
    def ps3_game_dir(self) -> str:
        alt = os.path.join(self.root, "game_ps3")
        return alt if os.path.exists(alt) else os.path.join(self.root, "game")

    @property
    def ps3_hdd_game(self) -> str:
        return os.path.join(self.ps3_emu_dir, "dev_hdd0", "game")

    @property
    def ps3_dev_flash(self) -> str:
        return os.path.join(self.ps3_emu_dir, "dev_flash")

    @property
    def ps3_cache_dir(self) -> str:
        return os.path.join(self.ps3_emu_dir, "cache")

    @property
    def ps3_savedata(self) -> str:
        return os.path.join(self.ps3_emu_dir, "dev_hdd0", "home", "00000001", "savedata")

    # === PS4 (shadPS4) ===
    @property
    def ps4_emu_dir(self) -> str:
        return os.path.join(self.root, "eml_ps4")

    @property
    def ps4_emu_exe(self) -> str:
        return os.path.join(self.ps4_emu_dir, "shadps4.exe")

    @property
    def ps4_user_dir(self) -> str:
        return os.path.join(self.ps4_emu_dir, "user")

    @property
    def ps4_cfg_file(self) -> str:
        return os.path.join(self.ps4_user_dir, "config.toml")

    @property
    def ps4_game_dir(self) -> str:
        return os.path.join(self.root, "game_ps4")

    @property
    def ps4_savedata(self) -> str:
        return os.path.join(self.ps4_user_dir, "savedata")

    # === Общие пути ===
    @property
    def marker_file(self) -> str:
        return os.path.join(self.ps3_cfg_dir, ".setup_done")

    @property
    def prefs_file(self) -> str:
        return os.path.join(self.ps3_cfg_dir, "launcher_prefs.json")

    @property
    def local_rpcn(self) -> str:
        return os.path.join(self.root, "rpcn.yml")

    @property
    def emu_rpcn(self) -> str:
        return os.path.join(self.ps3_cfg_dir, "rpcn.yml")

    @property
    def servers_dir(self) -> str:
        return os.path.join(self.root, "servers")

    @property
    def backups_dir(self) -> str:
        return os.path.join(self.root, "backups")

    @property
    def is_dev(self) -> bool:
        return (
            os.path.exists(os.path.join(self.root, "debug"))
            or os.path.exists(os.path.join(self.root, "debug.txt"))
        )


PATHS = AppPaths()
PS3_INPUT_GLOBAL_DIR = os.path.join(PATHS.ps3_cfg_dir, "input_configs", "global")
PS3_DEFAULT_PAD_FILE = os.path.join(PS3_INPUT_GLOBAL_DIR, "Default.yml")
PS3_GUI_INI_FILE = os.path.join(PATHS.ps3_emu_dir, "GuiConfigs", "CurrentSettings.ini")


@dataclass(frozen=True)
class LangSpec:
    code: str
    native_name: str
    ps3_name: str
    ps4_code: int


SUPPORTED_LANGUAGES: Dict[str, LangSpec] = {
    "RU": LangSpec("RU", "Русский", "Russian", 8),
    "EN": LangSpec("EN", "English", "English (US)", 1),
    "UK": LangSpec("UK", "Українська", "Russian", 8),
    "DE": LangSpec("DE", "Deutsch", "German", 3),
    "FR": LangSpec("FR", "Français", "French", 2),
    "ES": LangSpec("ES", "Español", "Spanish", 4),
    "PL": LangSpec("PL", "Polski", "Polish", 16),
    "JA": LangSpec("JA", "日本語", "Japanese", 0),
}


@dataclass
class UserPrefs:
    lang: str = "RU"
    platform: str = "PS3"
    theme_mode: str = "auto"
    rpcn_enabled: bool = True
    mouse_support: bool = True
    discord_rpc_enabled: bool = True
    discord_client_id: str = DEFAULT_DISCORD_CLIENT_ID
    server_preset: str = "Offline"
    custom_server_url: str = ""
    ps4_res_width: int = 1920
    ps4_res_height: int = 1080
    ps4_fullscreen: bool = True

    @classmethod
    def load(cls) -> "UserPrefs":
        if os.path.exists(PATHS.prefs_file):
            try:
                with open(PATHS.prefs_file, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                valid_keys = {k: v for k, v in raw.items() if k in cls.__dataclass_fields__}
                return cls(**valid_keys)
            except Exception:
                pass
        return cls()

    def save(self) -> None:
        try:
            os.makedirs(PATHS.ps3_cfg_dir, exist_ok=True)
            with open(PATHS.prefs_file, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, ensure_ascii=False, indent=2)
        except Exception:
            pass


@dataclass(frozen=True)
class ThemePalette:
    bg: str
    card: str
    panel: str
    btn: str
    hover: str
    accent: str
    particle: Optional[str]
    p_color: str


SEASON_PALETTES: Dict[str, ThemePalette] = {
    "winter": ThemePalette(
        bg="#091221", card="#112038", panel="#172b4a",
        btn="#0288d1", hover="#03a9f4", accent="#81d4fa",
        particle="❄", p_color="#e1f5fe"
    ),
    "spring": ThemePalette(
        bg="#1d1024", card="#2a1833", panel="#382045",
        btn="#d81b60", hover="#f06292", accent="#f8bbd0",
        particle="🌸", p_color="#fce4ec"
    ),
    "summer": ThemePalette(
        bg="#0b1f15", card="#122e20", panel="#193d2b",
        btn="#2e7d32", hover="#43a047", accent="#a5d6a7",
        particle="🍃", p_color="#c8e6c9"
    ),
    "autumn": ThemePalette(
        bg="#1f1109", card="#2e190d", panel="#3d2212",
        btn="#e65100", hover="#ff7043", accent="#ffcc80",
        particle="🍂", p_color="#ffe0b2"
    ),
    "default": ThemePalette(
        bg="#141416", card="#1f1f23", panel="#29292e",
        btn="#e65100", hover="#ff6d00", accent="#ffb74d",
        particle=None, p_color="#ffffff"
    ),
}


SERVER_URL_PRESETS: Dict[str, str] = {
    "Offline": "",
    "Beacon (LBP Union)": "https://lbpunion.com",
    "Bonsai (Refresh)": "https://littlebigrefresh.com",
    "Custom URL": "custom",
}


def detect_current_season() -> str:
    month = datetime.now().month
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"

LOCALES: Dict[str, Dict[str, Any]] = {
    "RU": {
        "title": "LBP3 4 PC — Лаунчер",
        "wizard_title": "Первоначальная настройка LBP3 4 PC",
        "wizard_sub": "Выберите язык, платформу, графику, управление мышью и завершите установку",
        "wizard_finish": "Завершить настройку и открыть лаунчер",
        "theme_auto": "Сезон (Авто)",
        "theme_off": "Обычная тема",
        "tab_play": "Главная",
        "tab_settings": "Графика и Сеть",
        "tab_tools": "Инструменты",
        "tab_dev": "Разработчик",
        "sub_ps3": "Портативная сборка PS3 (RPCS3)",
        "sub_ps4": "Портативная сборка PS4 (shadPS4)",
        "btn_play": "ИГРАТЬ",
        "status_ready_ps3": "PS3: Игра найдена и готова к запуску",
        "status_ready_ps4": "PS4: Игра найдена и готова к запуску",
        "status_no_game_ps3": "PS3: Игра не найдена в game/",
        "status_no_game_ps4": "PS4: Игра не найдена в game_ps4/",
        "status_no_emu_ps3": "PS3: Не найден eml/rpcs3.exe",
        "status_no_emu_ps4": "PS4: Не найден eml_ps4/shadps4.exe",
        "patch_ver": "Версия игры: ",
        "patch_base": "01.00 (Без обновлений)",
        "lbl_platform": "Платформа запуска:",
        "lbl_renderer": "Графический API (PS3):",
        "lbl_res": "Разрешение экрана:",
        "lbl_gfx": "Пресет графики (PS3):",
        "gfx_opts": ["Низкий (Без AA, AF 2x)", "Средний (Без AA, AF 8x)", "Высокий (Auto AA, AF 16x)"],
        "lbl_fps": "Лимит кадров (FPS):",
        "fps_opts": ["30 FPS (Правильная физика)", "Без ограничений (Off)"],
        "lbl_win": "Режим экрана:",
        "win_opts": ["На весь экран", "В окне"],
        "chk_mouse": "Управление мышью в редакторе и меню (ЛКМ — выбор, ПКМ — хвататься за блоки) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (показывать статус игры в Discord)",
        "lbl_srv_preset": "Сервер LittleBigPlanet 3 (PS3):",
        "ph_srv_url": "Вставьте URL сервера (например, https://lbpunion.com)",
        "btn_patch_eboot": "Пропатчить EBOOT.BIN",
        "btn_restore_eboot": "Вернуть оригинал",
        "msg_patch_ok": "EBOOT.BIN успешно пропатчен под адрес:\n",
        "msg_patch_enc": "Внимание: EBOOT.BIN зашифрован (SELF) или стандартные URL не найдены.\nИспользуйте внешний патчер (Union Patcher / Refresher) или положите готовый EBOOT.BIN в servers/.",
        "msg_eboot_restored": "Оригинальный EBOOT.BIN восстановлен из резервной копии!",
        "msg_no_bak": "Резервная копия EBOOT.BIN.orig_bak не найдена.",
        "chk_rpcn": "Включить сеть RPCN (PSN эмуляция для PS3)",
        "ph_user": "Логин RPCN (NPID)",
        "ph_pass": "Пароль RPCN",
        "btn_save_cfg": "Сохранить все настройки",
        "btn_reg_rpcn": "Регистрация RPCN в RPCS3",
        "msg_saved": "Настройки графики, мыши (PS3+PS4), Discord RPC и сети сохранены!",
        "msg_reg": "Откроется окно RPCS3.\nПерейдите в: Configuration -> RPCN -> Account -> Create Account.\nПосле регистрации закройте RPCS3.",
        "lbl_folders": "Быстрый доступ, диагностика и кэш:",
        "btn_open_game": "Папка с игрой",
        "btn_open_emu": "Папка эмулятора",
        "btn_open_emu_gui": "Открыть GUI эмулятора",
        "btn_health": "Проверка сборки",
        "btn_clear_cache": "Очистить кэш шейдеров",
        "msg_cache_ok": "Кэш шейдеров и логи очищены!",
        "lbl_pkg": "Установка обновлений и дополнений (.pkg):",
        "btn_pkg": "Выбрать папку с .pkg и установить по порядку",
        "msg_no_pkg": "В выбранной папке не найдено файлов .pkg!",
        "msg_pkg_done": "Установлено .pkg файлов: ",
        "lbl_saves_sec": "Менеджер сохранений и профиля Сэкбоя:",
        "btn_backup": "Создать резервную копию (Бэкап)",
        "btn_restore": "Восстановить выбранный бэкап",
        "btn_delete": "Сбросить профиль и сохранения",
        "msg_backup_ok": "Резервная копия создана:\n",
        "msg_no_saves": "Сохранения или профиль персонажа пока не найдены.",
        "msg_restore_ok": "Профиль и сохранения успешно восстановлены!",
        "msg_del_confirm": "Вы уверены, что хотите безвозвратно удалить ВСЕ сохранения и профиль персонажа?",
        "msg_del_ok": "Все сохранения и профиль удалены.",
        "dev_header": "Панель разработчика (обнаружен файл debug)",
        "dev_season_lbl": "Принудительный тест сезонов и анимаций:",
        "dev_btn_wizard": "Открыть Мастер установки (SetupWizard)",
        "dev_btn_rpcs3_dbg": "Включить вкладку Debug в RPCS3",
        "dev_btn_inspect": "Инспектор путей, мыши и EBOOT",
        "dev_btn_rpc_test": "Обновить статус Discord Rich Presence",
        "dev_rpcs3_dbg_ok": "Вкладка Debug включена в CurrentSettings.ini.",
        "err_title": "Ошибка",
        "ok_title": "Готово",
    },
    "EN": {
        "title": "LBP3 4 PC — Launcher",
        "wizard_title": "LBP3 4 PC — Initial Setup",
        "wizard_sub": "Choose language, platform, graphics, mouse controls, and complete setup",
        "wizard_finish": "Finish Setup & Open Launcher",
        "theme_auto": "Season (Auto)",
        "theme_off": "Default Theme",
        "tab_play": "Play",
        "tab_settings": "Graphics & Network",
        "tab_tools": "Tools",
        "tab_dev": "Developer",
        "sub_ps3": "Portable PS3 Edition (RPCS3)",
        "sub_ps4": "Portable PS4 Edition (shadPS4)",
        "btn_play": "PLAY",
        "status_ready_ps3": "PS3: Game found and ready to launch",
        "status_ready_ps4": "PS4: Game found and ready to launch",
        "status_no_game_ps3": "PS3: Game not found in game/",
        "status_no_game_ps4": "PS4: Game not found in game_ps4/",
        "status_no_emu_ps3": "PS3: eml/rpcs3.exe not found",
        "status_no_emu_ps4": "PS4: eml_ps4/shadps4.exe not found",
        "patch_ver": "Game Version: ",
        "patch_base": "01.00 (No updates)",
        "lbl_platform": "Target Platform:",
        "lbl_renderer": "Graphics API (PS3):",
        "lbl_res": "Screen Resolution:",
        "lbl_gfx": "Graphics Preset (PS3):",
        "gfx_opts": ["Low (No AA, AF 2x)", "Medium (No AA, AF 8x)", "High (Auto AA, AF 16x)"],
        "lbl_fps": "Frame Limit (FPS):",
        "fps_opts": ["30 FPS (Proper Physics)", "Unlimited (Off)"],
        "lbl_win": "Window Mode:",
        "win_opts": ["Fullscreen", "Windowed"],
        "chk_mouse": "Mouse control in Create Mode & Menus (LMB = Select, RMB = Grab blocks) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (display game status in Discord)",
        "lbl_srv_preset": "LittleBigPlanet 3 Server (PS3):",
        "ph_srv_url": "Paste server URL (e.g. https://lbpunion.com)",
        "btn_patch_eboot": "Patch EBOOT.BIN",
        "btn_restore_eboot": "Restore Original",
        "msg_patch_ok": "EBOOT.BIN successfully patched for URL:\n",
        "msg_patch_enc": "Notice: EBOOT.BIN is encrypted (SELF) or standard URLs were not found.\nUse an external patcher (Union Patcher / Refresher) or place pre-patched EBOOT.BIN in servers/.",
        "msg_eboot_restored": "Original EBOOT.BIN restored from backup!",
        "msg_no_bak": "Backup file EBOOT.BIN.orig_bak not found.",
        "chk_rpcn": "Enable RPCN Network (PSN Emulation for PS3)",
        "ph_user": "RPCN Username (NPID)",
        "ph_pass": "RPCN Password",
        "btn_save_cfg": "Save All Settings",
        "btn_reg_rpcn": "Register RPCN in RPCS3",
        "msg_saved": "Graphics, mouse (PS3+PS4), Discord RPC, and network settings saved!",
        "msg_reg": "RPCS3 will now open.\nGo to: Configuration -> RPCN -> Account -> Create Account.\nClose RPCS3 when finished.",
        "lbl_folders": "Quick Access, Diagnostics & Cache:",
        "btn_open_game": "Game Folder",
        "btn_open_emu": "Emulator Folder",
        "btn_open_emu_gui": "Open Emulator GUI",
        "btn_health": "Health Check",
        "btn_clear_cache": "Clear Shader Cache",
        "msg_cache_ok": "Shader cache and logs cleared!",
        "lbl_pkg": "Install Updates & DLC (.pkg):",
        "btn_pkg": "Select Folder with .pkg & Install in Order",
        "msg_no_pkg": "No .pkg files found in the selected folder!",
        "msg_pkg_done": "Installed .pkg files count: ",
        "lbl_saves_sec": "Sackboy Profile & Save Manager:",
        "btn_backup": "Create Save Backup",
        "btn_restore": "Restore Selected Backup",
        "btn_delete": "Reset Profile & All Saves",
        "msg_backup_ok": "Backup created:\n",
        "msg_no_saves": "Saves or character profile not found yet.",
        "msg_restore_ok": "Profile and saves restored successfully!",
        "msg_del_confirm": "Are you sure you want to permanently delete ALL saves and character profile?",
        "msg_del_ok": "All saves and profile deleted.",
        "dev_header": "Developer Panel (debug file detected)",
        "dev_season_lbl": "Force Season & Animation Preview:",
        "dev_btn_wizard": "Open Setup Wizard",
        "dev_btn_rpcs3_dbg": "Enable Debug Tab in RPCS3",
        "dev_btn_inspect": "Inspect Paths, Mouse & EBOOT",
        "dev_btn_rpc_test": "Force Update Discord Rich Presence",
        "dev_rpcs3_dbg_ok": "Debug tab enabled in CurrentSettings.ini.",
        "err_title": "Error",
        "ok_title": "Done",
    },

    "UK": {
        "title": "LBP3 4 PC — Лаунчер",
        "wizard_title": "Початкове налаштування LBP3 4 PC",
        "wizard_sub": "Оберіть мову, платформу, графіку, керування мишею та завершіть встановлення",
        "wizard_finish": "Завершити налаштування та відкрити лаунчер",
        "theme_auto": "Сезон (Авто)",
        "theme_off": "Звичайна тема",
        "tab_play": "Головна",
        "tab_settings": "Графіка та Мережа",
        "tab_tools": "Інструменти",
        "tab_dev": "Розробник",
        "sub_ps3": "Портативна збірка PS3 (RPCS3)",
        "sub_ps4": "Портативна збірка PS4 (shadPS4)",
        "btn_play": "ГРАТИ",
        "status_ready_ps3": "PS3: Гру знайдено та готово до запуску",
        "status_ready_ps4": "PS4: Гру знайдено та готово до запуску",
        "status_no_game_ps3": "PS3: Гру не знайдено в папці game/",
        "status_no_game_ps4": "PS4: Гру не знайдено в папці game_ps4/",
        "status_no_emu_ps3": "PS3: Не знайдено eml/rpcs3.exe",
        "status_no_emu_ps4": "PS4: Не знайдено eml_ps4/shadps4.exe",
        "patch_ver": "Версія гри: ",
        "patch_base": "01.00 (Без оновлень)",
        "lbl_platform": "Платформа запуску:",
        "lbl_renderer": "Графічний API (PS3):",
        "lbl_res": "Роздільна здатність:",
        "lbl_gfx": "Пресет графіки (PS3):",
        "gfx_opts": ["Низький (Без AA, AF 2x)", "Середній (Без AA, AF 8x)", "Високий (Auto AA, AF 16x)"],
        "lbl_fps": "Ліміт кадрів (FPS):",
        "fps_opts": ["30 FPS (Правильна фізика)", "Без обмежень (Off)"],
        "lbl_win": "Режим екрана:",
        "win_opts": ["На весь екран", "У вікні"],
        "chk_mouse": "Керування мишею в редакторі та меню (ЛКМ — вибір, ПКМ — хапатися за блоки) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (показувати статус гри в Discord)",
        "lbl_srv_preset": "Сервер LittleBigPlanet 3 (PS3):",
        "ph_srv_url": "Вставте URL сервера (наприклад, https://lbpunion.com)",
        "btn_patch_eboot": "Пропатчити EBOOT.BIN",
        "btn_restore_eboot": "Повернути оригінал",
        "msg_patch_ok": "EBOOT.BIN успішно пропатчено під адресу:\n",
        "msg_patch_enc": "Увага: EBOOT.BIN зашифровано (SELF) або стандартні URL не знайдено.\nВикористовуйте зовнішній патчер або покладіть готовий EBOOT.BIN у servers/.",
        "msg_eboot_restored": "Оригінальний EBOOT.BIN відновлено з резервної копії!",
        "msg_no_bak": "Резервну копію EBOOT.BIN.orig_bak не знайдено.",
        "chk_rpcn": "Увімкнути мережу RPCN (PSN емуляція для PS3)",
        "ph_user": "Логін RPCN (NPID)",
        "ph_pass": "Пароль RPCN",
        "btn_save_cfg": "Зберегти всі налаштування",
        "btn_reg_rpcn": "Реєстрація RPCN в RPCS3",
        "msg_saved": "Налаштування графіки, миші (PS3+PS4), Discord RPC та мережі збережено!",
        "msg_reg": "Відкриється вікно RPCS3.\nПерейдіть у: Configuration -> RPCN -> Account -> Create Account.\nПісля реєстрації закрийте RPCS3.",
        "lbl_folders": "Швидкий доступ, діагностика та кеш:",
        "btn_open_game": "Папка з грою",
        "btn_open_emu": "Папка емулятора",
        "btn_open_emu_gui": "Відкрити GUI емулятора",
        "btn_health": "Перевірка збірки",
        "btn_clear_cache": "Очистити кеш шейдерів",
        "msg_cache_ok": "Кеш шейдерів та логи очищено!",
        "lbl_pkg": "Встановлення оновлень та доповнень (.pkg):",
        "btn_pkg": "Обрати папку з .pkg та встановити по черзі",
        "msg_no_pkg": "У вибраній папці не знайдено файлів .pkg!",
        "msg_pkg_done": "Встановлено .pkg файлів: ",
        "lbl_saves_sec": "Менеджер збережень та профілю Секбоя:",
        "btn_backup": "Створити резервну копію (Бекап)",
        "btn_restore": "Відновити обраний бекап",
        "btn_delete": "Скинути профіль та збереження",
        "msg_backup_ok": "Резервну копію створено:\n",
        "msg_no_saves": "Збереження або профіль персонажа ще не знайдено.",
        "msg_restore_ok": "Профіль та збереження успішно відновлено!",
        "msg_del_confirm": "Ви впевнені, що хочете назавжди видалити ВСІ збереження та профіль персонажа?",
        "msg_del_ok": "Усі збереження та профіль видалено.",
        "dev_header": "Панель розробника (виявлено файл debug)",
        "dev_season_lbl": "Примусовий тест сезонів та анімацій:",
        "dev_btn_wizard": "Відкрити Майстер налаштування (SetupWizard)",
        "dev_btn_rpcs3_dbg": "Увімкнути вкладку Debug в RPCS3",
        "dev_btn_inspect": "Інспектор шляхів, миші та EBOOT",
        "dev_btn_rpc_test": "Оновити статус Discord Rich Presence",
        "dev_rpcs3_dbg_ok": "Вкладку Debug увімкнено в CurrentSettings.ini.",
        "err_title": "Помилка",
        "ok_title": "Готово",
    },
    "DE": {
        "title": "LBP3 4 PC — Launcher",
        "wizard_title": "LBP3 4 PC — Ersteinrichtung",
        "wizard_sub": "Wähle Sprache, Plattform, Grafik, Maussteuerung und schließe die Einrichtung ab",
        "wizard_finish": "Einrichtung abschließen & Launcher öffnen",
        "theme_auto": "Jahreszeit (Auto)",
        "theme_off": "Standard-Design",
        "tab_play": "Spielen",
        "tab_settings": "Grafik & Netzwerk",
        "tab_tools": "Werkzeuge",
        "tab_dev": "Entwickler",
        "sub_ps3": "Portable PS3-Edition (RPCS3)",
        "sub_ps4": "Portable PS4-Edition (shadPS4)",
        "btn_play": "SPIELEN",
        "status_ready_ps3": "PS3: Spiel gefunden und bereit zum Starten",
        "status_ready_ps4": "PS4: Spiel gefunden und bereit zum Starten",
        "status_no_game_ps3": "PS3: Spiel im Ordner game/ nicht gefunden",
        "status_no_game_ps4": "PS4: Spiel im Ordner game_ps4/ nicht gefunden",
        "status_no_emu_ps3": "PS3: eml/rpcs3.exe nicht gefunden",
        "status_no_emu_ps4": "PS4: eml_ps4/shadps4.exe nicht gefunden",
        "patch_ver": "Spielversion: ",
        "patch_base": "01.00 (Keine Updates)",
        "lbl_platform": "Zielplattform:",
        "lbl_renderer": "Grafik-API (PS3):",
        "lbl_res": "Bildschirmauflösung:",
        "lbl_gfx": "Grafik-Voreinstellung (PS3):",
        "gfx_opts": ["Niedrig (Kein AA, AF 2x)", "Mittel (Kein AA, AF 8x)", "Hoch (Auto AA, AF 16x)"],
        "lbl_fps": "Bildwiederholrate (FPS):",
        "fps_opts": ["30 FPS (Korrekte Physik)", "Unbegrenzt (Off)"],
        "lbl_win": "Fenstermodus:",
        "win_opts": ["Vollbild", "Fenstermodus"],
        "chk_mouse": "Maussteuerung im Kreativmodus & Menüs (LMT = Wählen, RMT = Blöcke greifen) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (Spielstatus in Discord anzeigen)",
        "lbl_srv_preset": "LittleBigPlanet 3 Server (PS3):",
        "ph_srv_url": "Server-URL einfügen (z.B. https://lbpunion.com)",
        "btn_patch_eboot": "EBOOT.BIN patchen",
        "btn_restore_eboot": "Original wiederherstellen",
        "msg_patch_ok": "EBOOT.BIN erfolgreich für URL gepatcht:\n",
        "msg_patch_enc": "Hinweis: EBOOT.BIN ist verschlüsselt (SELF) oder Standard-URLs wurden nicht gefunden.\nNutze einen externen Patcher (Union Patcher / Refresher) oder lege eine gepatchte EBOOT.BIN in servers/ ab.",
        "msg_eboot_restored": "Originale EBOOT.BIN aus Backup wiederhergestellt!",
        "msg_no_bak": "Backup-Datei EBOOT.BIN.orig_bak nicht gefunden.",
        "chk_rpcn": "RPCN-Netzwerk aktivieren (PSN-Emulation für PS3)",
        "ph_user": "RPCN-Benutzername (NPID)",
        "ph_pass": "RPCN-Passwort",
        "btn_save_cfg": "Alle Einstellungen speichern",
        "btn_reg_rpcn": "RPCN in RPCS3 registrieren",
        "msg_saved": "Grafik-, Maus- (PS3+PS4), Discord RPC- und Netzwerkeinstellungen gespeichert!",
        "msg_reg": "RPCS3 wird jetzt geöffnet.\nGehe zu: Configuration -> RPCN -> Account -> Create Account.\nSchließe RPCS3 danach.",
        "lbl_folders": "Schnellzugriff, Diagnose & Cache:",
        "btn_open_game": "Spielordner",
        "btn_open_emu": "Emulator-Ordner",
        "btn_open_emu_gui": "Emulator-GUI öffnen",
        "btn_health": "Systemprüfung",
        "btn_clear_cache": "Shader-Cache leeren",
        "msg_cache_ok": "Shader-Cache und Logs geleert!",
        "lbl_pkg": "Updates & DLCs installieren (.pkg):",
        "btn_pkg": "Ordner mit .pkg wählen & der Reihe nach installieren",
        "msg_no_pkg": "Keine .pkg-Dateien im ausgewählten Ordner gefunden!",
        "msg_pkg_done": "Installierte .pkg-Dateien: ",
        "lbl_saves_sec": "Sackboy-Profil & Speicherstand-Manager:",
        "btn_backup": "Backup erstellen",
        "btn_restore": "Ausgewähltes Backup wiederherstellen",
        "btn_delete": "Profil & alle Spielstände zurücksetzen",
        "msg_backup_ok": "Backup erstellt:\n",
        "msg_no_saves": "Noch keine Spielstände oder Charakterprofile gefunden.",
        "msg_restore_ok": "Profil und Spielstände erfolgreich wiederhergestellt!",
        "msg_del_confirm": "Bist du sicher, dass du ALLE Spielstände und das Charakterprofil unwiderruflich löschen möchtest?",
        "msg_del_ok": "Alle Spielstände und das Profil wurden gelöscht.",
        "dev_header": "Entwickler-Panel (debug-Datei erkannt)",
        "dev_season_lbl": "Jahreszeit & Animationen testen:",
        "dev_btn_wizard": "Einrichtungsassistent öffnen",
        "dev_btn_rpcs3_dbg": "Debug-Tab in RPCS3 aktivieren",
        "dev_btn_inspect": "Pfade, Maus & EBOOT prüfen",
        "dev_btn_rpc_test": "Discord Rich Presence aktualisieren",
        "dev_rpcs3_dbg_ok": "Debug-Tab in CurrentSettings.ini aktiviert.",
        "err_title": "Fehler",
        "ok_title": "Fertig",
    },
    "FR": {
        "title": "LBP3 4 PC — Lanceur",
        "wizard_title": "LBP3 4 PC — Configuration initiale",
        "wizard_sub": "Choisissez la langue, la plateforme, les graphismes, la souris et terminez",
        "wizard_finish": "Terminer et ouvrir le lanceur",
        "theme_auto": "Saison (Auto)",
        "theme_off": "Thème standard",
        "tab_play": "Jouer",
        "tab_settings": "Graphismes & Réseau",
        "tab_tools": "Outils",
        "tab_dev": "Développeur",
        "sub_ps3": "Édition portable PS3 (RPCS3)",
        "sub_ps4": "Édition portable PS4 (shadPS4)",
        "btn_play": "JOUER",
        "status_ready_ps3": "PS3 : Jeu trouvé et prêt à démarrer",
        "status_ready_ps4": "PS4 : Jeu trouvé et prêt à démarrer",
        "status_no_game_ps3": "PS3 : Jeu introuvable dans le dossier game/",
        "status_no_game_ps4": "PS4 : Jeu introuvable dans le dossier game_ps4/",
        "status_no_emu_ps3": "PS3 : eml/rpcs3.exe introuvable",
        "status_no_emu_ps4": "PS4 : eml_ps4/shadps4.exe introuvable",
        "patch_ver": "Version du jeu : ",
        "patch_base": "01.00 (Sans mises à jour)",
        "lbl_platform": "Plateforme cible :",
        "lbl_renderer": "API Graphique (PS3) :",
        "lbl_res": "Résolution d'écran :",
        "lbl_gfx": "Préréglage graphique (PS3) :",
        "gfx_opts": ["Bas (Sans AA, AF 2x)", "Moyen (Sans AA, AF 8x)", "Élevé (Auto AA, AF 16x)"],
        "lbl_fps": "Limite d'images (FPS) :",
        "fps_opts": ["30 FPS (Physique correcte)", "Illimité (Off)"],
        "lbl_win": "Mode d'affichage :",
        "win_opts": ["Plein écran", "Fenêtré"],
        "chk_mouse": "Contrôle souris en mode Création & Menus (Clic G = Sélection, Clic D = Saisir) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (afficher le statut du jeu sur Discord)",
        "lbl_srv_preset": "Serveur LittleBigPlanet 3 (PS3) :",
        "ph_srv_url": "Collez l'URL du serveur (ex. https://lbpunion.com)",
        "btn_patch_eboot": "Patcher EBOOT.BIN",
        "btn_restore_eboot": "Restaurer l'original",
        "msg_patch_ok": "EBOOT.BIN patché avec succès pour l'URL :\n",
        "msg_patch_enc": "Attention : EBOOT.BIN est chiffré (SELF) ou les URL standard sont introuvables.\nUtilisez un patcheur externe ou placez un EBOOT.BIN patché dans servers/.",
        "msg_eboot_restored": "EBOOT.BIN original restauré depuis la sauvegarde !",
        "msg_no_bak": "Fichier de sauvegarde EBOOT.BIN.orig_bak introuvable.",
        "chk_rpcn": "Activer le réseau RPCN (Émulation PSN pour PS3)",
        "ph_user": "Identifiant RPCN (NPID)",
        "ph_pass": "Mot de passe RPCN",
        "btn_save_cfg": "Enregistrer tous les paramètres",
        "btn_reg_rpcn": "Inscription RPCN dans RPCS3",
        "msg_saved": "Paramètres graphiques, souris (PS3+PS4), Discord RPC et réseau enregistrés !",
        "msg_reg": "RPCS3 va s'ouvrir.\nAllez dans : Configuration -> RPCN -> Account -> Create Account.\nFermez RPCS3 une fois terminé.",
        "lbl_folders": "Accès rapide, diagnostic et cache :",
        "btn_open_game": "Dossier du jeu",
        "btn_open_emu": "Dossier émulateur",
        "btn_open_emu_gui": "Ouvrir l'interface émulateur",
        "btn_health": "Vérification système",
        "btn_clear_cache": "Vider le cache des shaders",
        "msg_cache_ok": "Cache des shaders et journaux vidés !",
        "lbl_pkg": "Installer mises à jour et DLC (.pkg) :",
        "btn_pkg": "Choisir le dossier .pkg et installer dans l'ordre",
        "msg_no_pkg": "Aucun fichier .pkg trouvé dans le dossier sélectionné !",
        "msg_pkg_done": "Fichiers .pkg installés : ",
        "lbl_saves_sec": "Gestionnaire de sauvegardes et profil Sackboy :",
        "btn_backup": "Créer une sauvegarde",
        "btn_restore": "Restaurer la sauvegarde choisie",
        "btn_delete": "Réinitialiser le profil et les sauvegardes",
        "msg_backup_ok": "Sauvegarde créée :\n",
        "msg_no_saves": "Aucune sauvegarde ou profil trouvé pour le moment.",
        "msg_restore_ok": "Profil et sauvegardes restaurés avec succès !",
        "msg_del_confirm": "Voulez-vous vraiment supprimer définitivement TOUTES les sauvegardes et le profil ?",
        "msg_del_ok": "Toutes les sauvegardes et le profil ont été supprimés.",
        "dev_header": "Panneau développeur (fichier debug détecté)",
        "dev_season_lbl": "Tester les saisons et animations :",
        "dev_btn_wizard": "Ouvrir l'assistant de configuration",
        "dev_btn_rpcs3_dbg": "Activer l'onglet Debug dans RPCS3",
        "dev_btn_inspect": "Inspecter chemins, souris & EBOOT",
        "dev_btn_rpc_test": "Actualiser Discord Rich Presence",
        "dev_rpcs3_dbg_ok": "Onglet Debug activé dans CurrentSettings.ini.",
        "err_title": "Erreur",
        "ok_title": "Terminé",
    },

    "ES": {
        "title": "LBP3 4 PC — Lanzador",
        "wizard_title": "LBP3 4 PC — Configuración inicial",
        "wizard_sub": "Elige idioma, plataforma, gráficos, control con ratón y finaliza",
        "wizard_finish": "Finalizar y abrir lanzador",
        "theme_auto": "Estación (Auto)",
        "theme_off": "Tema estándar",
        "tab_play": "Jugar",
        "tab_settings": "Gráficos y Red",
        "tab_tools": "Herramientas",
        "tab_dev": "Desarrollador",
        "sub_ps3": "Edición portátil PS3 (RPCS3)",
        "sub_ps4": "Edición portátil PS4 (shadPS4)",
        "btn_play": "JUGAR",
        "status_ready_ps3": "PS3: Juego encontrado y listo",
        "status_ready_ps4": "PS4: Juego encontrado y listo",
        "status_no_game_ps3": "PS3: Juego no encontrado en game/",
        "status_no_game_ps4": "PS4: Juego no encontrado en game_ps4/",
        "status_no_emu_ps3": "PS3: No se encontró eml/rpcs3.exe",
        "status_no_emu_ps4": "PS4: No se encontró eml_ps4/shadps4.exe",
        "patch_ver": "Versión del juego: ",
        "patch_base": "01.00 (Sin actualizaciones)",
        "lbl_platform": "Plataforma:",
        "lbl_renderer": "API Gráfica (PS3):",
        "lbl_res": "Resolución:",
        "lbl_gfx": "Preajuste gráfico (PS3):",
        "gfx_opts": ["Bajo (Sin AA, AF 2x)", "Medio (Sin AA, AF 8x)", "Alto (Auto AA, AF 16x)"],
        "lbl_fps": "Límite de FPS:",
        "fps_opts": ["30 FPS (Física correcta)", "Sin límite (Off)"],
        "lbl_win": "Modo de pantalla:",
        "win_opts": ["Pantalla completa", "Ventana"],
        "chk_mouse": "Control con ratón en Creación y Menús (Clic Izq = Elegir, Clic Der = Agarrar) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (mostrar estado en Discord)",
        "lbl_srv_preset": "Servidor LittleBigPlanet 3 (PS3):",
        "ph_srv_url": "Pega la URL del servidor (ej. https://lbpunion.com)",
        "btn_patch_eboot": "Parchear EBOOT.BIN",
        "btn_restore_eboot": "Restaurar original",
        "msg_patch_ok": "¡EBOOT.BIN parcheado correctamente para la URL:\n",
        "msg_patch_enc": "Aviso: EBOOT.BIN está cifrado (SELF) o no se hallaron URLs estándar.\nUsa un parcheador externo o coloca un EBOOT.BIN parcheado en servers/.",
        "msg_eboot_restored": "¡EBOOT.BIN original restaurado desde la copia!",
        "msg_no_bak": "No se encontró el respaldo EBOOT.BIN.orig_bak.",
        "chk_rpcn": "Activar red RPCN (Emulación PSN para PS3)",
        "ph_user": "Usuario RPCN (NPID)",
        "ph_pass": "Contraseña RPCN",
        "btn_save_cfg": "Guardar configuración",
        "btn_reg_rpcn": "Registrar RPCN en RPCS3",
        "msg_saved": "¡Gráficos, ratón (PS3+PS4), Discord RPC y red guardados!",
        "msg_reg": "Se abrirá RPCS3.\nVe a: Configuration -> RPCN -> Account -> Create Account.\nCierra RPCS3 al terminar.",
        "lbl_folders": "Acceso rápido, diagnóstico y caché:",
        "btn_open_game": "Carpeta del juego",
        "btn_open_emu": "Carpeta emulador",
        "btn_open_emu_gui": "Abrir GUI emulador",
        "btn_health": "Diagnóstico",
        "btn_clear_cache": "Limpiar caché",
        "msg_cache_ok": "¡Caché de shaders y registros limpiados!",
        "lbl_pkg": "Instalar actualizaciones y DLC (.pkg):",
        "btn_pkg": "Elegir carpeta con .pkg e instalar en orden",
        "msg_no_pkg": "¡No se encontraron archivos .pkg en esa carpeta!",
        "msg_pkg_done": "Archivos .pkg instalados: ",
        "lbl_saves_sec": "Gestor de partidas y perfil de Sackboy:",
        "btn_backup": "Crear copia de seguridad",
        "btn_restore": "Restaurar copia seleccionada",
        "btn_delete": "Borrar perfil y todas las partidas",
        "msg_backup_ok": "Copia creada:\n",
        "msg_no_saves": "Aún no se han encontrado partidas o perfil.",
        "msg_restore_ok": "¡Perfil y partidas restaurados correctamente!",
        "msg_del_confirm": "¿Seguro que deseas eliminar permanentemente TODAS las partidas y el perfil?",
        "msg_del_ok": "Todas las partidas y el perfil han sido eliminados.",
        "dev_header": "Panel de desarrollador (archivo debug detectado)",
        "dev_season_lbl": "Probar estaciones y animaciones:",
        "dev_btn_wizard": "Abrir asistente inicial",
        "dev_btn_rpcs3_dbg": "Activar pestaña Debug en RPCS3",
        "dev_btn_inspect": "Inspeccionar rutas, ratón y EBOOT",
        "dev_btn_rpc_test": "Actualizar Discord Rich Presence",
        "dev_rpcs3_dbg_ok": "Pestaña Debug activada en CurrentSettings.ini.",
        "err_title": "Error",
        "ok_title": "Listo",
    },

    "PL": {
        "title": "LBP3 4 PC — Launcher",
        "wizard_title": "LBP3 4 PC — Pierwsza konfiguracja",
        "wizard_sub": "Wybierz język, platformę, grafikę, sterowanie myszą i zakończ",
        "wizard_finish": "Zakończ i otwórz launcher",
        "theme_auto": "Pora roku (Auto)",
        "theme_off": "Motyw zwykły",
        "tab_play": "Graj",
        "tab_settings": "Grafika i Sieć",
        "tab_tools": "Narzędzia",
        "tab_dev": "Deweloper",
        "sub_ps3": "Przenośna edycja PS3 (RPCS3)",
        "sub_ps4": "Przenośna edycja PS4 (shadPS4)",
        "btn_play": "GRAJ",
        "status_ready_ps3": "PS3: Gra znaleziona i gotowa do uruchomienia",
        "status_ready_ps4": "PS4: Gra znaleziona i gotowa do uruchomienia",
        "status_no_game_ps3": "PS3: Nie znaleziono gry w folderze game/",
        "status_no_game_ps4": "PS4: Nie znaleziono gry w folderze game_ps4/",
        "status_no_emu_ps3": "PS3: Nie znaleziono eml/rpcs3.exe",
        "status_no_emu_ps4": "PS4: Nie znaleziono eml_ps4/shadps4.exe",
        "patch_ver": "Wersja gry: ",
        "patch_base": "01.00 (Brak aktualizacji)",
        "lbl_platform": "Platforma docelowa:",
        "lbl_renderer": "API Graficzne (PS3):",
        "lbl_res": "Rozdzielczość ekranu:",
        "lbl_gfx": "Ustawienia grafiki (PS3):",
        "gfx_opts": ["Niskie (Bez AA, AF 2x)", "Średnie (Bez AA, AF 8x)", "Wysokie (Auto AA, AF 16x)"],
        "lbl_fps": "Limit klatek (FPS):",
        "fps_opts": ["30 FPS (Prawidłowa fizyka)", "Bez limitu (Off)"],
        "lbl_win": "Tryb okna:",
        "win_opts": ["Pełny ekran", "W oknie"],
        "chk_mouse": "Sterowanie myszą w trybie Tworzenia i Menu (LPM = Wybór, PPM = Chwytanie) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (pokazuj status gry na Discordzie)",
        "lbl_srv_preset": "Serwer LittleBigPlanet 3 (PS3):",
        "ph_srv_url": "Wklej URL serwera (np. https://lbpunion.com)",
        "btn_patch_eboot": "Patchuj EBOOT.BIN",
        "btn_restore_eboot": "Przywróć oryginał",
        "msg_patch_ok": "EBOOT.BIN pomyślnie spatchowany dla adresu:\n",
        "msg_patch_enc": "Uwaga: EBOOT.BIN jest zaszyfrowany (SELF) lub nie znaleziono standardowych URL.\nUżyj zewnętrznego patchera lub umieść gotowy EBOOT.BIN w servers/.",
        "msg_eboot_restored": "Przywrócono oryginalny plik EBOOT.BIN!",
        "msg_no_bak": "Nie znaleziono kopii zapasowej EBOOT.BIN.orig_bak.",
        "chk_rpcn": "Włącz sieć RPCN (Emulacja PSN dla PS3)",
        "ph_user": "Login RPCN (NPID)",
        "ph_pass": "Hasło RPCN",
        "btn_save_cfg": "Zapisz wszystkie ustawienia",
        "btn_reg_rpcn": "Rejestracja RPCN w RPCS3",
        "msg_saved": "Ustawienia grafiki, myszy (PS3+PS4), Discord RPC i sieci zapisane!",
        "msg_reg": "Otworzy się okno RPCS3.\nPrzejdź do: Configuration -> RPCN -> Account -> Create Account.\nZamknij RPCS3 po zakończeniu.",
        "lbl_folders": "Szybki dostęp, diagnostyka i pamięć podręczna:",
        "btn_open_game": "Folder z grą",
        "btn_open_emu": "Folder emulatora",
        "btn_open_emu_gui": "Otwórz GUI emulatora",
        "btn_health": "Diagnostyka",
        "btn_clear_cache": "Wyczyść pamięć podręczną",
        "msg_cache_ok": "Pamięć podręczna shaderów i logi wyczyszczone!",
        "lbl_pkg": "Instalacja aktualizacji i DLC (.pkg):",
        "btn_pkg": "Wybierz folder z .pkg i zainstaluj po kolei",
        "msg_no_pkg": "Nie znaleziono plików .pkg w wybranym folderze!",
        "msg_pkg_done": "Zainstalowano plików .pkg: ",
        "lbl_saves_sec": "Menedżer zapisów i profilu Sackboya:",
        "btn_backup": "Utwórz kopię zapasową",
        "btn_restore": "Przywróć wybraną kopię",
        "btn_delete": "Resetuj profil i wszystkie zapisy",
        "msg_backup_ok": "Utworzono kopię zapasową:\n",
        "msg_no_saves": "Nie znaleziono jeszcze zapisów ani profilu postaci.",
        "msg_restore_ok": "Profil i zapisy pomyślnie przywrócone!",
        "msg_del_confirm": "Czy na pewno chcesz trwale usunąć WSZYSTKIE zapisy i profil postaci?",
        "msg_del_ok": "Wszystkie zapisy i profil zostały usunięte.",
        "dev_header": "Panel dewelopera (wykryto plik debug)",
        "dev_season_lbl": "Wymuś test pór roku i animacji:",
        "dev_btn_wizard": "Otwórz kreator konfiguracji",
        "dev_btn_rpcs3_dbg": "Włącz zakładkę Debug w RPCS3",
        "dev_btn_inspect": "Sprawdź ścieżki, mysz i EBOOT",
        "dev_btn_rpc_test": "Odśwież Discord Rich Presence",
        "dev_rpcs3_dbg_ok": "Zakładka Debug włączona w CurrentSettings.ini.",
        "err_title": "Błąd",
        "ok_title": "Gotowe",
    },

    "JA": {
        "title": "LBP3 4 PC — ランチャー",
        "wizard_title": "LBP3 4 PC — 初期セットアップ",
        "wizard_sub": "言語、プラットフォーム、グラフィック、マウス操作を選択して完了してください",
        "wizard_finish": "セットアップを完了してランチャーを開く",
        "theme_auto": "季節 (自動)",
        "theme_off": "通常テーマ",
        "tab_play": "プレイ",
        "tab_settings": "グラフィック・通信",
        "tab_tools": "ツール",
        "tab_dev": "開発者",
        "sub_ps3": "ポータブル PS3 版 (RPCS3)",
        "sub_ps4": "ポータブル PS4 版 (shadPS4)",
        "btn_play": "プレイ",
        "status_ready_ps3": "PS3: ゲームが見つかりました（起動可能）",
        "status_ready_ps4": "PS4: ゲームが見つかりました（起動可能）",
        "status_no_game_ps3": "PS3: game/ フォルダにゲームが見つかりません",
        "status_no_game_ps4": "PS4: game_ps4/ フォルダにゲームが見つかりません",
        "status_no_emu_ps3": "PS3: eml/rpcs3.exe が見つかりません",
        "status_no_emu_ps4": "PS4: eml_ps4/shadps4.exe が見つかりません",
        "patch_ver": "ゲームバージョン: ",
        "patch_base": "01.00 (未更新)",
        "lbl_platform": "プラットフォーム:",
        "lbl_renderer": "グラフィック API (PS3):",
        "lbl_res": "画面解像度:",
        "lbl_gfx": "グラフィック設定 (PS3):",
        "gfx_opts": ["低 (AAなし, AF 2x)", "中 (AAなし, AF 8x)", "高 (Auto AA, AF 16x)"],
        "lbl_fps": "フレームレート制限 (FPS):",
        "fps_opts": ["30 FPS (正常な物理演算)", "無制限 (Off)"],
        "lbl_win": "画面モード:",
        "win_opts": ["フルスクリーン", "ウィンドウ"],
        "chk_mouse": "クリエイト＆メニューでマウス操作 (左クリック=決定, 右クリック=つかむ) [PS3 + PS4]",
        "chk_discord": "Discord Rich Presence (Discordにプレイ状況を表示)",
        "lbl_srv_preset": "LittleBigPlanet 3 サーバー (PS3):",
        "ph_srv_url": "サーバーURLを入力 (例: https://lbpunion.com)",
        "btn_patch_eboot": "EBOOT.BIN をパッチ",
        "btn_restore_eboot": "オリジナルに戻す",
        "msg_patch_ok": "EBOOT.BIN のパッチが完了しました:\n",
        "msg_patch_enc": "注意: EBOOT.BIN が暗号化(SELF)されているか標準URLが見つかりません。\n外部パッチャーを使用するか、パッチ済み EBOOT.BIN を servers/ に配置してください。",
        "msg_eboot_restored": "バックアップから元の EBOOT.BIN を復元しました！",
        "msg_no_bak": "バックアップ EBOOT.BIN.orig_bak が見つかりません。",
        "chk_rpcn": "RPCN ネットワークを有効化 (PS3用 PSN エミュレーション)",
        "ph_user": "RPCN ユーザー名 (NPID)",
        "ph_pass": "RPCN パスワード",
        "btn_save_cfg": "すべての設定を保存",
        "btn_reg_rpcn": "RPCS3 で RPCN を登録",
        "msg_saved": "グラフィック、マウス(PS3+PS4)、Discord RPC、通信設定を保存しました！",
        "msg_reg": "RPCS3 が起動します。\nConfiguration -> RPCN -> Account -> Create Account へ進んでください。\n完了したら RPCS3 を閉じてください。",
        "lbl_folders": "クイックアクセス・診断・キャッシュ:",
        "btn_open_game": "ゲームフォルダ",
        "btn_open_emu": "エミュレータフォルダ",
        "btn_open_emu_gui": "エミュレータ GUI を開く",
        "btn_health": "ビルド診断",
        "btn_clear_cache": "キャッシュ削除",
        "msg_cache_ok": "シェーダーキャッシュとログを削除しました！",
        "lbl_pkg": "アップデートと DLC のインストール (.pkg):",
        "btn_pkg": ".pkg フォルダを選択して順番にインストール",
        "msg_no_pkg": "選択したフォルダに .pkg ファイルが見つかりません！",
        "msg_pkg_done": "インストールした .pkg 数: ",
        "lbl_saves_sec": "セーブデータ＆リビッツプロフィール管理:",
        "btn_backup": "バックアップを作成",
        "btn_restore": "選択したバックアップを復元",
        "btn_delete": "プロフィールと全セーブをリセット",
        "msg_backup_ok": "バックアップを作成しました:\n",
        "msg_no_saves": "セーブデータまたはプロフィールがまだありません。",
        "msg_restore_ok": "プロフィールとセーブデータを復元しました！",
        "msg_del_confirm": "すべてのセーブデータとキャラクタープロフィールを完全に削除しますか？",
        "msg_del_ok": "すべてのセーブデータとプロフィールを削除しました。",
        "dev_header": "開発者パネル (debug ファイルを検出)",
        "dev_season_lbl": "季節とアニメーションの強制テスト:",
        "dev_btn_wizard": "初期セットアップを開く",
        "dev_btn_rpcs3_dbg": "RPCS3 の Debug タブを有効化",
        "dev_btn_inspect": "パス・マウス・EBOOT インスペクタ",
        "dev_btn_rpc_test": "Discord Rich Presence を更新",
        "dev_rpcs3_dbg_ok": "CurrentSettings.ini で Debug タブを有効にしました。",
        "err_title": "エラー",
        "ok_title": "完了",
    },
}
def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return f"#{max(0, min(255, rgb[0])):02x}{max(0, min(255, rgb[1])):02x}{max(0, min(255, rgb[2])):02x}"

def lerp_color(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return rgb_to_hex((
        int(r1 + (r2 - r1) * t),
        int(g1 + (g2 - g1) * t),
        int(b1 + (b2 - b1) * t),
    ))

class AnimatedButton(ctk.CTkButton):
    def __init__(
        self,
        master: Any,
        base_color: str = "#1f6aa5",
        hover_color: str = "#2980b9",
        pulse: bool = False,
        **kwargs: Any,
    ):
        self._base_col = base_color
        self._hover_col = hover_color
        self._current_t = 0.0
        self._target_t = 0.0
        self._is_hovered = False
        self._pulse_enabled = pulse
        self._pulse_phase = 0.0
        self._anim_id: Optional[str] = None

        super().__init__(
            master,
            fg_color=base_color,
            hover_color=hover_color,
            **kwargs,
        )
        self.bind("<Enter>", self._on_enter, add="+")
        self.bind("<Leave>", self._on_leave, add="+")
        if self._pulse_enabled:
            self._start_loop()

    def set_palette(self, base_color: str, hover_color: str) -> None:
        self._base_col = base_color
        self._hover_col = hover_color
        super().configure(fg_color=base_color, hover_color=hover_color)

    def _on_enter(self, _event: Any) -> None:
        self._is_hovered = True
        self._target_t = 1.0
        self._start_loop()

    def _on_leave(self, _event: Any) -> None:
        self._is_hovered = False
        self._target_t = 0.0
        self._start_loop()

    def _start_loop(self) -> None:
        if self._anim_id is None:
            self._tick()

    def _tick(self) -> None:
        if not self.winfo_exists():
            return

        diff = self._target_t - self._current_t
        if abs(diff) > 0.02:
            self._current_t += diff * 0.25
        else:
            self._current_t = self._target_t

        t_val = self._current_t
        if self._pulse_enabled and not self._is_hovered:
            self._pulse_phase += 0.08
            t_val = 0.18 * (0.5 + 0.5 * math.sin(self._pulse_phase))

        col = lerp_color(self._base_col, self._hover_col, t_val)
        try:
            super().configure(fg_color=col)
        except Exception:
            pass

        if self._pulse_enabled or abs(self._target_t - self._current_t) > 0.01:
            self._anim_id = self.after(25, self._tick)
        else:
            self._anim_id = None

    
RPC_LOCATIONS: Dict[str, Dict[str, str]] = {
    "RU": {
        "launcher": "В лаунчере",
        "pod": "Играет в Ракете",
        "create": "Играет в Редакторе (Луна)",
        "story": "Играет в Сюжете",
        "community": "Играет в уровнях сообщества",
    },
    "EN": {
        "launcher": "In Launcher",
        "pod": "Playing in Pod",
        "create": "Playing in Create Mode",
        "story": "Playing Story Mode",
        "community": "Playing Community Levels",
    },
    "UK": {
        "launcher": "У лаунчері",
        "pod": "Грає у Ракете",
        "create": "Грає у Редакторі",
        "story": "Грає у Сюжеті",
        "community": "Грає у рівнях спільноти",
    },
    "DE": {
        "launcher": "Im Launcher",
        "pod": "Spielt in der Zentrale",
        "create": "Spielt im Kreativmodus",
        "story": "Spielt die Story",
        "community": "Spielt Community-Levels",
    },
    "FR": {
        "launcher": "Dans le lanceur",
        "pod": "Joue dans le Pod",
        "create": "Joue en mode Création",
        "story": "Joue au mode Histoire",
        "community": "Joue aux niveaux communauté",
    },
    "ES": {
        "launcher": "En el lanzador",
        "pod": "Jugando en la Cápsula",
        "create": "Jugando en modo Creación",
        "story": "Jugando modo Historia",
        "community": "Jugando niveles de la comunidad",
    },
    "PL": {
        "launcher": "W launcherze",
        "pod": "Gra w Kapsule",
        "create": "Gra w trybie Tworzenia",
        "story": "Gra w trybie Fabularnym",
        "community": "Gra w poziomy społeczności",
    },
    "JA": {
        "launcher": "ランチャー待機中",
        "pod": "ポッドでプレイ中",
        "create": "クリエイトモードでプレイ中",
        "story": "ストーリーモードでプレイ中",
        "community": "コミュニティステージでプレイ中",
    },
}

try:
    from pypresence import Presence as _PyPresence
except Exception:
    _PyPresence = None

class DiscordIPCClient:
    def __init__(self, client_id: str = DEFAULT_DISCORD_CLIENT_ID):
        self.client_id = client_id
        self.rpc: Optional[Any] = None
        self.connected = False
        self.last_error = "Not started yet"
        self.start_ts = int(time.time())
        self._lock = threading.Lock()

    def connect(self) -> bool:
        if self.connected and self.rpc:
            return True
        if _PyPresence is None:
            self.last_error = "pypresence not installed (run: pip install pypresence)"
            return False
        try:
            self.rpc = _PyPresence(self.client_id)
            self.rpc.connect()
            self.connected = True
            self.last_error = "OK"
            return True
        except Exception as e:
            self.last_error = f"Connect error: {e}"
            self.rpc = None
            self.connected = False
            return False

    def set_location(self, lang: str, loc_key: str, platform: str) -> None:
        loc_map = RPC_LOCATIONS.get(lang, RPC_LOCATIONS["EN"])
        activity_text = loc_map.get(loc_key, loc_map["pod"])
        state_text = f"{platform} • LittleBigPlanet 3"

        def _worker():
            with self._lock:
                try:
                    if not self.connected and not self.connect():
                        return
                    self.rpc.update(
                        details=activity_text,
                        state=state_text,
                        start=self.start_ts,
                    )
                    self.last_error = "OK"
                except Exception as e:
                    self.last_error = f"Update error: {e}"
                    self.close()

        threading.Thread(target=_worker, daemon=True).start()

    def close(self) -> None:
        try:
            if self.rpc:
                self.rpc.close()
        except Exception:
            pass
        self.rpc = None
        self.connected = False

SONY_LBP_URLS: List[bytes] = [
    b"http://scee.com",
    b"https://scee.com",
    b"http://scee.com",
    b"https://scee.com",
    b"http://scee.com",
    b"https://scee.com",
]

def patch_eboot_url(eboot_path: str, server_url: str) -> Tuple[bool, Any]:
    clean_url = server_url.strip().rstrip("/")
    if not clean_url:
        return False, "empty"

    if not clean_url.endswith("LITTLEBIGPLANETPS3_XML"):
        target_url = f"{clean_url}/LITTLEBIGPLANETPS3_XML".encode("ascii", errors="ignore")
    else:
        target_url = clean_url.encode("ascii", errors="ignore")

    backup_path = eboot_path + ".orig_bak"
    if not os.path.exists(backup_path):
        shutil.copy2(eboot_path, backup_path)

    with open(backup_path, "rb") as f:
        data = bytearray(f.read())

    if data[:4] == b"SCE\x00":
        return False, "encrypted"

    replaced = 0
    for old_url in SONY_LBP_URLS:
        idx = 0
        while True:
            pos = data.find(old_url, idx)
            if pos == -1:
                break
            end_pos = pos + len(old_url)
            while end_pos < len(data) and data[end_pos] != 0:
                end_pos += 1
            slot_len = end_pos - pos
            if len(target_url) <= slot_len:
                padded = target_url + b"\x00" * (slot_len - len(target_url))
                data[pos:end_pos] = padded
                replaced += 1
            idx = end_pos

    if replaced == 0:
        return False, "not_found"

    with open(eboot_path, "wb") as f:
        f.write(data)
    return True, replaced

def restore_eboot_backup(eboot_path: str) -> bool:
    backup_path = eboot_path + ".orig_bak"
    if os.path.exists(backup_path):
        shutil.copy2(backup_path, eboot_path)
        return True
    return False

PS4_INPUT_DIR = os.path.join(PATHS.ps4_user_dir, "input")
PS4_DEFAULT_PAD_FILE = os.path.join(PS4_INPUT_DIR, "default.ini")

def apply_mouse_controls_ps3(enabled: bool) -> None:
    os.makedirs(PS3_INPUT_GLOBAL_DIR, exist_ok=True)
    if enabled:
        pad_yml = """Player 1 Input:
  Handler: Keyboard
  Device: Keyboard
  Config:
    Left Stick Left: A
    Left Stick Down: S
    Left Stick Right: D
    Left Stick Up: W
    Right Stick Left: Left
    Right Stick Down: Down
    Right Stick Right: Right
    Right Stick Up: Up
    Start: Return
    Select: Tab
    PS Button: Home
    Square: E
    Cross: Space, Mouse Button 1
    Circle: Escape, Mouse Button 3
    Triangle: F
    Left: Left
    Down: Down
    Right: Right
    Up: Up
    R1: Shift, Mouse Button 2
    R2: Ctrl
    R3: C
    L1: Q, Mouse Wheel Up
    L2: Z, Mouse Wheel Down
    L3: X
    Mouse X: Left Stick
    Mouse Y: Left Stick
    Mouse Deadzone X: 0
    Mouse Deadzone Y: 0
    Mouse Acceleration X: 140
    Mouse Acceleration Y: 140
"""
        with open(PS3_DEFAULT_PAD_FILE, "w", encoding="utf-8") as f:
            f.write(pad_yml)

        os.makedirs(os.path.dirname(PS3_GUI_INI_FILE), exist_ok=True)
        if os.path.exists(PS3_GUI_INI_FILE):
            with open(PS3_GUI_INI_FILE, "r", encoding="utf-8", errors="ignore") as f:
                ini = f.read()
            if "cancelFullscreenOnEsc=" in ini:
                ini = re.sub(r"cancelFullscreenOnEsc=\w+", "cancelFullscreenOnEsc=false", ini)
            else:
                ini += "\ncancelFullscreenOnEsc=false\n"
            with open(PS3_GUI_INI_FILE, "w", encoding="utf-8") as f:
                f.write(ini)
    else:
        if os.path.exists(PS3_DEFAULT_PAD_FILE):
            try:
                os.remove(PS3_DEFAULT_PAD_FILE)
            except Exception:
                pass

def apply_mouse_controls_ps4(enabled: bool) -> None:
    os.makedirs(PS4_INPUT_DIR, exist_ok=True)
    if enabled:
        pad_ini = """[Controls]
mouse_to_joystick = left
mouse_movement_params = 0.5, 1.0, 0.125
cross = space, mouse1
circle = escape, mouse3
square = e
triangle = f
r1 = lshift, mouse2
r2 = lctrl
l1 = q, mwheelup
l2 = z, mwheeldown
options = return
touchpad = tab
axis_left_x_minus = a
axis_left_x_plus = d
axis_left_y_minus = w
axis_left_y_plus = s
pad_up = up
pad_down = down
pad_left = left
pad_right = right
"""
        with open(PS4_DEFAULT_PAD_FILE, "w", encoding="utf-8") as f:
            f.write(pad_ini)
    else:
        if os.path.exists(PS4_DEFAULT_PAD_FILE):
            try:
                os.remove(PS4_DEFAULT_PAD_FILE)
            except Exception:
                pass

def update_ps4_config(width: int, height: int, fullscreen: bool, lang_code: str) -> None:
    os.makedirs(PATHS.ps4_user_dir, exist_ok=True)
    ps4_lang_id = SUPPORTED_LANGUAGES.get(lang_code, SUPPORTED_LANGUAGES["EN"]).ps4_code
    fs_str = "true" if fullscreen else "false"

    if os.path.exists(PATHS.ps4_cfg_file):
        with open(PATHS.ps4_cfg_file, "r", encoding="utf-8", errors="ignore") as f:
            toml = f.read()
        toml = re.sub(r"(?m)^(\s*Fullscreen\s*=\s*)\w+", rf"\g<1>{fs_str}", toml)
        toml = re.sub(r"(?m)^(\s*screenWidth\s*=\s*)\d+", rf"\g<1>{width}", toml)
        toml = re.sub(r"(?m)^(\s*screenHeight\s*=\s*)\d+", rf"\g<1>{height}", toml)
        toml = re.sub(r"(?m)^(\s*consoleLanguage\s*=\s*)\d+", rf"\g<1>{ps4_lang_id}", toml)
    else:
        toml = (
            "[General]\n"
            f"Fullscreen = {fs_str}\n"
            "ShowSplash = false\n"
            "playTime = 0\n\n"
            "[GPU]\n"
            f"screenWidth = {width}\n"
            f"screenHeight = {height}\n"
            "nullGpu = false\n\n"
            "[Settings]\n"
            f"consoleLanguage = {ps4_lang_id}\n"
        )

    with open(PATHS.ps4_cfg_file, "w", encoding="utf-8") as f:
        f.write(toml)

def find_ps4_eboot() -> Optional[str]:
    if not os.path.exists(PATHS.ps4_game_dir):
        return None
    for root, _, files in os.walk(PATHS.ps4_game_dir):
        for fname in files:
            if fname.lower() == "eboot.bin":
                return os.path.join(root, fname)
    return None
import webview

def get_ui_html_path() -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bundled = os.path.join(sys._MEIPASS, "ui.html")
        if os.path.exists(bundled):
            return bundled
    return os.path.join(PATHS.root, "ui.html")

class LauncherAPI:
    def __init__(self) -> None:
        os.makedirs(PATHS.ps3_game_dir, exist_ok=True)
        os.makedirs(PATHS.ps4_game_dir, exist_ok=True)
        os.makedirs(PATHS.servers_dir, exist_ok=True)
        self.prefs = UserPrefs.load()
        self.forced_season = "auto"
        self.current_rpc_loc = "launcher"
        self.discord = DiscordIPCClient(self.prefs.discord_client_id)
        self._sync_rpc("launcher")

    def _active_season(self) -> str:
        if PATHS.is_dev and self.forced_season != "auto":
            return self.forced_season
        if self.prefs.theme_mode == "off":
            return "default"
        return detect_current_season()

    def _sync_rpc(self, loc_key: str) -> None:
        self.current_rpc_loc = loc_key
        if not self.prefs.discord_rpc_enabled:
            self.discord.close()
            return
        self.discord.set_location(self.prefs.lang, loc_key, self.prefs.platform)

    def _find_ps3_eboot(self) -> Optional[str]:
        if os.path.exists(PATHS.ps3_hdd_game):
            for d in os.listdir(PATHS.ps3_hdd_game):
                if "_USER" not in d:
                    p = os.path.join(PATHS.ps3_hdd_game, d, "USRDIR", "EBOOT.BIN")
                    if os.path.exists(p):
                        return p
        if os.path.exists(PATHS.ps3_game_dir):
            for root, _, files in os.walk(PATHS.ps3_game_dir):
                if "EBOOT.BIN" in files:
                    return os.path.join(root, "EBOOT.BIN")
        return None

    def _detect_patch_ver(self) -> str:
        t = LOCALES[self.prefs.lang]
        if self.prefs.platform == "PS4":
            e4 = find_ps4_eboot()
            return f"{t['patch_ver']}PS4 ({os.path.basename(os.path.dirname(e4))})" if e4 else f"{t['patch_ver']}PS4 (No EBOOT)"
        if os.path.exists(PATHS.ps3_hdd_game):
            for d in os.listdir(PATHS.ps3_hdd_game):
                sfo = os.path.join(PATHS.ps3_hdd_game, d, "PARAM.SFO")
                if os.path.exists(sfo) and "_USER" not in d:
                    try:
                        with open(sfo, "rb") as f:
                            m = re.search(rb"01\.\d{2}", f.read())
                        if m:
                            return f"{t['patch_ver']}{m.group(0).decode()} ({d})"
                    except Exception:
                        pass
        return f"{t['patch_ver']}{t['patch_base']}"

    def _get_status_info(self) -> Tuple[bool, str]:
        t = LOCALES[self.prefs.lang]
        if self.prefs.platform == "PS4":
            if not os.path.exists(PATHS.ps4_emu_exe):
                return False, t["status_no_emu_ps4"]
            if not find_ps4_eboot():
                return False, t["status_no_game_ps4"]
            return True, t["status_ready_ps4"]
        if not os.path.exists(PATHS.ps3_emu_exe):
            return False, t["status_no_emu_ps3"]
        if not self._find_ps3_eboot():
            return False, t["status_no_game_ps3"]
        return True, t["status_ready_ps3"]

    def _read_rpcn_creds(self) -> Tuple[str, str]:
        path = PATHS.local_rpcn if os.path.exists(PATHS.local_rpcn) else PATHS.emu_rpcn
        user, pwd = "", ""
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                c = f.read()
            u = re.search(r"^NPID:\s*(.+)$", c, re.M)
            p = re.search(r"^Password:\s*(.+)$", c, re.M)
            if u:
                user = u.group(1).strip()
            if p:
                pwd = p.group(1).strip()
        return user, pwd

    def _list_backups(self) -> List[str]:
        if os.path.exists(PATHS.backups_dir):
            return sorted([d for d in os.listdir(PATHS.backups_dir) if d.startswith("save_")], reverse=True)
        return []
    def get_initial_state(self) -> Dict[str, Any]:
        ready, status_text = self._get_status_info()
        user, pwd = self._read_rpcn_creds()
        return {
            "lang": self.prefs.lang,
            "platform": self.prefs.platform,
            "theme_mode": self.prefs.theme_mode,
            "active_season": self._active_season(),
            "is_dev": PATHS.is_dev,
            "server_preset": self.prefs.server_preset,
            "custom_server_url": self.prefs.custom_server_url,
            "rpcn_enabled": self.prefs.rpcn_enabled,
            "rpcn_user": user,
            "rpcn_pass": pwd,
            "mouse_support": self.prefs.mouse_support,
            "discord_rpc_enabled": self.prefs.discord_rpc_enabled,
            "patch_version": self._detect_patch_ver(),
            "game_ready": ready,
            "status_text": status_text,
            "texts": LOCALES[self.prefs.lang],
            "rpc_locations": RPC_LOCATIONS.get(self.prefs.lang, RPC_LOCATIONS["EN"]),
            "current_rpc_loc": self.current_rpc_loc,
            "backups": self._list_backups(),
            "first_run": False,
        }

    def minimize_window(self) -> None:
        if _MAIN_WINDOW:
            _MAIN_WINDOW.minimize()

    def toggle_maximize(self) -> None:
        if self.window:
            self.window.toggle_fullscreen()

    def close_window(self) -> None:
        self.discord.close()
        if _MAIN_WINDOW:
            _MAIN_WINDOW.destroy()

    def set_platform(self, plat: str) -> Dict[str, Any]:
        self.prefs.platform = plat
        self.prefs.save()
        self._sync_rpc(self.current_rpc_loc)
        return self.get_initial_state()

    def set_language(self, lang: str) -> Dict[str, Any]:
        if lang in LOCALES:
            self.prefs.lang = lang
            self.prefs.save()
            self._sync_rpc(self.current_rpc_loc)
        return self.get_initial_state()

    def set_theme_mode(self, mode: str) -> str:
        self.prefs.theme_mode = mode
        self.prefs.save()
        return self._active_season()

    def set_dev_season(self, season: str) -> str:
        self.forced_season = season
        return self._active_season()

    def set_rpc_location(self, loc_key: str) -> None:
        self._sync_rpc(loc_key)

    def save_settings(self, data: Dict[str, Any]) -> None:
        t = LOCALES[self.prefs.lang]
        lang_spec = SUPPORTED_LANGUAGES.get(self.prefs.lang, SUPPORTED_LANGUAGES["EN"])
        res_map = {"720p (100%)": ("100", 1280, 720), "1080p (150%)": ("150", 1920, 1080), "2K (200%)": ("200", 2560, 1440)}
        scale, ps4_w, ps4_h = res_map.get(data.get("resolution", "2K (200%)"), ("200", 2560, 1440))
        aa, af = [("Disabled", "2"), ("Disabled", "8"), ("Auto", "16")][data.get("gfx_idx", 1)]
        fps_limit = "30" if data.get("fps_idx", 0) == 0 else "Off"
        fs_bool = data.get("win_idx", 0) == 0
        fs_str = "true" if fs_bool else "false"
        rpcn_on = bool(data.get("rpcn_enabled", True))

        if os.path.exists(PATHS.ps3_cfg_file):
            with open(PATHS.ps3_cfg_file, "r", encoding="utf-8") as f:
                txt = f.read()
            txt = re.sub(r"(?m)^(\s*Language:\s*).*", rf"\g<1>{lang_spec.ps3_name}", txt)
            txt = re.sub(r"(?m)^(\s*Renderer:\s*).*", rf"\g<1>{data.get('renderer', 'Vulkan')}", txt)
            txt = re.sub(r"(?m)^(\s*Resolution Scale:\s*)\d+", rf"\g<1>{scale}", txt)
            txt = re.sub(r"(?m)^(\s*Anti-Aliasing:\s*).*", rf"\g<1>{aa}", txt)
            txt = re.sub(r"(?m)^(\s*Anisotropic Filter Override:\s*)\d+", rf"\g<1>{af}", txt)
            txt = re.sub(r"(?m)^(\s*Frame Limit:\s*).*", rf"\g<1>{fps_limit}", txt)
            txt = re.sub(r"(?m)^(\s*Start Fullscreen:\s*)\w+", rf"\g<1>{fs_str}", txt)
            txt = re.sub(r"(?m)^(\s*Write Color Buffers:\s*)\w+", r"\g<1>true", txt)
            txt = re.sub(r"(?m)^(\s*Read Color Buffers:\s*)\w+", r"\g<1>true", txt)
            txt = re.sub(r"(?m)^(\s*Network active:\s*)\w+", rf"\g<1>{'true' if rpcn_on else 'false'}", txt)
            txt = re.sub(r"(?m)^(\s*PSN status:\s*).*", rf"\g<1>{'RPCN' if rpcn_on else 'Disconnected'}", txt)
            with open(PATHS.ps3_cfg_file, "w", encoding="utf-8") as f:
                f.write(txt)

        update_ps4_config(ps4_w, ps4_h, fs_bool, self.prefs.lang)
        mouse_on = bool(data.get("mouse_support", True))
        apply_mouse_controls_ps3(mouse_on)
        apply_mouse_controls_ps4(mouse_on)

        self.prefs.mouse_support = mouse_on
        self.prefs.discord_rpc_enabled = bool(data.get("discord_rpc_enabled", True))
        self.prefs.rpcn_enabled = rpcn_on
        self.prefs.server_preset = data.get("server_preset", "Offline")
        self.prefs.custom_server_url = data.get("custom_server_url", "").strip()
        self.prefs.save()
        self._sync_rpc(self.current_rpc_loc)

        user = data.get("rpcn_user", "").strip()
        pwd = data.get("rpcn_pass", "").strip()
        if rpcn_on and user:
            os.makedirs(PATHS.ps3_cfg_dir, exist_ok=True)
            rpcn_data = f"Version: 1\nHost: np.rpcs3.net\nNPID: {user}\nPassword: {pwd}\nToken: \"\"\nHosts:\n  - Official RPCN Server|np.rpcs3.net\n"
            with open(PATHS.local_rpcn, "w", encoding="utf-8") as f:
                f.write(rpcn_data)
            shutil.copy2(PATHS.local_rpcn, PATHS.emu_rpcn)

        messagebox.showinfo(t["ok_title"], t["msg_saved"])
    def patch_eboot(self, preset: str, url: str) -> None:
        t = LOCALES[self.prefs.lang]
        eboot = self._find_ps3_eboot()
        if not eboot:
            messagebox.showerror(t["err_title"], t["status_no_game_ps3"])
            return
        if not url.strip():
            self.restore_eboot()
            return
        ok, info = patch_eboot_url(eboot, url)
        if ok:
            messagebox.showinfo(t["ok_title"], f"{t['msg_patch_ok']}{url} (x{info})")
        else:
            messagebox.showwarning(t["err_title"], t["msg_patch_enc"])

    def restore_eboot(self) -> None:
        t = LOCALES[self.prefs.lang]
        eboot = self._find_ps3_eboot()
        if eboot and restore_eboot_backup(eboot):
            messagebox.showinfo(t["ok_title"], t["msg_eboot_restored"])
        else:
            messagebox.showinfo(t["ok_title"], t["msg_no_bak"])

    def register_rpcn(self) -> Dict[str, str]:
        t = LOCALES[self.prefs.lang]
        if os.path.exists(PATHS.ps3_emu_exe):
            messagebox.showinfo("RPCN", t["msg_reg"])
            subprocess.run([PATHS.ps3_emu_exe], cwd=PATHS.ps3_emu_dir)
            if os.path.exists(PATHS.emu_rpcn):
                shutil.copy2(PATHS.emu_rpcn, PATHS.local_rpcn)
        u, p = self._read_rpcn_creds()
        return {"user": u, "pass": p}

    def open_game_folder(self) -> None:
        d = PATHS.ps4_game_dir if self.prefs.platform == "PS4" else PATHS.ps3_game_dir
        os.makedirs(d, exist_ok=True)
        os.startfile(d)

    def open_emu_folder(self) -> None:
        d = PATHS.ps4_emu_dir if self.prefs.platform == "PS4" else PATHS.ps3_emu_dir
        os.makedirs(d, exist_ok=True)
        os.startfile(d)

    def open_emu_gui(self) -> None:
        exe = PATHS.ps4_emu_exe if self.prefs.platform == "PS4" else PATHS.ps3_emu_exe
        cwd = PATHS.ps4_emu_dir if self.prefs.platform == "PS4" else PATHS.ps3_emu_dir
        if os.path.exists(exe):
            subprocess.Popen([exe], cwd=cwd)

    def run_health_check(self) -> None:
        t = LOCALES[self.prefs.lang]
        issues = []
        if not os.path.exists(PATHS.ps3_emu_exe):
            issues.append(t["status_no_emu_ps3"])
        if not self._find_ps3_eboot():
            issues.append(t["status_no_game_ps3"])
        if any(ord(c) > 127 for c in PATHS.root):
            issues.append(f"Non-Latin path: {PATHS.root}")
        messagebox.showinfo(t["ok_title"], "\n".join(issues) if issues else "OK!")

    def clear_shader_cache(self) -> None:
        t = LOCALES[self.prefs.lang]
        if os.path.exists(PATHS.ps3_cache_dir):
            shutil.rmtree(PATHS.ps3_cache_dir, ignore_errors=True)
            os.makedirs(PATHS.ps3_cache_dir, exist_ok=True)
        messagebox.showinfo(t["ok_title"], t["msg_cache_ok"])

    def install_pkg_folder(self) -> str:
        t = LOCALES[self.prefs.lang]
        folder = filedialog.askdirectory()
        if not folder:
            return self._detect_patch_ver()
        pkgs = sorted([os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".pkg")])
        if not pkgs:
            messagebox.showwarning(t["err_title"], t["msg_no_pkg"])
            return self._detect_patch_ver()
        exe = PATHS.ps4_emu_exe if self.prefs.platform == "PS4" else PATHS.ps3_emu_exe
        cwd = PATHS.ps4_emu_dir if self.prefs.platform == "PS4" else PATHS.ps3_emu_dir
        flag = "-p" if self.prefs.platform == "PS4" else "--installpkg"
        for pkg in pkgs:
            subprocess.run([exe, flag, pkg], cwd=cwd)
        messagebox.showinfo(t["ok_title"], f"{t['msg_pkg_done']}{len(pkgs)}")
        return self._detect_patch_ver()

    def backup_saves(self) -> List[str]:
        t = LOCALES[self.prefs.lang]
        stamp = datetime.now().strftime("save_%Y-%m-%d_%H-%M-%S")
        dest = os.path.join(PATHS.backups_dir, stamp)
        os.makedirs(dest, exist_ok=True)
        if os.path.exists(PATHS.ps3_savedata):
            shutil.copytree(PATHS.ps3_savedata, os.path.join(dest, "savedata"), dirs_exist_ok=True)
        if os.path.exists(PATHS.ps4_savedata):
            shutil.copytree(PATHS.ps4_savedata, os.path.join(dest, "ps4_savedata"), dirs_exist_ok=True)
        messagebox.showinfo(t["ok_title"], t["msg_backup_ok"] + stamp)
        return self._list_backups()

    def restore_saves(self, name: str) -> None:
        t = LOCALES[self.prefs.lang]
        src = os.path.join(PATHS.backups_dir, name)
        if name != "---" and os.path.exists(src):
            if os.path.exists(os.path.join(src, "savedata")):
                shutil.copytree(os.path.join(src, "savedata"), PATHS.ps3_savedata, dirs_exist_ok=True)
            messagebox.showinfo(t["ok_title"], t["msg_restore_ok"])

    def delete_saves(self) -> None:
        t = LOCALES[self.prefs.lang]
        if messagebox.askyesno(t["err_title"], t["msg_del_confirm"]):
            if os.path.exists(PATHS.ps3_savedata):
                shutil.rmtree(PATHS.ps3_savedata, ignore_errors=True)
                os.makedirs(PATHS.ps3_savedata, exist_ok=True)
            messagebox.showinfo(t["ok_title"], t["msg_del_ok"])

    def enable_rpcs3_debug(self) -> None:
        t = LOCALES[self.prefs.lang]
        os.makedirs(os.path.dirname(PS3_GUI_INI_FILE), exist_ok=True)
        with open(PS3_GUI_INI_FILE, "a", encoding="utf-8") as f:
            f.write("\n[Meta]\nshowDebugTab=true\n")
        messagebox.showinfo(t["ok_title"], t["dev_rpcs3_dbg_ok"])

    def inspect_system(self) -> None:
        messagebox.showinfo(
            "Inspector",
            f"Platform: {self.prefs.platform}\nPS3 EBOOT: {self._find_ps3_eboot()}\nPS4 EBOOT: {find_ps4_eboot()}",
        )

    def force_rpc_popup(self) -> None:
        self._sync_rpc(self.current_rpc_loc)
        time.sleep(0.4)
        err = getattr(self.discord, "last_error", "unknown")
        messagebox.showinfo(
            "Discord RPC Debug",
            f"Client ID: {self.discord.client_id}\n"
            f"Connected: {self.discord.connected}\n"
            f"Status: {err}",
        )

    def launch_game(self) -> str:
        t = LOCALES[self.prefs.lang]
        if self.prefs.platform == "PS4":
            e4 = find_ps4_eboot()
            if not os.path.exists(PATHS.ps4_emu_exe) or not e4:
                messagebox.showerror(t["err_title"], t["status_no_game_ps4"])
                return self.current_rpc_loc
            self._sync_rpc("pod")
            subprocess.Popen([PATHS.ps4_emu_exe, "-g", e4], cwd=PATHS.ps4_emu_dir)
            return "pod"

        e3 = self._find_ps3_eboot()
        if not os.path.exists(PATHS.ps3_emu_exe) or not e3:
            messagebox.showerror(t["err_title"], t["status_no_game_ps3"])
            return self.current_rpc_loc
        if self.prefs.rpcn_enabled and os.path.exists(PATHS.local_rpcn):
            os.makedirs(PATHS.ps3_cfg_dir, exist_ok=True)
            shutil.copy2(PATHS.local_rpcn, PATHS.emu_rpcn)
        self._sync_rpc("pod")
        subprocess.Popen([PATHS.ps3_emu_exe, "--no-gui", e3], cwd=PATHS.ps3_emu_dir)
        return "pod"

_MAIN_WINDOW: Optional[webview.Window] = None

if __name__ == "__main__":
    api = LauncherAPI()
    _MAIN_WINDOW = webview.create_window(
        "Craft & Stitch",
        url=get_ui_html_path(),
        js_api=api,
        width=980,
        height=640,
        frameless=True,
        easy_drag=False,
        resizable=False,
    )
    webview.start()
