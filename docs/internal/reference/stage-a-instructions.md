# Stage A — Running the Phase 0 Jitter Gate

*Step-by-step instructions for the one test that can still invalidate every board design in the project. Written for the real hardware that arrived 2026-08-31: the CM5, its official IO Board, the 27 W power supply, and the cooler. August 2026.*

## In a nutshell

You are going to put an operating system on the Compute Module 5 (CM5), reserve two of its four processor cores so nothing else can touch them, and then run a small program that pretends to be the radio's audio thread for 24 hours while recording how late it ever runs.

**The question being answered:** can Linux on this hardware reliably finish a block of digital signal processing (DSP) work before its deadline? The radio gets a new block of audio every 10.667 milliseconds and must be finished with the previous one by then.

**The pass mark:** at the 99.9th percentile, a block must complete in under 5 milliseconds. That is the gate the project set for itself at founding — *"or the architecture goes back to the drawing board before any board exists."*

**Why this is first:** all nine boards assume this works. It has never been measured. If it fails, board design changes — and it is far cheaper to learn that now than after the boards are fabricated.

Budget about two hours of hands-on work, then 24 hours of the machine running by itself.

> **NOTE:** This test uses no radio hardware and no audio input at all. It is not testing the DSP code's correctness — that is Stage E's job, comparing against Phoenix's golden vectors. This test asks one question only: does the operating system hold the deadline?

## Before you start

**Hardware you already have** (from the PiShop bundle 5450-SC1578, received 2026-08-31):

| Item | Notes |
|---|---|
| CM5016064 module | 16 GB memory, 64 GB eMMC storage, no wireless |
| CM5 IO Board REV 2 | The official carrier board |
| 27 W USB-C power supply | Powers the IO Board through its USB-C socket |
| Cooler | **Passive** — see the warning below |

**Also needed, which you may have to gather:**

- A Windows PC with a USB-C cable that carries **data**, not just power. (A charge-only cable will make the PC see nothing at all.)
- An HDMI cable and a monitor, plus a USB keyboard — for first boot.
- An Ethernet cable, so you can log in remotely and leave the test running unattended.
- One jumper (a small shorting block) for the boot header. If none came with the board, a spare from an old PC motherboard or hard drive works.

> **CAUTION:** The cooler in this bundle is **passive** — a heat sink with no fan. Twenty-four hours of continuous floating-point math is exactly the condition that makes a passive cooler overheat, and an overheating processor slows itself down. If that happens, the numbers you collect describe the cooler, not the architecture, and the test is worthless. **Put a fan on it** — any small USB desk fan blowing across the heat sink is enough — and use the monitoring script in Part 6 to prove it never throttled. This is not a workaround: the finished radio has forced-air cooling by design (a four-wire fan driven from board 8), so testing with airflow is testing the real installed condition.
>
> **There is now a real number behind this warning.** EDATEC's datasheet for their CM5 active cooler publishes a vendor test at 25 °C ambient with all four cores at full load: a CM5 on the IO Board **with no cooler reaches a stable 84.3 °C**, and with their active cooler, 57.6 °C. Raspberry Pi's silicon begins throttling in the low 80s. That baseline is *no cooler* rather than the passive one you have, so it does not predict your exact result — but it establishes that a CM5 under sustained full load sits right at the throttle threshold without active cooling, and the Stage A run is precisely that load for 24 hours. An **ED-CM5ACOOLER was ordered 2026-08-31**; if it arrives before you run the gate, use it, and this concern largely goes away.

## What this test actually measures

The radio's audio thread will wake up every 10.667 milliseconds, do some math, and go back to sleep. Two different things can make it miss its deadline:

1. **The operating system wakes it late.** Linux was busy with something else — a network interrupt, a disk write, another program — and did not run our thread when it should have.
2. **The math takes too long.** Less likely; the real chain only needs about 1.1 milliseconds of the 10.667 available.

This program measures **both together**, as one number: the time from when a block *should have started* to when it *actually finished*. A block that starts 6 milliseconds late and computes in 1 millisecond has missed just as badly as one that starts on time and computes for 7. Measuring only the math would flatter the result and hide the real risk, which is the operating system, not the arithmetic.

## Part 1 — Put an operating system on the CM5

The CM5 you bought has **eMMC** storage built into the module. That matters for one reason: **the microSD card slot on the IO Board will not work for booting.** On modules with eMMC, that slot is unusable. The only way to install an operating system is over USB, using a Raspberry Pi tool called `rpiboot`.

**Step 1.1 — Install the two tools on your Windows PC.**

1. Download and install **Raspberry Pi Imager** from `raspberrypi.com/software`.
2. Download and install **rpiboot** (the Windows installer is on Raspberry Pi's site under "USB boot" / `usbboot`). It installs a program called **`rpiboot`**.

**Step 1.2 — Set the board to USB boot mode.**

On the IO Board, find the 14-pin header labeled **J2** (two rows of seven pins). Counting so that pin 1 is the corner marked with a square pad or a "1" on the silkscreen:

- **Pin 1 is ground. Pin 2 is `nRPIBOOT`.** Fit your jumper across **pins 1 and 2**.

*(These pin identities were read directly out of Raspberry Pi's own schematic for this board, not from memory.)*

Connecting those two pins tells the CM5: do not boot from your own storage — wait for a computer to talk to you over USB.

**Step 1.3 — Connect the board to your PC.**

Plug your USB-C data cable from the **USB-C socket on the IO Board** to your PC. **Do not connect the 27 W power supply yet** — the PC supplies both power and data through this one cable during flashing.

**Step 1.4 — Run rpiboot.**

On the PC, run the **`rpiboot`** program. It will print a few lines and exit within a few seconds. Within about ten seconds, Windows should chime and a new drive should appear in File Explorer — that is the CM5's internal 64 GB storage, now visible to your PC.

> **If nothing appears:** see "rpiboot does not see the board" in Troubleshooting. The most common causes are a charge-only USB cable and a jumper on the wrong pins.

**Step 1.5 — Write the operating system.**

1. Open **Raspberry Pi Imager**.
2. **Choose Device:** Raspberry Pi 5.
3. **Choose OS:** Raspberry Pi OS (other) → **Raspberry Pi OS Lite (64-bit)**.
   - Choose **Lite** deliberately. It has no desktop, which means far fewer background programs to disturb the measurement. We add realistic background load ourselves in Part 6, in a controlled way.
4. **Choose Storage:** the new drive that appeared in Step 1.4. **Read this twice.** Picking the wrong drive will erase it.
5. Click the gear or "Edit Settings" and set:
   - A hostname you will recognize, for example `kestrel-spike`.
   - A username and password you will remember.
   - **Enable SSH** with password authentication — this is how you will check on the test without a monitor attached.
   - Your Wi-Fi is not needed; you will use the Ethernet cable.
6. Write it, and wait for the verify step to finish.

**Step 1.6 — Return the board to normal boot.**

1. Unplug the USB-C cable from the PC.
2. **Remove the jumper from J2 pins 1 and 2.** If you leave it on, the board will never boot from its own storage and will look dead.

## Part 2 — First boot and basic setup

**Step 2.1 — Connect everything and power up.**

1. HDMI cable from the IO Board to your monitor.
2. USB keyboard into one of the USB-A sockets.
3. Ethernet cable to your network.
4. **Now** plug the 27 W power supply into the IO Board's USB-C socket.

You should see boot text on the monitor within a few seconds, ending at a login prompt. Log in with the username and password you set in Step 1.5.

**Step 2.2 — Find its network address and finish from your PC.**

At the CM5's prompt, type:

```bash
hostname -I
```

Write down the address it prints (something like `192.168.1.50` — yours will be different). From your Windows PC you can now open a terminal and connect with `ssh yourusername@192.168.1.50`, substituting your own username and the address you just wrote down. Everything from here can be done over that connection, and you can unplug the monitor and keyboard if you like.

**Step 2.3 — Update and install what the test needs.**

```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y build-essential libfftw3-dev git stress-ng raspi-utils
sudo reboot
```

That installs the compiler, the fast Fourier transform (FFT) library the test uses, a load generator for Part 6, and the Raspberry Pi utilities that report chip temperature.

**Step 2.4 — If you have the active cooler, turn it on and pin it to full speed.**

Raspberry Pi OS drives a fan on the IO Board's four-pin header natively — no program needs writing. Add these lines to `/boot/firmware/config.txt` (`sudo nano /boot/firmware/config.txt`), then reboot:

```
dtparam=cooling_fan=on
dtparam=fan_temp0=30000
dtparam=fan_temp0_speed=255
```

The first line enables automatic fan control. The next two deliberately set the lowest trip point to 30 °C at full PWM, which in practice means **the fan runs flat out the entire time**.

That is intentional and specific to this test. Normally you would want a gentle curve, but here a fan ramping up and down is one more variable changing during a 24-hour measurement whose whole purpose is to isolate scheduler jitter. Running it wide open removes both the thermal risk and the variability at once. Bench noise does not matter; deadlines do. (Remember to take these two tuning lines back out afterward — they are a test setting, not a radio setting.)

If you are running on the passive cooler with an external fan pointed at it instead, skip this step — an always-on desk fan achieves the same thing.

**Step 2.4b — Confirm you have four cores and check the starting temperature.**

After it reboots, log back in and run:

```bash
nproc
vcgencmd measure_temp
vcgencmd get_throttled
```

You should see `4`, a temperature (idle is typically in the 40s Celsius), and `throttled=0x0`. **`0x0` means it has never overheated or been starved of power.** Anything else, stop and read Troubleshooting before going further.

## Part 3 — Reserve two processor cores

The radio's real-time work must not share a core with the operating system. This step hands cores 2 and 3 to us and leaves cores 0 and 1 for Linux.

**Step 3.1 — Edit the boot command line.**

```bash
sudo nano /boot/firmware/cmdline.txt
```

*(On older Raspberry Pi OS versions this file is at `/boot/cmdline.txt` instead. If the path above does not exist, try that one.)*

> **CAUTION:** This file must remain **one single line**. Do not press Enter anywhere in it. A stray line break will stop the board from booting.

Move to the very end of the existing line, add one space, then add exactly:

```
isolcpus=2,3 nohz_full=2,3 rcu_nocbs=2,3
```

Save with **Ctrl+O**, then **Enter**, then exit with **Ctrl+X**.

What those three do, in plain terms: `isolcpus` keeps ordinary programs off cores 2 and 3; `nohz_full` stops the kernel's periodic timer tick from interrupting them; `rcu_nocbs` moves some kernel housekeeping off them too.

**Step 3.2 — Reboot and confirm it took effect.**

```bash
sudo reboot
```

Log back in and check:

```bash
cat /proc/cmdline
```

You should see your `isolcpus=2,3` text in the output. If it is missing, the edit did not save — repeat Step 3.1.

## Part 4 — Build the test program

The program and its helper scripts are in this repository at `software/spike/`. Copy that folder onto the CM5 (a USB stick, `scp`, or `git clone` all work), then:

```bash
cd software/spike
gcc -O2 -march=native -o block_jitter block_jitter.c -lfftw3f -lm
chmod +x stage-a-setup.sh stage-a-monitor.sh
```

It should compile with no errors and no warnings. If it complains it cannot find `fftw3.h`, the library did not install — repeat Step 2.3.

**Step 4.1 — Run the setup script.**

```bash
sudo ./stage-a-setup.sh
```

This moves interrupt handling off the isolated cores, sets the processor to full speed, and prints the current temperature and throttle state. **Re-run this after every reboot** — its effects are not permanent by design, so a reboot always returns the machine to a known state.

**Step 4.2 — Calibrate the workload to match the real radio.**

The real DSP chain uses about **1.1 milliseconds** of each block. Tune the test to match, so it represents real conditions rather than an arbitrary load. Run a two-minute trial:

```bash
sudo ./block_jitter --seconds 120 --cpu 3 --work 2
```

Look at the **p50** line in the output — with the machine otherwise idle, that is essentially pure compute time.

- If p50 is well under 1.1 ms, raise `--work` (try 3, then 4) and run again.
- If p50 is well over 1.1 ms, lower it.

Land it close to 1.1 ms, then **write down the `--work` number you settled on** — you will use it for the real run, and it belongs in the build log.

## Part 5 — The 30-minute sanity run

Do not start a 24-hour run before proving the harness works.

```bash
sudo ./block_jitter --seconds 1800 --cpu 3 --work N --out sanity30m.csv
```

Replace `N` with the number you settled on in Step 4.2.

You are checking three things:

1. It runs to completion and prints a verdict.
2. Progress lines appear every five minutes.
3. p99.9 is comfortably under 5 milliseconds.

If p99.9 already fails here with an idle machine, do not proceed to the 24-hour run — go to "If the gate fails" below, because something is wrong with the setup rather than with the architecture.

## Part 6 — The 24-hour gate run

**Step 6.1 — Start the temperature log first, in its own terminal.**

```bash
./stage-a-monitor.sh thermal-24h.csv
```

Leave that running. It records temperature and throttle state every 30 seconds and shouts immediately if throttling ever engages.

**Step 6.2 — Start realistic background load, in a second terminal.**

A test on a perfectly idle machine flatters the result. The finished radio will be running a user interface, a network stack, logging, and CAT control at the same time as the DSP. Stand in for that, on the housekeeping cores only:

```bash
taskset -c 0,1 stress-ng --cpu 2 --io 2 --vm 1 --vm-bytes 256M --timeout 24h &
```

The `taskset -c 0,1` part is important: it confines the load to cores 0 and 1, exactly where the real system's non-real-time work will live. If core isolation is working, this load should barely affect our result — and if it does affect it, that is a genuine finding, not a spoiled test.

**Step 6.3 — Start the gate run, in a third terminal.**

```bash
sudo ./block_jitter --seconds 86400 --cpu 3 --work N --out gate24h.csv | tee gate24h.txt
```

Again, replace `N` with your calibrated number. The `tee` part saves the final report to a file as well as showing it on screen.

**Step 6.4 — Leave it alone for 24 hours.**

Do not use the machine for anything else. Check on it occasionally through the progress lines. If your connection drops, the test keeps running — but consider starting it inside `screen` or `tmux` so you can reattach:

```bash
sudo apt install -y tmux
tmux new -s gate
# start the run inside, then press Ctrl+B then D to detach
# reattach later with: tmux attach -t gate
```

## Part 7 — Read the result and record it

When it finishes you get a report like this:

```
=========== Kestrel Stage A — Phase 0 jitter gate ===========
blocks completed : 8100000
block period     : 10.6667 ms
p50              : 1.104 ms
p99              : 1.402 ms
p99.9            : 2.310 ms   <-- the gate number
p99.99           : 3.980 ms
worst            : 7.220 ms (block 4192277)
blocks >= 5 ms   : 3 (0.000037%)
------------------------------------------------------------
VERDICT: PASS — p99.9 is under the 5 ms gate.
============================================================
```

**Before trusting any verdict, check the thermal log:**

```bash
tail -n +2 thermal-24h.csv | grep -v ",0x0," | head
```

The first part of that command skips the column headings, so only real readings are checked. If it prints nothing, the machine never throttled and the result is real. If it prints lines, the processor slowed itself down during the run and **the result is invalid** — fix the cooling and run it again.

**Then record it.** Per the project's standing rules, this goes in three places, in the same session:

1. **`docs/internal/build-log.md`** — a full entry with the p50/p99/p99.9/max numbers, the `--work` value used, whether background load was running, the thermal result, and the verdict.
2. **`docs/internal/design/decision-audit.md`** — item 12 ("Interface B numbers") can move off PROPOSED for anything this run actually measured.
3. **Open items** — close item 26.

Keep `gate24h.csv`, `gate24h.txt`, and `thermal-24h.csv`. They are the evidence.

## Troubleshooting

**rpiboot does not see the board.**
- The USB-C cable may be charge-only. Try a different cable — this is by far the most common cause.
- Confirm the jumper really is on J2 pins **1 and 2**, and that you counted from the right end.
- Try J2 pins **9 and 10** (`USBOTG`) fitted as well as pins 1–2. The pin identities are confirmed from the vendor schematic, but the exact jumper combination the CM5 firmware expects is Raspberry Pi's to document — check their CM5 IO Board documentation if the first attempt fails.
- Try a different USB port on the PC, preferably one directly on the machine rather than through a hub.

**The board does nothing when I connect the power supply.**
- Is the jumper still on J2 pins 1–2 from Part 1? Remove it.
- Confirm the power supply is in the IO Board's USB-C socket and is the 27 W unit.

**`isolcpus` does not show up in `/proc/cmdline`.**
- The edit did not save, or was made to the wrong file. Check both `/boot/firmware/cmdline.txt` and `/boot/cmdline.txt`.
- Confirm the file is still a single line with no line breaks.

**`sched_setscheduler` fails.**
- You forgot `sudo`. Real-time priority requires it.

**`throttled` reports something other than `0x0`.**
Read the value bit by bit — the common ones are under-voltage (the power supply is inadequate or the cable is poor) and over-temperature (cooling). Fix the cause and re-run; do not accept a throttled result.

**Temperature climbs past about 80 °C.**
The passive cooler is not keeping up. Add airflow and restart the run.

## If the gate fails

A failure is a real result, not a disaster — it is exactly what this test exists to find, and finding it now is the entire point of running it before the boards are committed. Work through these in order before concluding the architecture is wrong:

1. **Check the thermal log first.** A throttled run is not a failed gate; it is an invalid one.
2. **Confirm core isolation actually worked** (`cat /proc/cmdline`, and re-run `stage-a-setup.sh`). An un-isolated core will fail this test easily.
3. **Re-run without the background load** from Step 6.2. If it passes idle but fails loaded, the problem is contention, and the fix is in how work is distributed across cores — a software architecture question, not a board question.
4. **Try the other isolated core** (`--cpu 2`).
5. **Look at where the outliers cluster** in `gate24h.csv`. A handful of very large outliers points to a specific event (a housekeeping task, a network storm); a broadly smeared distribution points at something structural.

Only after all five does the finding escalate to the architecture. Even then, the options are graded rather than catastrophic: a larger block size buys proportionally more headroom (the block size is a runtime value by design, never a compile-time constant); a real-time kernel (`PREEMPT_RT`) is a well-trodden path; and moving more work to the RP2350 is the project's existing escape hatch. The decision audit's standing rule applies — a review that changes a decision is a success, not an embarrassment.

## What this test deliberately does not cover

Being explicit, so no one later mistakes a pass here for more than it is:

- **Not DSP correctness.** No golden-vector comparison. That is Stage E.
- **Not real audio input or output.** No codec, no I²S, no converters.
- **Not the SPI link between the CM5 and the RP2350.** Interface B's 62.5 MHz figure still needs its own bench measurement.
- **Not the graphical user interface.** The real Qt interface will add load this synthetic stand-in only approximates.
- **Not thermal behavior inside the finished enclosure**, which will be hotter and differently ventilated than a board on a bench.

A pass means the architecture's central assumption survives its first real contact with measurement. That is worth a great deal, and it is not the same as "the radio works."
