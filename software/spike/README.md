# Stage A spike — the Phase 0 jitter gate

Throwaway diagnostic code, deliberately **not** part of the radio application.
It exists to answer one question before any board is committed to fabrication:

> Can Linux on the CM5 reliably finish a block of DSP work before its deadline?

**The gate:** p99.9 block time < 5 ms over 24 hours, at the radio's real cadence
of 2048 samples at 192 kHz (10.667 ms per block).

| File | What it is |
|---|---|
| `block_jitter.c` | The test. Stands in for the radio's audio thread. |
| `stage-a-setup.sh` | Run after every reboot: moves interrupts off the isolated cores, reports thermal state. |
| `stage-a-monitor.sh` | Run alongside the gate: logs temperature and throttling. |

**Full step-by-step procedure:** `docs/internal/reference/stage-a-instructions.md`

Build:

```bash
gcc -O2 -march=native -o block_jitter block_jitter.c -lfftw3f -lm
```

This is not the DSP chain and not a correctness test — porting Phoenix's real
receive chain and checking it against the golden vectors is Stage E work.
