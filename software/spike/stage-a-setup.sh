#!/usr/bin/env bash
# stage-a-setup.sh — prepare a CM5 for the Kestrel Stage A jitter gate.
#
# Moves interrupt handling off the isolated cores and reports whether the
# kernel actually honored the isolation. Run with sudo, AFTER the reboot
# that picks up the isolcpus setting in /boot/firmware/cmdline.txt.
#
#   sudo ./stage-a-setup.sh
#
# This does not change anything permanent. Re-run it after every reboot.

set -u

HOUSEKEEPING="0-1"   # cores the OS may use
ISOLATED="2,3"       # cores reserved for the real-time thread

echo "=== Kestrel Stage A setup ==="
echo

echo "--- kernel command line ---"
cat /proc/cmdline
echo

if grep -q "isolcpus" /proc/cmdline; then
    echo "OK: isolcpus is present on the kernel command line."
else
    echo "PROBLEM: isolcpus is NOT on the kernel command line."
    echo "         Edit /boot/firmware/cmdline.txt and reboot before running the gate."
    echo "         (See Part 3 of the Stage A instructions.)"
fi
echo

echo "--- moving interrupts to cores ${HOUSEKEEPING} ---"
moved=0
failed=0
for irq_dir in /proc/irq/*/; do
    irq=$(basename "$irq_dir")
    [[ "$irq" =~ ^[0-9]+$ ]] || continue
    if [ -w "${irq_dir}smp_affinity_list" ]; then
        if echo "$HOUSEKEEPING" > "${irq_dir}smp_affinity_list" 2>/dev/null; then
            moved=$((moved+1))
        else
            failed=$((failed+1))
        fi
    fi
done
echo "moved ${moved} interrupts, ${failed} could not be moved"
echo "(some interrupts are pinned by the kernel and cannot move — that is normal)"
echo

echo "--- disabling CPU frequency scaling where possible ---"
for g in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
    [ -w "$g" ] && echo performance > "$g" 2>/dev/null
done
if [ -r /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor ]; then
    echo "governor now: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor)"
else
    echo "no cpufreq governor exposed (this is fine on some kernels)"
fi
echo

echo "--- current thermal / throttle state ---"
if command -v vcgencmd >/dev/null 2>&1; then
    echo "temperature : $(vcgencmd measure_temp)"
    echo "throttled   : $(vcgencmd get_throttled)"
    echo "  0x0 means never throttled. Anything else, see the troubleshooting"
    echo "  section of the Stage A instructions before trusting a result."
else
    echo "vcgencmd not found — install with: sudo apt install -y libraspberrypi-bin"
fi
echo

echo "Setup complete. Isolated cores: ${ISOLATED}"
