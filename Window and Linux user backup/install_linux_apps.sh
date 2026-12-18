#!/bin/sh
set -eu

# Interactive Linux Software Installer (Ubuntu / Debian)
# Works with both: sudo sh install_linux_apps.sh  AND  sudo bash install_linux_apps.sh

if [ "$(id -u)" -ne 0 ]; then
    echo "Please run as root (e.g.: sudo bash $0)"
    exit 1
fi

echo "=========================================="
echo "   Linux Software Installer Menu"
echo "=========================================="
echo "  1) Signal Desktop (signal-desktop)"
echo "  2) Visual Studio Code (code)"
echo "  3) Flameshot Screenshot Tool (flameshot)"
echo "  4) OpenSSH Server & Client (openssh-server)"
echo "  5) Google Chrome (google-chrome-stable)"
echo "  6) Vim Editor (vim)"
echo "  7) PDF Viewer & Editor (evince + pdfarranger)"
echo "  A) Install ALL of the above"
echo ""
printf "Enter numbers to install (e.g. 1 3 5 or A for all): "
read -r SELECTION

if [ -z "$SELECTION" ]; then
    echo "No selection made. Exiting."
    exit 0
fi

# Normalize commas to spaces
SELECTION=$(echo "$SELECTION" | tr ',' ' ' | tr '[:lower:]' '[:upper:]')

DO_SIGNAL=0
DO_VSCODE=0
DO_FLAMESHOT=0
DO_SSH=0
DO_CHROME=0
DO_VIM=0
DO_PDF=0

for item in $SELECTION; do
    case "$item" in
        A|ALL)
            DO_SIGNAL=1; DO_VSCODE=1; DO_FLAMESHOT=1; DO_SSH=1; DO_CHROME=1; DO_VIM=1; DO_PDF=1
            ;;
        1) DO_SIGNAL=1 ;;
        2) DO_VSCODE=1 ;;
        3) DO_FLAMESHOT=1 ;;
        4) DO_SSH=1 ;;
        5) DO_CHROME=1 ;;
        6) DO_VIM=1 ;;
        7) DO_PDF=1 ;;
        *)
            echo "Ignoring unknown option: $item"
            ;;
    esac
done

echo ""
echo "Selected packages to install:"
[ "$DO_SIGNAL" -eq 1 ]    && echo "  - Signal Desktop"
[ "$DO_VSCODE" -eq 1 ]    && echo "  - Visual Studio Code"
[ "$DO_FLAMESHOT" -eq 1 ] && echo "  - Flameshot"
[ "$DO_SSH" -eq 1 ]       && echo "  - OpenSSH Server & Client"
[ "$DO_CHROME" -eq 1 ]    && echo "  - Google Chrome"
[ "$DO_VIM" -eq 1 ]       && echo "  - Vim"
[ "$DO_PDF" -eq 1 ]       && echo "  - PDF Tools (evince, pdfarranger)"

if [ "$DO_SIGNAL$DO_VSCODE$DO_FLAMESHOT$DO_SSH$DO_CHROME$DO_VIM$DO_PDF" = "0000000" ]; then
    echo "Nothing valid selected. Exiting."
    exit 0
fi

echo ""
printf "Type YES to proceed with installation: "
read -r CONFIRM
if [ "$CONFIRM" != "YES" ]; then
    echo "Installation cancelled."
    exit 0
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y wget gpg apt-transport-https ca-certificates curl

mkdir -p /etc/apt/keyrings

# 1. Signal Desktop
if [ "$DO_SIGNAL" -eq 1 ]; then
    echo "Setting up Signal repository..."
    wget -qO- https://updates.signal.org/desktop/apt/keys.asc | gpg --dearmor --yes -o /usr/share/keyrings/signal-desktop-keyring.gpg
    echo "deb [arch=amd64 signed-by=/usr/share/keyrings/signal-desktop-keyring.gpg] https://updates.signal.org/desktop/apt xenial main" > /etc/apt/sources.list.d/signal-xenial.list
fi

# 2. VS Code
if [ "$DO_VSCODE" -eq 1 ]; then
    echo "Setting up VS Code repository..."
    wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor --yes -o /etc/apt/keyrings/packages.microsoft.gpg
    echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/keyrings/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" > /etc/apt/sources.list.d/vscode.list
fi

# 5. Google Chrome
if [ "$DO_CHROME" -eq 1 ]; then
    echo "Setting up Google Chrome repository..."
    wget -qO- https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor --yes -o /etc/apt/keyrings/google-chrome.gpg
    echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list
fi

apt-get update

PKGS=""
[ "$DO_SIGNAL" -eq 1 ]    && PKGS="$PKGS signal-desktop"
[ "$DO_VSCODE" -eq 1 ]    && PKGS="$PKGS code"
[ "$DO_FLAMESHOT" -eq 1 ] && PKGS="$PKGS flameshot"
[ "$DO_SSH" -eq 1 ]       && PKGS="$PKGS openssh-server openssh-client"
[ "$DO_CHROME" -eq 1 ]    && PKGS="$PKGS google-chrome-stable"
[ "$DO_VIM" -eq 1 ]       && PKGS="$PKGS vim"
[ "$DO_PDF" -eq 1 ]       && PKGS="$PKGS evince pdfarranger"

echo ""
echo "Installing:$PKGS"
# shellcheck disable=SC2086
apt-get install -y $PKGS

if [ "$DO_SSH" -eq 1 ]; then
    systemctl enable --now ssh 2>/dev/null || systemctl enable --now sshd 2>/dev/null || true
fi

echo ""
echo "Installation complete!"

