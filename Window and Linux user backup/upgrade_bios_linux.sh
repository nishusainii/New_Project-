#!/bin/sh
set -eu

# Linux BIOS Upgrade Script (fwupd / Dell / Lenovo / HP / Servers)
# Works with both: sudo sh upgrade_bios_linux.sh  AND  sudo bash upgrade_bios_linux.sh

if [ "$(id -u)" -ne 0 ]; then
    echo "Please run as root (e.g.: sudo bash $0)"
    exit 1
fi

echo "=========================================="
echo "   Linux BIOS Upgrade Tool"
echo "=========================================="

if command -v dmidecode >/dev/null 2>&1; then
    echo "Manufacturer : $(dmidecode -s system-manufacturer 2>/dev/null || echo Unknown)"
    echo "Model        : $(dmidecode -s system-product-name 2>/dev/null || echo Unknown)"
    echo "Serial / Tag : $(dmidecode -s system-serial-number 2>/dev/null || echo Unknown)"
    echo "BIOS Version : $(dmidecode -s bios-version 2>/dev/null || echo Unknown)"
    echo "BIOS Date    : $(dmidecode -s bios-release-date 2>/dev/null || echo Unknown)"
else
    echo "dmidecode not installed; skipping SMBIOS summary."
fi
echo ""

# Check AC power on laptops
AC_ONLINE=""
for ac in /sys/class/power_supply/AC*/online /sys/class/power_supply/ADP*/online; do
    if [ -f "$ac" ]; then
        AC_ONLINE=$(cat "$ac" 2>/dev/null || true)
    fi
done

if [ -n "$AC_ONLINE" ] && [ "$AC_ONLINE" != "1" ]; then
    echo "[ERROR] AC power adapter is NOT connected (on battery)."
    echo "Plug in the AC charger before upgrading BIOS."
    exit 1
fi

if ! command -v fwupdmgr >/dev/null 2>&1; then
    echo "fwupdmgr is not installed."
    printf "Install fwupd now via apt? [y/N]: "
    read -r INST
    if [ "$INST" = "y" ] || [ "$INST" = "Y" ]; then
        apt-get update && apt-get install -y fwupd
    else
        echo "Cannot continue without fwupdmgr. Exiting."
        exit 1
    fi
fi

echo "Refreshing LVFS firmware metadata..."
fwupdmgr refresh --force || true

echo ""
echo "Checking for available BIOS / firmware updates..."
if ! fwupdmgr get-updates; then
    echo ""
    echo "No updates found (or your system is already up to date)."
    exit 0
fi

echo ""
echo "WARNING: Do NOT power off or unplug the system during BIOS update."
printf "Type YES to install available BIOS/firmware updates: "
read -r CONFIRM
if [ "$CONFIRM" != "YES" ]; then
    echo "BIOS upgrade cancelled."
    exit 0
fi

fwupdmgr update

echo ""
echo "If a reboot was scheduled, reboot the system cleanly so the BIOS update completes."

