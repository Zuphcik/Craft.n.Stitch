@echo off
chcp 65001 >nul
title RPCS3 Setup

set "ROOT=%~dp0"
set "EMU_DIR=%ROOT%eml"
set "CFG_DIR=%EMU_DIR%\config"
set "CFG_FILE=%CFG_DIR%\config.yml"
if not exist "%CFG_FILE%" set "CFG_FILE=%EMU_DIR%\config.yml"
set "LOCAL_RPCN=%ROOT%rpcn.yml"
set "PLAY_BAT=%ROOT%Play.bat"
set "MARKER=%CFG_DIR%\.setup_done"

echo ==================================================
echo   Choose Language / Выберите язык
echo ==================================================
echo   1 - Русский (Russian)
echo   2 - English (Английский)
echo ==================================================
set /p "LANG_CHOICE=Select / Выберите (1-2) [default 2]: "

set "UI_LANG=RU"
set "PS3_LANG=Russian"
if "%LANG_CHOICE%"=="2" goto :SET_EN
goto :CHECK_CFG

:SET_EN
set "UI_LANG=EN"
set "PS3_LANG=English ^(US^)"

:CHECK_CFG
if not exist "%CFG_FILE%" goto :ERR_CFG
goto :STEP_1

:ERR_CFG
if "%UI_LANG%"=="RU" echo [ОШИБКА] Файл config.yml не найден в eml\config\ или eml\!
if "%UI_LANG%"=="EN" echo [ERROR] config.yml not found in eml\config\ or eml\!
pause
exit /b

:STEP_1
echo.
if "%UI_LANG%"=="EN" goto :STEP_1_EN
echo ==================================================
echo   1. Выберите разрешение экрана (макс. 2K)
echo ==================================================
echo   1 - 720p  (100%% - для слабых ПК и ноутбуков)
echo   2 - 1080p (150%% - Full HD)
echo   3 - 2K    (200%% - рекомендуется)
echo ==================================================
set /p "RES_CHOICE=Введите цифру (1-3) [по умолч. 3]: "
goto :STEP_1_SET

:STEP_1_EN
echo ==================================================
echo   1. Select Screen Resolution (max 2K)
echo ==================================================
echo   1 - 720p  (100%% - Low-end PC / Laptop)
echo   2 - 1080p (150%% - Full HD)
echo   3 - 2K    (200%% - Recommended)
echo ==================================================
set /p "RES_CHOICE=Enter number (1-3) [default 3]: "

:STEP_1_SET
set "SCALE=200"
if "%RES_CHOICE%"=="1" set "SCALE=100"
if "%RES_CHOICE%"=="2" set "SCALE=150"
if "%RES_CHOICE%"=="3" set "SCALE=200"

:STEP_2
echo.
if "%UI_LANG%"=="EN" goto :STEP_2_EN
echo ==================================================
echo   2. Пресет качества и производительности
echo ==================================================
echo   1 - Низкий  (Без сглаживания, AF 2x - макс. FPS)
echo   2 - Средний (Без сглаживания, AF 8x)
echo   3 - Высокий (Сглаживание Auto, AF 16x)
echo ==================================================
set /p "GFX_CHOICE=Введите цифру (1-3) [по умолч. 2]: "
goto :STEP_2_SET

:STEP_2_EN
echo ==================================================
echo   2. Graphics and Performance Preset
echo ==================================================
echo   1 - Low    (No AA, AF 2x - Max FPS)
echo   2 - Medium (No AA, AF 8x)
echo   3 - High   (Auto AA, AF 16x)
echo ==================================================
set /p "GFX_CHOICE=Enter number (1-3) [default 2]: "

:STEP_2_SET
set "AA=Disabled"
set "AF=8"
if "%GFX_CHOICE%"=="1" set "AA=Disabled" & set "AF=2"
if "%GFX_CHOICE%"=="2" set "AA=Disabled" & set "AF=8"
if "%GFX_CHOICE%"=="3" set "AA=Auto" & set "AF=16"

:STEP_3
echo.
if "%UI_LANG%"=="EN" goto :STEP_3_EN
echo ==================================================
echo   3. Лимит кадров (FPS)
echo ==================================================
echo   1 - 30 FPS (Стандарт, правильная физика в LBP)
echo   2 - Без ограничений (Off - для плавности/тестов)
echo ==================================================
set /p "FPS_CHOICE=Введите цифру (1-2) [по умолч. 1]: "
goto :STEP_3_SET

:STEP_3_EN
echo ==================================================
echo   3. Frame Limit (FPS)
echo ==================================================
echo   1 - 30 FPS (Standard, proper physics in LBP)
echo   2 - Unlimited (Off - for smoothness/testing)
echo ==================================================
set /p "FPS_CHOICE=Enter number (1-2) [default 1]: "

:STEP_3_SET
set "FPS_LIMIT=30"
if "%FPS_CHOICE%"=="1" set "FPS_LIMIT=30"
if "%FPS_CHOICE%"=="2" set "FPS_LIMIT=Off"

:STEP_4
echo.
if "%UI_LANG%"=="EN" goto :STEP_4_EN
echo ==================================================
echo   4. Режим экрана при запуске
echo ==================================================
echo   1 - На весь экран (Fullscreen)
echo   2 - В окне (Windowed)
echo ==================================================
set /p "WIN_CHOICE=Введите цифру (1-2) [по умолч. 1]: "
goto :STEP_4_SET

:STEP_4_EN
echo ==================================================
echo   4. Window Mode on Launch
echo ==================================================
echo   1 - Fullscreen
echo   2 - Windowed
echo ==================================================
set /p "WIN_CHOICE=Enter number (1-2) [default 1]: "

:STEP_4_SET
set "FULLSCREEN=true"
if "%WIN_CHOICE%"=="1" set "FULLSCREEN=true"
if "%WIN_CHOICE%"=="2" set "FULLSCREEN=false"

powershell -NoProfile -Command "$utf8NoBom = New-Object System.Text.UTF8Encoding $false; $p=$env:CFG_FILE; $t=[System.IO.File]::ReadAllText($p, $utf8NoBom); $t=$t -replace '(?m)^(\s*Language:\s*).*', ('${1}'+$env:PS3_LANG); $t=$t -replace '(?m)^(\s*Resolution Scale:\s*)\d+', ('${1}'+$env:SCALE); $t=$t -replace '(?m)^(\s*Anti-Aliasing:\s*).*', ('${1}'+$env:AA); $t=$t -replace '(?m)^(\s*Anisotropic Filter Override:\s*)\d+', ('${1}'+$env:AF); $t=$t -replace '(?m)^(\s*Frame Limit:\s*).*', ('${1}'+$env:FPS_LIMIT); $t=$t -replace '(?m)^(\s*Start Fullscreen:\s*)\w+', ('${1}'+$env:FULLSCREEN); $t=$t -replace '(?m)^(\s*Network active:\s*)\w+', '${1}true'; $t=$t -replace '(?m)^(\s*PSN status:\s*)\w+', '${1}RPCN'; [System.IO.File]::WriteAllText($p, $t, $utf8NoBom)"

echo.
if "%UI_LANG%"=="RU" echo [OK] Настройки применены: Язык=%PS3_LANG%, %SCALE%%%, AA=%AA%, AF=%AF%x, FPS=%FPS_LIMIT%, Fullscreen=%FULLSCREEN%.
if "%UI_LANG%"=="EN" echo [OK] Settings applied: Language=%PS3_LANG%, %SCALE%%%, AA=%AA%, AF=%AF%x, FPS=%FPS_LIMIT%, Fullscreen=%FULLSCREEN%.
echo.

if not exist "%CFG_DIR%" mkdir "%CFG_DIR%"

if exist "%LOCAL_RPCN%" goto :COPY_RPCN
if "%UI_LANG%"=="RU" set /p "DO_RPCN=5. Настроить вход в RPCN сейчас? (y/n): "
if "%UI_LANG%"=="EN" set /p "DO_RPCN=5. Configure RPCN login now? (y/n): "
if /i "%DO_RPCN%"=="y" goto :INPUT_RPCN
goto :FINISH

:COPY_RPCN
if exist "%LOCAL_RPCN%" goto :COPY_RPCN
if "%UI_LANG%"=="RU" (
    echo 5. Настройка аккаунта RPCN:
    echo   1 - Ввести логин и пароль от существующего аккаунта
    echo   2 - Открыть RPCS3 для регистрации нового аккаунта ^(требуется Email^)
    echo   0 - Пропустить
    set /p "DO_RPCN=Выберите действие (0-2) [по умолч. 0]: "
) else (
    echo 5. RPCN Account Setup:
    echo   1 - Enter existing RPCN username and password
    echo   2 - Open RPCS3 to register a new account ^(Email required^)
    echo   0 - Skip
    set /p "DO_RPCN=Select option (0-2) [default 0]: "
)
if "%DO_RPCN%"=="1" goto :INPUT_RPCN
if "%DO_RPCN%"=="2" goto :REG_RPCN
goto :FINISH

:REG_RPCN
if "%UI_LANG%"=="RU" (
    echo [INFO] Откроется RPCS3: перейдите в Configuration -^> RPCN -^> Account -^> Create Account.
    echo [INFO] После регистрации закройте RPCS3, чтобы продолжить настройку.
) else (
    echo [INFO] RPCS3 will open: go to Configuration -^> RPCN -^> Account -^> Create Account.
    echo [INFO] Close RPCS3 after registration to finish setup.
)
start /wait "" "%EMU_DIR%\rpcs3.exe"
if exist "%CFG_DIR%\rpcn.yml" copy /y "%CFG_DIR%\rpcn.yml" "%LOCAL_RPCN%" >nul
goto :FINISH

:COPY_RPCN
copy /y "%LOCAL_RPCN%" "%CFG_DIR%\rpcn.yml" >nul
if "%UI_LANG%"=="RU" echo [OK] Файл rpcn.yml найден рядом с Play.bat и скопирован в RPCS3!
if "%UI_LANG%"=="EN" echo [OK] Found rpcn.yml next to Play.bat and copied to RPCS3!
goto :FINISH

:INPUT_RPCN
if "%UI_LANG%"=="RU" set /p "RPCN_USER=Введите логин RPCN (NPID): "
if "%UI_LANG%"=="RU" set /p "RPCN_PASS=Введите пароль RPCN: "
if "%UI_LANG%"=="EN" set /p "RPCN_USER=Enter RPCN Username (NPID): "
if "%UI_LANG%"=="EN" set /p "RPCN_PASS=Enter RPCN Password: "
powershell -NoProfile -Command "$utf8NoBom = New-Object System.Text.UTF8Encoding $false; $lines = @('Version: 1', 'Host: np.rpcs3.net', ('NPID: ' + $env:RPCN_USER), ('Password: ' + $env:RPCN_PASS), 'Token: \"\"', 'Hosts:', '  - Official RPCN Server|np.rpcs3.net'); [System.IO.File]::WriteAllLines($env:LOCAL_RPCN, $lines, $utf8NoBom); Copy-Item -Path $env:LOCAL_RPCN -Destination ($env:CFG_DIR + '\rpcn.yml') -Force"
if "%UI_LANG%"=="RU" echo [OK] Данные RPCN сохранены в rpcn.yml рядом с Play.bat!
if "%UI_LANG%"=="EN" echo [OK] RPCN credentials saved to rpcn.yml next to Play.bat!
:FINISH
echo setup_completed=%UI_LANG%> "%MARKER%"

if "%UI_LANG%"=="EN" goto :GEN_PLAY_EN
powershell -NoProfile -Command "$utf8NoBom = New-Object System.Text.UTF8Encoding $false; $c=@('@echo off','chcp 65001 >nul','set \"ROOT=%%~dp0\"','set \"EMU=%%ROOT%%eml\rpcs3.exe\"','set \"MARKER=%%ROOT%%eml\config\.setup_done\"','if not exist \"%%MARKER%%\" (','    echo [ВНИМАНИЕ] Сначала запустите Setup.bat для настройки графики и языка!','    echo [WARNING] Please run Setup.bat first to configure graphics and language!','    pause','    exit /b',')','if exist \"%%ROOT%%rpcn.yml\" copy /y \"%%ROOT%%rpcn.yml\" \"%%ROOT%%eml\config\rpcn.yml\" >nul','if not exist \"%%EMU%%\" (','    echo [ОШИБКА] Не найден rpcs3.exe в папке eml!','    pause','    exit /b',')','set \"EBOOT=\"','for /r \"%%ROOT%%game\" %%%%F in (EBOOT.BIN) do if exist \"%%%%F\" set \"EBOOT=%%%%F\"','if not defined EBOOT (','    echo [ОШИБКА] Игра не найдена! Поместите папку с игрой ^(PS3_GAME^) внутрь папки game.','    pause','    exit /b',')','start \"\" \"%%EMU%%\" --no-gui \"%%EBOOT%%\"'); [System.IO.File]::WriteAllLines($env:PLAY_BAT, $c, $utf8NoBom)"
echo.
echo Готово! Запускайте игру через Play.bat.
pause
exit /b

:GEN_PLAY_EN
powershell -NoProfile -Command "$utf8NoBom = New-Object System.Text.UTF8Encoding $false; $c=@('@echo off','chcp 65001 >nul','set \"ROOT=%%~dp0\"','set \"EMU=%%ROOT%%eml\rpcs3.exe\"','set \"MARKER=%%ROOT%%eml\config\.setup_done\"','if not exist \"%%MARKER%%\" (','    echo [WARNING] Please run Setup.bat first to configure graphics and language!','    echo [ВНИМАНИЕ] Сначала запустите Setup.bat для настройки графики и языка!','    pause','    exit /b',')','if exist \"%%ROOT%%rpcn.yml\" copy /y \"%%ROOT%%rpcn.yml\" \"%%ROOT%%eml\config\rpcn.yml\" >nul','if not exist \"%%EMU%%\" (','    echo [ERROR] rpcs3.exe not found in eml folder!','    pause','    exit /b',')','set \"EBOOT=\"','for /r \"%%ROOT%%game\" %%%%F in (EBOOT.BIN) do if exist \"%%%%F\" set \"EBOOT=%%%%F\"','if not defined EBOOT (','    echo [ERROR] Game not found! Put your game folder ^(PS3_GAME^) inside the game folder.','    pause','    exit /b',')','start \"\" \"%%EMU%%\" --no-gui \"%%EBOOT%%\"'); [System.IO.File]::WriteAllLines($env:PLAY_BAT, $c, $utf8NoBom)"
echo.
echo Done! Launch the game via Play.bat.
pause
exit /b
