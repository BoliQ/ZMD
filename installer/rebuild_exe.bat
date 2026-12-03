@echo off
setlocal
cd /d "%~dp0"
set FW=C:\Windows\Microsoft.NET\Framework64\v4.0.30319
if not exist "%FW%\csc.exe" (
  echo [ERROR] csc.exe not found .NET Framework 4.x required
  pause
  exit /b 1
)
if not exist payload.zip (
  echo [INFO] packing app folder to payload.zip ...
  powershell -NoProfile -Command "Compress-Archive -Path 'app\*' -DestinationPath 'payload.zip' -CompressionLevel Optimal -Force"
)
"%FW%\csc.exe" /nologo /target:winexe /out:"EndfieldAxisHUD_Setup.exe" /resource:payload.zip,payload.zip /r:"%FW%\System.IO.Compression.dll" /r:"%FW%\System.IO.Compression.FileSystem.dll" /r:"%FW%\System.Windows.Forms.dll" installer.cs
if exist "EndfieldAxisHUD_Setup.exe" (
  echo [OK] built: EndfieldAxisHUD_Setup.exe
) else (
  echo [FAIL] build failed
)
pause