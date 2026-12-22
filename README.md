# 🧶 Craft & Stitch — LittleBigPlanet 3 PC Launcher

**Craft & Stitch** is a portable, all-in-one desktop launcher for **LittleBigPlanet 3** on PC, supporting both **PS3 (`RPCS3`)** and **PS4 (`shadPS4`)** builds with a handmade craft-inspired UI, seasonal themes, live Discord Rich Presence, and built-in server/save tools.

---

## ✨ Key Features / Основные возможности

- **🎨 Craft & Stitch UI (`Craft_n_Stitch.exe`):** Frameless craft-styled interface with stitched cards, animated sticker buttons, and automatic seasonal themes with live particle effects (*Winter, Spring, Summer, Autumn*).
- **🎮 Dual Platform Support (`PS3` & `PS4`):** Switch seamlessly between **RPCS3** (`game/`) and **shadPS4** (`game_ps4/`).
- **💬 Live Discord Rich Presence:** Automatically displays your current activity and location in Discord (*In Launcher*, *Playing in Pod*, *Playing in Create Mode*, *Playing Story Mode*, *Playing Community Levels*).
- **🌐 8 Built-in Languages:** English (`EN`), Russian (`RU`), Ukrainian (`UK`), German (`DE`), French (`FR`), Spanish (`ES`), Polish (`PL`), and Japanese (`JA`).
- **🌍 Custom Server Patcher & RPCN:** Patch `EBOOT.BIN` with custom server URLs (*Beacon / LBP Union*, *Bonsai / Refresh*, or any custom URL) with automatic `.orig_bak` backup & one-click restore, plus RPCN account setup.
- **🖱️ Mouse & Keyboard Presets:** Optional mouse support in Create Mode & Popit menus alongside full keyboard/gamepad controls.
- **🧰 Built-in Maintenance Tools:** Batch `.pkg` update/DLC installer, shader cache & log cleaner, build health diagnostics, and Sackboy profile/save backup manager.

---

## 🚀 Quick Start (English)

1. **Download & Extract** the release archive into a folder **without non-Latin characters** in its path (e.g., `C:\Games\Craft_n_Stitch`).
2. **Add Your Game Files:**
   - **PS3 (`RPCS3`):** Place your unpacked `PS3_GAME` folder (containing `EBOOT.BIN`) into `game/` (or `game_ps3/`), and install the PS3 firmware (`PS3UPDAT.PUP`) via **GUI Emulator -> File -> Install Firmware**.
   - **PS4 (`shadPS4`, optional):** Place your unpacked game folder (`CUSA...` containing `eboot.bin`) into `game_ps4/`.
3. **Launch `Craft_n_Stitch.exe`:**
   - Choose your preferred language, platform (`PS3` / `PS4`), resolution (`720p / 1080p / 2K`), and graphics API (`Vulkan / OpenGL`).
   - Optionally enter a private server URL and click **Patch EBOOT.BIN**, or configure your **RPCN** credentials.
   - Click **Save All Settings** and hit **PLAY**.

---

## 🚀 Быстрый старт (Русский)

1. **Скачайте и распакуйте** архив релиза в папку **без русских букв в пути** (например, `C:\Games\Craft_n_Stitch`).
2. **Добавьте файлы игры:**
   - **Для PS3 (`RPCS3`):** поместите распакованную папку игры (`PS3_GAME` с `EBOOT.BIN`) в `game/` (или `game_ps3/`), а прошивку `PS3UPDAT.PUP` установите через **GUI эмулятора -> File -> Install Firmware**.
   - **Для PS4 (`shadPS4`, опционально):** поместите распакованную папку игры (`CUSA...` с `eboot.bin`) в `game_ps4/`.
3. **Запустите `Craft_n_Stitch.exe`:**
   - Выберите язык, платформу (`PS3` / `PS4`), разрешение (`720p / 1080p / 2K`) и графический API (`Vulkan / OpenGL`).
   - При желании укажите адрес приватного сервера и нажмите **«Пропатчить EBOOT.BIN»**, либо введите логин и пароль **RPCN**.
   - Нажмите **«Сохранить все настройки»** и кнопку **«ИГРАТЬ»**.

---

## 🌍 Short Guide in Other Languages

- **🇺🇦 Українська:** Розпакуйте збірку в папку без кирилиці в шляху (напр. `C:\Games\Craft_n_Stitch`), помістіть файли гри в `game/` (PS3) або `game_ps4/` (PS4), встановіть прошивку `PS3UPDAT.PUP` через GUI емулятора та запустіть `Craft_n_Stitch.exe`.
- **🇩🇪 Deutsch:** Entpacke das Archiv in einen Pfad ohne Sonderzeichen (z. B. `C:\Games\Craft_n_Stitch`), kopiere die Spieldateien nach `game/` (PS3) oder `game_ps4/` (PS4), installiere `PS3UPDAT.PUP` über die Emulator-GUI und starte `Craft_n_Stitch.exe`.
- **🇫🇷 Français:** Extrayez l'archive dans un dossier sans caractères spéciaux (ex. `C:\Games\Craft_n_Stitch`), placez les fichiers du jeu dans `game/` (PS3) ou `game_ps4/` (PS4), installez `PS3UPDAT.PUP` via l'interface de l'émulateur et lancez `Craft_n_Stitch.exe`.
- **🇪🇸 Español:** Extrae el archivo en una ruta sin caracteres especiales (ej. `C:\Games\Craft_n_Stitch`), coloca los archivos del juego en `game/` (PS3) o `game_ps4/` (PS4), instala `PS3UPDAT.PUP` desde la interfaz del emulador y ejecuta `Craft_n_Stitch.exe`.
- **🇵🇱 Polski:** Rozpakuj archiwum do folderu bez polskich znaków w ścieżce (np. `C:\Games\Craft_n_Stitch`), umieść pliki gry w `game/` (PS3) lub `game_ps4/` (PS4), zainstaluj `PS3UPDAT.PUP` przez GUI emulatora i uruchom `Craft_n_Stitch.exe`.
- **🇯🇵 日本語:** 日本語や全角文字を含まないフォルダ（例: `C:\Games\Craft_n_Stitch`）に解凍し、ゲームファイルを `game/`（PS3）または `game_ps4/`（PS4）に配置します。エミュレータのGUIからファームウェア（`PS3UPDAT.PUP`）をインストール後、`Craft_n_Stitch.exe` を起動してください。

---

## 🛠️ Building from Source

```bash
pip install pywebview pypresence pillow pyinstaller
pyinstaller --noconsole --onefile --icon="icn.ico" --add-data "ui.html;." --name "Craft_n_Stitch" launcher.py
```
