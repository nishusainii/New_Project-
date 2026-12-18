#!/bin/bash
set -e

DISK_FILE="${DISK_PATH:-/data/eve-ng-disk.qcow2}"
RAM="${EVE_RAM:-8G}"
SMP="${EVE_SMP:-4}"

echo "=============================================="
echo " Starting EVE-NG Lab Environment"
echo "=============================================="
echo "Disk Image: $DISK_FILE"
echo "Allocated Memory: $RAM"
echo "Allocated vCPUs: $SMP"

if [ ! -f "$DISK_FILE" ]; then
    echo "ERROR: Disk file not found at $DISK_FILE"
    exit 1
fi

KVM_OPTS=""
if [ -e /dev/kvm ] && [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    echo "KVM acceleration: ENABLED (/dev/kvm available)"
    KVM_OPTS="-enable-kvm -cpu host"
else
    echo "WARNING: /dev/kvm not accessible, running without hardware acceleration!"
    KVM_OPTS="-cpu qemu64"
fi

# Build port forwarding rules
PORT_FWD="hostfwd=tcp::80-:80,hostfwd=tcp::443-:443,hostfwd=tcp::2222-:22"
for p in $(seq 32768 32820); do
    PORT_FWD="${PORT_FWD},hostfwd=tcp::${p}-:${p}"
done

echo "Port forwards configured:"
echo "  - HTTP Web UI:  http://localhost:80"
echo "  - HTTPS Web UI: https://localhost:443"
echo "  - SSH Access:   ssh -p 2222 root@localhost"
echo "  - VNC Console:  vnc://localhost:5901 (display :1)"
echo "  - Telnet Ports: 32768-32820"
echo "=============================================="

exec qemu-system-x86_64 \
    $KVM_OPTS \
    -m "$RAM" \
    -smp "$SMP" \
    -drive file="$DISK_FILE",if=virtio,format=qcow2,cache=writeback \
    -netdev user,id=net0,$PORT_FWD \
    -device virtio-net-pci,netdev=net0 \
    -vnc 0.0.0.0:1 \
    -serial mon:stdio
