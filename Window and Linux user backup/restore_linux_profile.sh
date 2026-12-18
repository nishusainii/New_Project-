#!/bin/sh
set -eu

# Linux User Profile Restore Script
# Extracts a .tar.gz user profile backup into a target user's home directory on another laptop.
# Works with both: sudo sh restore_linux_profile.sh  AND  sudo bash restore_linux_profile.sh

if [ "$(id -u)" -ne 0 ]; then
    echo "Please run as root (e.g.: sudo bash $0)"
    exit 1
fi

CURRENT_USER="${SUDO_USER:-$USER}"
CURRENT_HOME=$(eval echo "~$CURRENT_USER")

echo "=========================================="
echo "   Linux User Profile Restore Tool"
echo "=========================================="
echo ""
echo "Found .tar.gz archives in current folder & $CURRENT_HOME:"
ls -1 *.tar.gz "$CURRENT_HOME"/*.tar.gz 2>/dev/null || echo "  (none found automatically)"
echo ""

printf "Enter full path to .tar.gz backup file: "
read -r ARCHIVE_PATH

if [ -z "$ARCHIVE_PATH" ] || [ ! -f "$ARCHIVE_PATH" ]; then
    echo "Error: Archive '$ARCHIVE_PATH' not found."
    exit 1
fi

echo ""
echo "Available user home directories on this laptop:"
for dir in /home/*; do
    if [ -d "$dir" ]; then
        echo "  - $(basename "$dir")"
    fi
done
echo ""

printf "Enter target username on this laptop [default: %s]: " "$CURRENT_USER"
read -r TARGET_USER
TARGET_USER="${TARGET_USER:-$CURRENT_USER}"
DEST_DIR="/home/${TARGET_USER}"

if [ ! -d "$DEST_DIR" ]; then
    printf "Directory '%s' does not exist. Create it? [y/N]: " "$DEST_DIR"
    read -r CREATE_DIR
    if [ "$CREATE_DIR" = "y" ] || [ "$CREATE_DIR" = "Y" ]; then
        mkdir -p "$DEST_DIR"
    else
        echo "Restore cancelled."
        exit 1
    fi
fi

TOP_DIR=$(tar -tzf "$ARCHIVE_PATH" | head -n 1 | cut -d/ -f1)

echo ""
echo "Summary:"
echo "  Archive         : $ARCHIVE_PATH"
echo "  Original folder : $TOP_DIR"
echo "  Target folder   : $DEST_DIR"
printf "Type YES to extract and restore: "
read -r CONFIRM
if [ "$CONFIRM" != "YES" ]; then
    echo "Restore cancelled."
    exit 0
fi

echo ""
echo "Extracting archive into $DEST_DIR ..."
if [ -n "$TOP_DIR" ] && [ "$TOP_DIR" != "." ]; then
    tar -xzvf "$ARCHIVE_PATH" --strip-components=1 -C "$DEST_DIR"
else
    tar -xzvf "$ARCHIVE_PATH" -C "$DEST_DIR"
fi

if id "$TARGET_USER" >/dev/null 2>&1; then
    echo ""
    echo "Fixing file ownership for user '$TARGET_USER'..."
    chown -R "${TARGET_USER}:${TARGET_USER}" "$DEST_DIR"
fi

echo ""
echo "Restore complete into $DEST_DIR!"

