@echo off
cd /d "C:\Users\cg003\WorkBuddy\2026-11-23-13-36-46"
set GIT="C:\Users\cg003\.workbuddy\binaries\PortableGit\versions\1.3.0\cmd\git.exe"

set /p MSG=Enter commit message (press Enter to auto date):
if "%MSG%"=="" set MSG=update %date%

echo.
echo === Step 1/3: add all changes ===
%GIT% add -A
echo.
echo === Step 2/3: commit ===
%GIT% commit -m "%MSG%"
echo.
echo === Step 3/3: push to GitHub ===
%GIT% push -u origin main
if errorlevel 1 (
  echo.
  echo Push failed, retry with HTTP/1.1 ...
  %GIT% -c http.version=HTTP/1.1 push -u origin main
)

echo.
echo === Done. Press any key to exit ===
pause >nul
