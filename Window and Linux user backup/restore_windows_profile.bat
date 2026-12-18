@echo off
setlocal EnableDelayedExpansion

:: Windows User Profile Restore Script
:: Extracts a .tar.gz user profile backup into a target user's profile on another laptop.

echo ==========================================
echo    Windows User Profile Restore Tool
echo ==========================================
echo.

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Not running as Administrator.
    echo Right-click this script and select "Run as administrator" if restoring to another user's profile.
    echo.
)

echo Found .tar.gz files on Desktop and current folder:
dir /b "%USERPROFILE%\Desktop\*.tar.gz" 2>nul
dir /b "*.tar.gz" 2>nul
echo.

set /p ARCHIVE_PATH="Enter full path to .tar.gz backup file: "
if not exist "%ARCHIVE_PATH%" (
    echo Error: Archive "%ARCHIVE_PATH%" not found.
    pause
    exit /b 1
)

echo.
echo Available user profiles in C:\Users:
for /d %%D in (C:\Users\*) do (
    set "uname=%%~nxD"
    if /i not "!uname!"=="Public" if /i not "!uname!"=="Default" if /i not "!uname!"=="Default User" if /i not "!uname!"=="All Users" (
        echo   - !uname!
    )
)
echo.

set "TARGET_USER=%USERNAME%"
set /p TARGET_USER="Enter target username on this laptop [default: %USERNAME%]: "
set "DEST_DIR=C:\Users\%TARGET_USER%"

if not exist "%DEST_DIR%" (
    echo Error: Target profile "%DEST_DIR%" does not exist. Log in as that user once first.
    pause
    exit /b 1
)

echo.
echo Summary:
echo   Archive       : %ARCHIVE_PATH%
echo   Target folder : %DEST_DIR%
echo.
set /p CONFIRM="Type YES to extract and restore: "
if /i not "%CONFIRM%"=="YES" (
    echo Restore cancelled.
    pause
    exit /b 0
)

echo.
echo Extracting "%ARCHIVE_PATH%" into "%DEST_DIR%"...
echo.

tar -xzvf "%ARCHIVE_PATH%" --strip-components=1 -C "%DEST_DIR%"

echo.
if %errorlevel% equ 0 (
    echo Restore complete into "%DEST_DIR%"!
) else (
    echo Restore finished with some warnings/skipped locked files (normal if user is currently logged in).
)
echo.
pause

