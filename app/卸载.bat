@echo off
setlocal enabledelayedexpansion
set "DEST=%~dp0"
if "%DEST:~-1%"=="\" set "DEST=%DEST:~0,-1%"

echo.
echo   ==========================================
echo      卸载  终末地技能轴
echo      目录: %DEST%
echo   ==========================================
echo.

echo   [1/5] 关闭正在运行的悬浮条
set "PS=powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -Command"
if exist "%DEST%\hud.pid" (
    set /p PID=<"%DEST%\hud.pid"
    taskkill /f /pid !PID! >nul 2>nul
    %PS% "Stop-Process -Id !PID! -Force -ErrorAction SilentlyContinue" >nul 2>nul
)
%PS% "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*endfield_hud.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>nul
ping -n 2 127.0.0.1 >nul 2>nul
echo         已请求关闭

echo   [2/5] 备份轴文件
set "BACKUP="
if exist "%DEST%\axis.txt" (
    set "C1=%USERPROFILE%\Documents\EndfieldAxisHUD_axis_backup.txt"
    set "C2=%LOCALAPPDATA%\EndfieldAxisHUD_axis_backup.txt"
    set "C3=%TEMP%\EndfieldAxisHUD_axis_backup.txt"
    for %%P in ("!C1!" "!C2!" "!C3!") do (
        if not defined BACKUP (
            copy /y "%DEST%\axis.txt" "%%~P" >nul 2>nul
            if not errorlevel 1 set "BACKUP=%%~P"
        )
    )
    if defined BACKUP (
        echo         已备份到 !BACKUP!
    ) else (
        echo         备份失败，轴文件会随目录一起删除
    )
) else (
    echo         没有 axis.txt，跳过
)

echo   [3/5] 删除快捷方式
del /q "%USERPROFILE%\Desktop\终末地技能轴.lnk" >nul 2>nul
del /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\终末地技能轴.lnk" >nul 2>nul
del /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\卸载 终末地技能轴.lnk" >nul 2>nul

echo   [4/5] 清理卸载登记项
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD" /f >nul 2>nul

echo   [5/5] 删除程序文件
cd /d "%TEMP%"
echo.
echo   卸载完成，正在删除程序文件……
if defined BACKUP echo   轴文件备份在：!BACKUP!
echo.
if /i not "%~1"=="--silent" (if /i not "%~2"=="--silent" pause)
rem ↓ 最后一句：删掉自己所在的目录（删完后脚本就不再读了）
cmd /c "ping -n 2 127.0.0.1 >nul & rmdir /s /q ""%DEST%"""
rmdir /s /q "%DEST%"
