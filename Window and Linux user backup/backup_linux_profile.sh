#!/usr/bin/env bash
set -euo pipefail

# Linux User Profile Backup Script
# Saves the backup as a .tar.gz archive in the current user's home directory (/home/<current_user>)

if [[ $EUID -ne 0 ]]; then
    echo "Please run as root (e.g.: sudo bash $0)"
    exit 1
fi

CURRENT_USER="${SUDO_USER:-$USER}"
CURRENT_HOME=$(eval echo "~$CURRENT_USER")

echo "=========================================="
echo "   Linux User Profile Backup Tool"
echo "=========================================="
echo "Current user : $CURRENT_USER"
echo "Save folder  : $CURRENT_HOME"
echo ""
echo "Available user home directories:"
for dir in /home/*; do
    if [[ -d "$dir" ]]; then
        user=$(basename "$dir")
        size=$(du -sh "$dir" 2>/dev/null | awk '{print $1}')
        echo "  - $user ($size)"
    fi
done
echo ""

read -rp "Enter username to back up [default: $CURRENT_USER]: " TARGET_USER
TARGET_USER="${TARGET_USER:-$CURRENT_USER}"
SRC_DIR="/home/${TARGET_USER}"

if [[ ! -d "$SRC_DIR" ]]; then
    echo "Error: Home directory '$SRC_DIR' does not exist."
    exit 1
fi

TIMESTAMP=$(date +"%Y-%m-%d_%H%M%S")
HOST=$(hostname -s)
ARCHIVE_NAME="${TARGET_USER}_${HOST}_${TIMESTAMP}.tar.gz"
DEST_PATH="${CURRENT_HOME}/${ARCHIVE_NAME}"
LOG_FILE="${CURRENT_HOME}/${TARGET_USER}_${HOST}_${TIMESTAMP}_backup.log"

echo ""
echo "Summary:"
echo "  Source      : $SRC_DIR"
echo "  Destination : $DEST_PATH"
read -rp "Type YES to start backup: " CONFIRM
if [[ "$CONFIRM" != "YES" ]]; then
    echo "Backup cancelled."
    exit 0
fi

tar --exclude="${TARGET_USER}/.cache" \
    --exclude="${TARGET_USER}/.local/share/Trash" \
    --exclude="${TARGET_USER}/${ARCHIVE_NAME}" \
    --exclude="${TARGET_USER}/$(basename "$LOG_FILE")" \
    -czvf "$DEST_PATH" -C /home "$TARGET_USER" 2>&1 | tee "$LOG_FILE"

chown "$CURRENT_USER:$CURRENT_USER" "$DEST_PATH" "$LOG_FILE" 2>/dev/null || true

echo ""
echo "Backup complete!"
echo "Archive : $DEST_PATH ($(ls -lh "$DEST_PATH" | awk '{print $5}'))"
echo "Log     : $LOG_FILE"
