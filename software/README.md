# Software — the C++ radio application

C++20, CMake, running on Linux (`linux-arm64`) on the CM5. **Not written yet.**
This is a **port of Phoenix** to a bigger processor, not a rewrite — see
`docs/internal/design/kestrel-strategy.md`, Chapter 3, for why.

## Planned tree

```
software/
├─ CMakeLists.txt
├─ core/        # types, band plan, events, RadioConfig
├─ statemachines/  # StateSmith output - same .drawio sources as Phoenix
├─ dsp/         # kernels ported from Phoenix; FFTW3f for the FFT
├─ hal/         # abstract interfaces: IRfBoard, IBpfBoard, ILpfBoard,
│               #   ICodec, IFrontPanel, IPaController
├─ hal_hw/      # real implementations: SPI/I2C, RP2350 link protocol
├─ hal_sim/     # simulated implementations + synthetic I/Q sources
├─ cat/         # Kenwood TS-480 emulation - ported from Phoenix
├─ storage/     # nlohmann/json persistence
├─ ui/          # Qt 6 / QML, custom GL waterfall; runs on Windows too
├─ app/         # composition root, RT thread setup
└─ tests/       # GoogleTest - Phoenix's suite, ported
```

## What ports from Phoenix, verified against its tree

| Phoenix asset | Status |
|---|---|
| DSP chain (~4,700 lines, `DSP*.cpp`) | Ports — already compiles on x86 via `code/test/arm_functions.c` shims; CMSIS-DSP NEON keeps the `arm_*` API on the A76 |
| `CAT.cpp` (862 lines) + 133 tests | Near-verbatim |
| State machines | Same generated files |
| 657 GoogleTest cases | Port with the code they test |
| SDL simulator (1,800 lines) | Seeds `hal_sim` + desktop app |
| Golden I/Q vectors (~550 KB) | Copied as binary assets |

## Rules for anything in the audio path

The DSP thread gets **10.67 ms per 2048-sample block at 192 kHz**.

1. **No allocation in steady state.** Pre-allocated buffers, no `new` below
   the UI layer. Enforced by review and by sanitizers in CI.
2. **ASan/UBSan run on every push.** The Teensy shipped a DMAMEM NaN bug
   because it had no MMU and no sanitizers; on Linux we have both, and they
   stay on in CI forever. `-Wall -Wextra -Werror`.
3. **Pin and isolate.** `isolcpus`/`nohz_full`, `SCHED_FIFO` priority 80,
   `mlockall`, IRQ affinity off the DSP core.
4. **Profile before hand-vectorizing.** CMSIS-DSP NEON first; intrinsics only
   where measurement says the budget needs them.
5. **Per-kernel budgets in CI** via Google Benchmark, so the block budget is
   enforced kernel-by-kernel.

## Portability constraints (QRP variant on the roadmap)

- Sample rate is a runtime value, never a `const` — filter tables and block
  sizes computed at startup.
- Do not assume four cores; affinity and thread counts come from config.
- Nothing above `hal/` may know which SoC or which front end is present.

## First task

The de-risking spike: build Phoenix's receive chain for `linux-arm64` on a
Pi 5, feed it the golden vectors from
`C:\Dev\Phoenix\code\test\mock_I_data_IQcorrected.c`, confirm matching output,
then run 24 hours under `SCHED_FIFO` + `isolcpus` and plot block-time
percentiles. **Gate: p99.9 < 5 ms.** Phoenix's code already compiling on
desktop makes this mostly a build-system exercise — which is the point: the
spike now measures Linux, not the language.
