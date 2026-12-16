# LBP 3 for PC — Portable RPCS3 Launcher (EN / RU)

A ready-to-use portable **RPCS3** setup with pre-configured graphics (Vulkan, fixed color buffers & fonts) and one-click `.bat` scripts to configure and launch **LittleBigPlanet 3** without the emulator GUI.

Готовая портативная сборка **RPCS3** с преднастроенной графикой (Vulkan, исправленные буферы цвета и шрифты) и удобными `.bat`-скриптами для настройки и запуска **LittleBigPlanet 3** в один клик без лишних окон эмулятора.

---

## 🇺🇸 English Instructions

### Folder Structure
* **`eml/`** — pre-configured RPCS3 emulator.
* **`game/`** — directory for your game files.
* **`tools/Save_Manager.bat`** — interactive save manager (backup, restore, and reset Sackboy profile & saves).
* **`Setup.bat`** — setup wizard (language, resolution up to 2K, graphics preset, FPS limit, window mode, and RPCN account setup/registration).
* **`Play.bat`** — one-click game launcher (`--no-gui`).

### How to Run
1. **Download and extract** the repository to a folder **without non-Latin characters** in the path (e.g., `C:\Games\LBP3`).
2. **Add the game:** place your extracted PS3 game files (`PS3_GAME`, `PS3_UPDATE`, `PS3_DISC.SFB`, or the game folder itself) inside the **`game`** directory.
3. **Run `Setup.bat` first (required before initial launch):**
   * Choose your preferred language (**Russian** or **English**).
   * Select screen resolution (**720p**, **1080p**, or **2K**), graphics preset, frame limit (**30 FPS** is recommended for proper game physics), and window mode.
   * Configure **RPCN**: enter existing credentials (saved to `rpcn.yml` next to `Play.bat`) or open RPCS3 to register a new RPCN account via email.
4. **Run `Play.bat`** to launch the game directly without the emulator GUI.

### Save Management
Run **`tools\Save_Manager.bat`** to:
* Create a timestamped backup of your character profile and progress (stored in `backups/`).
* Restore saves from an existing backup.
* Wipe all saves and reset your character profile.

---

## 🇷🇺 Инструкция на русском

### Структура папок
* **`eml/`** — предварительно настроенный эмулятор RPCS3.
* **`game/`** — папка для файлов вашей игры.
* **`tools/Save_Manager.bat`** — менеджер сохранений (резервное копирование, восстановление и сброс профиля Сэкбоя).
* **`Setup.bat`** — мастер первоначальной настройки (язык, разрешение до 2K, пресет графики, лимит FPS, режим экрана, а также вход или регистрация аккаунта RPCN).
* **`Play.bat`** — запуск игры в один клик (`--no-gui`).

### Как запустить
1. **Скачайте сборку** и распакуйте её в любую папку **без русских букв в пути** (например, `C:\Games\LBP3`).
2. **Добавьте игру:** поместите распакованные файлы игры (`PS3_GAME`, `PS3_UPDATE`, `PS3_DISC.SFB` или папку с игрой целиком) внутрь папки **`game`**.
   > **Важно про язык игры:** для запуска с русской озвучкой и текстом используйте европейский образ **`LittleBigPlanet 3 (Europe) (EnFrDeEsItNlPtSvNoDaFiPlRu)`** (`BCES02068` / `BCES01663`). В американских (`USA`) и британских (`UK`) версиях русский язык отсутствует на уровне диска.
3. **Запустите `Setup.bat` (обязательно перед первым стартом):**
   * Выберите язык интерфейса и игры (**Русский** или **English**).
   * Выберите разрешение экрана (**720p**, **1080p** или **2K**), пресет графики, лимит кадров (**30 FPS** рекомендуется для корректной физики) и режим экрана.
   * Настройте **RPCN**: введите логин и пароль от существующего аккаунта (сохранятся в `rpcn.yml` рядом с `Play.bat`) или откройте RPCS3 для регистрации нового аккаунта по Email.
4. **Запустите `Play.bat`** — игра откроется напрямую без главного окна эмулятора.

### Управление сохранениями
Запустите **`tools\Save_Manager.bat`**, чтобы:
* Создать резервную копию профиля и прогресса (сохраняется в папку `backups/` с датой и временем).
* Восстановить сохранения из выбранного бэкапа.
* Полностью сбросить прогресс и профиль персонажа.
