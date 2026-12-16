@echo off
chcp 65001 >nul
set "ROOT=%~dp0"
set "EMU=%ROOT%eml\rpcs3.exe"
set "MARKER=%ROOT%eml\config\.setup_done"
if not exist "%MARKER%" (
    echo [WARNING] Please run Setup.bat first to configure graphics and language!
    echo [ВНИМАНИЕ] Сначала запустите Setup.bat для настройки графики и языка!
    pause
    exit /b
)
if exist "%ROOT%rpcn.yml" copy /y "%ROOT%rpcn.yml" "%ROOT%eml\config\rpcn.yml" >nul
if not exist "%EMU%" (
    echo [ERROR] rpcs3.exe not found in eml folder!
    pause
    exit /b
)
set "EBOOT="
for /r "%ROOT%game" %%F in (EBOOT.BIN) do if exist "%%F" set "EBOOT=%%F"
if not defined EBOOT (
    echo [ERROR] Game not found! Put your game folder ^(PS3_GAME^) inside the game folder.
    pause
    exit /b
)
start "" "%EMU%" --no-gui "%EBOOT%"
