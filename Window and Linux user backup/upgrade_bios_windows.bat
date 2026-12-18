@echo off
setlocal EnableDelayedExpansion

:: Windows BIOS Upgrade Script
:: Displays system/BIOS info, checks AC power, suspends BitLocker for 1 reboot if active, and runs the BIOS .exe updater.

echo ==========================================
echo    Windows BIOS Upgrade Tool
echo ==========================================
echo.

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Please right-click this script and select "Run as administrator".
    pause
    exit /b 1
)

echo System Information:
powershell -NoProfile -Command ^
    "$cs = Get-CimInstance Win32_ComputerSystem; $bios = Get-CimInstance Win32_BIOS; " ^
    "Write-Host ('  Manufacturer : ' + $cs.Manufacturer); " ^
    "Write-Host ('  Model        : ' + $cs.Model); " ^
    "Write-Host ('  Serial / Tag : ' + $bios.SerialNumber); " ^
    "Write-Host ('  BIOS Version : ' + $bios.SMBIOSBIOSVersion); " ^
    "Write-Host ('  BIOS Date    : ' + $bios.ReleaseDate)"
echo.

:: Check AC power on laptops (BatteryStatus 2 = AC connected)
for /f %%B in ('powershell -NoProfile -Command "$bat = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue; if ($bat) { if ($bat.BatteryStatus -eq 2 -or $bat.BatteryStatus -eq 6 -or $bat.BatteryStatus -eq 7 -or $bat.BatteryStatus -eq 8 -or $bat.BatteryStatus -eq 9) { 'AC' } else { 'BATT' } } else { 'DESKTOP' }"') do set "PWR=%%B"

if /i "%PWR%"=="BATT" (
    echo [ERROR] Laptop is running on battery!
    echo Please plug in the AC charger before upgrading BIOS.
    pause
    exit /b 1
)
echo Power status: %PWR% (OK)
echo.

:: Check BitLocker status on C:
powershell -NoProfile -Command ^
    "$bl = Get-BitLockerVolume -MountPoint 'C:' -ErrorAction SilentlyContinue; " ^
    "if ($bl -and $bl.ProtectionStatus -eq 'On') { " ^
    "  Write-Host '[INFO] BitLocker is ON on C:. Suspending for 1 reboot to avoid recovery key prompt...'; " ^
    "  Suspend-BitLocker -MountPoint 'C:' -RebootCount 1 | Out-Null; " ^
    "  Write-Host 'BitLocker suspended for 1 reboot.' " ^
    "} else { Write-Host 'BitLocker status: Off or not active on C:.' }"
echo.

echo .exe files found in Downloads (%USERPROFILE%\Downloads):
dir /b "%USERPROFILE%\Downloads\*.exe" 2>nul
echo.

set /p BIOS_EXE="Enter full path to the vendor BIOS update .exe (e.g. C:\Users\%USERNAME%\Downloads\Latitude_3520_1.x.x.exe): "
if not exist "%BIOS_EXE%" (
    echo [ERROR] File "%BIOS_EXE%" not found.
    pause
    exit /b 1
)

echo.
echo Summary:
echo   BIOS Updater : %BIOS_EXE%
echo.
echo WARNING: Make sure AC power stays connected. Do NOT force power off during BIOS flash.
set /p CONFIRM="Type YES to launch the BIOS updater: "
if /i not "%CONFIRM%"=="YES" (
    echo BIOS upgrade cancelled.
    pause
    exit /b 0
)

echo.
echo Launching "%BIOS_EXE%"...
"%BIOS_EXE%"

echo.
echo Follow any on-screen prompts to reboot and complete the BIOS flash.
pause

