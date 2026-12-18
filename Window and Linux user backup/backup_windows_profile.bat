@echo off
setlocal EnableDelayedExpansion

:: Windows User Profile Backup Script
:: Saves the backup as a .tar.gz archive on the current user's Desktop (%USERPROFILE%\Desktop)

echo ==========================================
echo    Windows User Profile Backup Tool
echo ==========================================
echo Current user : %USERNAME%
echo Save folder  : %USERPROFILE%\Desktop
echo.

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Not running as Administrator.
    echo Right-click and select "Run as administrator" if backing up another user's profile.
    echo.
)

echo Available user profiles in C:\Users:
for /d %%D in (C:\Users\*) do (
    set "uname=%%~nxD"
    if /i not "!uname!"=="Public" if /i not "!uname!"=="Default" if /i not "!uname!"=="Default User" if /i not "!uname!"=="All Users" (
        echo   - !uname!
    )
)
echo.

set "TARGET_USER=%USERNAME%"
set /p TARGET_USER="Enter username to back up [default: %USERNAME%]: "
set "SRC_DIR=C:\Users\%TARGET_USER%"

if not exist "%SRC_DIR%" (
    echo Error: Profile "%SRC_DIR%" does not exist.
    pause
    exit /b 1
)

:: Timestamp in YYYY-MM-DD_HHMMSS format
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set "dt=%%I"
set "TIMESTAMP=%dt:~0,4%-%dt:~4,2%-%dt:~6,2%_%dt:~8,2%%dt:~10,2%%dt:~12,2%"

set "ARCHIVE_NAME=%TARGET_USER%_%COMPUTERNAME%_%TIMESTAMP%.tar.gz"
set "DEST_PATH=%USERPROFILE%\Desktop\%ARCHIVE_NAME%"

echo.
echo Summary:
echo   Source      : %SRC_DIR%
echo   Destination : %DEST_PATH%
echo.
set /p CONFIRM="Type YES to start backup: "
if /i not "%CONFIRM%"=="YES" (
    echo Backup cancelled.
    pause
    exit /b 0
)

echo.
echo Creating tar archive "%DEST_PATH%"...
echo.

tar -czvf "%DEST_PATH%" ^
    --exclude="AppData/Local/Temp" ^
    --exclude="AppData/Local/Microsoft/Windows/INetCache" ^
    --exclude="AppData/Local/CrashDumps" ^
    --exclude="AppData/Local/Packages" ^
    --exclude="Desktop/%ARCHIVE_NAME%" ^
    -C "C:\Users" "%TARGET_USER%"

echo.
if exist "%DEST_PATH%" (
    echo Backup archive created on Desktop:
    echo   %DEST_PATH%
) else (
    echo Backup failed. Make sure Windows 10/11 built-in tar.exe is available and run as Administrator.
)
echo.
pause
