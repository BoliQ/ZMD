@echo off
setlocal
set "SRC=%~dp0app"
if not exist "%SRC%\endfield_hud.py" (
  echo [ERROR] app folder not found next to this installer: %SRC%
  pause
  exit /b 1
)
set "DEST=%ENFIELD_TESTDIR%"
if not "%DEST%"=="" goto testmode
set "DEST=%LOCALAPPDATA%\EndfieldAxisHUD"
echo.
echo   Endfield Axis HUD - install
echo   target: %DEST%
echo.
if exist "%DEST%\axis.txt" copy /y "%DEST%\axis.txt" "%DEST%\axis.txt.bak" >nul 2>nul
robocopy "%SRC%" "%DEST%" /E /NFL /NDL /NJH /NJS /NC /NS >nul
if exist "%DEST%\axis.txt.bak" del "%DEST%\axis.txt" >nul 2>nul
if exist "%DEST%\axis.txt.bak" move /y "%DEST%\axis.txt.bak" "%DEST%\axis.txt" >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%DEST%\make_shortcut.ps1" -Dest "%DEST%"
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /v DisplayName /t REG_SZ /d "ÖÕÄ©µØ¼¼ÄÜÖá" /f >nul 2>nul
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /v DisplayVersion /t REG_SZ /d "1.0" /f >nul 2>nul
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /v InstallLocation /t REG_SZ /d "%DEST%" /f >nul 2>nul
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /v UninstallString /t REG_SZ /d "\"%DEST%\Ð¶ÔØ.bat\"" /f >nul 2>nul
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /v NoModify /t REG_DWORD /d 1 /f >nul 2>nul
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /v NoRepair /t REG_DWORD /d 1 /f >nul 2>nul
echo.
echo   done. shortcuts: Desktop + Start Menu (app and uninstall)
start "" "%DEST%\run.bat"
pause
goto :eof

:testmode
echo   [test] target: %DEST%
robocopy "%SRC%" "%DEST%" /E /NFL /NDL /NJH /NJS /NC /NS >nul
echo   [test] copied files: 
dir /s /b "%DEST%\*.*" 2>nul | find /c /v ""
goto :eof