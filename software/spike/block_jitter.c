/* block_jitter.c — Kestrel Stage A: the Phase 0 jitter gate.
 *
 * WHAT THIS IS
 *   A deliberately small stand-in for the radio's real-time audio thread.
 *   It wakes on the same cadence the real radio will use — every 10.667 ms,
 *   which is 2048 samples at 192 kHz — does a representative block of DSP
 *   work, and records how long the whole thing took, measured from the
 *   moment the block was SUPPOSED to start.
 *
 *   That last part is the point. The number recorded is scheduler delay
 *   PLUS compute time, because a block that starts 6 ms late and computes
 *   in 1 ms has still missed its deadline just as badly as one that starts
 *   on time and computes for 7 ms.
 *
 * THE GATE (from kestrel-strategy.md, and CLAUDE.md's Rule #1 work order)
 *   p99.9 of block time < 5 ms over 24 hours, or the architecture goes back
 *   to the drawing board before any board is committed.
 *
 * WHAT THIS IS NOT
 *   Not the real DSP chain, and not a correctness test. It has no real
 *   audio input and produces no audio output. Porting Phoenix's actual
 *   receive chain and checking it against the golden vectors is Stage E
 *   work. This program answers exactly one question: can Linux on this
 *   hardware hold the deadline?
 *
 * BUILD
 *   gcc -O2 -march=native -o block_jitter block_jitter.c -lfftw3f -lm
 *
 * RUN (see docs/internal/reference/stage-a-instructions.md)
 *   sudo ./block_jitter --seconds 86400 --cpu 3 --out gate24h.csv
 */

#define _GNU_SOURCE
#include <errno.h>
#include <fftw3.h>
#include <math.h>
#include <sched.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

/* ---- the radio's real numbers -------------------------------------- */
#define SR         192000                 /* sample rate, Hz            */
#define NBLK       2048                   /* samples per block          */
#define PERIOD_NS  ((int64_t)NBLK * 1000000000LL / SR)   /* 10,666,666 ns */

/* ---- test shape ------------------------------------------------------ */
#define NTAPS      256                    /* FIR length                 */
#define HIST_BINS  4000                   /* 10 us per bin => 0..40 ms  */
#define BIN_NS     10000

/* Gate threshold, nanoseconds. */
#define GATE_NS    5000000LL              /* 5 ms                        */

static volatile sig_atomic_t g_stop = 0;
static void on_signal(int s) { (void)s; g_stop = 1; }

static uint64_t g_hist[HIST_BINS + 1];    /* last bin is the overflow bin */
static volatile float g_sink;             /* keeps the optimizer honest   */

/* DSP working set */
static fftwf_complex *X, *Y, *H;
static float *fir_taps, *outbuf;
static float *pressure;                   /* stands in for the real chain's
                                             larger memory footprint      */
static size_t pressure_floats;
static int    work_reps = 2;

static fftwf_plan p_fwd, p_inv;

static inline int64_t ts_ns(const struct timespec *t) {
    return (int64_t)t->tv_sec * 1000000000LL + t->tv_nsec;
}
static inline void ns_ts(int64_t ns, struct timespec *t) {
    t->tv_sec  = (time_t)(ns / 1000000000LL);
    t->tv_nsec = (long)  (ns % 1000000000LL);
}

/* One block of representative work: synthesize input, FFT, frequency-domain
 * filter, inverse FFT, FIR, and an RMS scan — the same *shape* of work the
 * real receive chain does, without being the real chain. */
static void dsp_block(float phase, uint64_t n)
{
    for (int i = 0; i < NBLK; i++) {
        float t = (float)i;
        X[i][0] = sinf(0.10f * t + phase) + 0.5f * sinf(0.31f * t);
        X[i][1] = cosf(0.10f * t + phase) + 0.5f * cosf(0.31f * t);
    }

    fftwf_execute(p_fwd);                 /* X -> Y */

    for (int i = 0; i < NBLK; i++) {      /* convolution filter */
        float re = Y[i][0] * H[i][0] - Y[i][1] * H[i][1];
        float im = Y[i][0] * H[i][1] + Y[i][1] * H[i][0];
        Y[i][0] = re;
        Y[i][1] = im;
    }

    fftwf_execute(p_inv);                 /* Y -> X */

    float acc = 0.0f;
    for (int r = 0; r < work_reps; r++) {
        for (int i = 0; i < NBLK; i++) {
            float s = 0.0f;
            for (int k = 0; k < NTAPS; k++)
                s += fir_taps[k] * X[(i + k) & (NBLK - 1)][0];
            outbuf[i] = s;
            acc += s * s;
        }
    }

    /* Touch a slice of the larger buffer so the test carries a memory
     * footprint closer to the real chain's, rather than living entirely
     * in L1/L2 and hiding cache and memory-controller stalls. */
    if (pressure_floats) {
        size_t stride = pressure_floats / 64;
        if (stride == 0) stride = 1;
        size_t base = (size_t)(n * 997) % pressure_floats;
        for (size_t i = 0; i < pressure_floats; i += stride) {
            size_t idx = (base + i) % pressure_floats;
            pressure[idx] = pressure[idx] * 1.000001f + 1.0f;
            acc += pressure[idx];
        }
    }

    g_sink = acc;
}

static int64_t percentile(uint64_t total, double p)
{
    if (total == 0) return 0;
    uint64_t want = (uint64_t)((double)total * p);
    if (want == 0) want = 1;
    uint64_t seen = 0;
    for (int i = 0; i <= HIST_BINS; i++) {
        seen += g_hist[i];
        if (seen >= want) return (int64_t)i * BIN_NS;
    }
    return (int64_t)HIST_BINS * BIN_NS;
}

static void usage(const char *me)
{
    fprintf(stderr,
        "usage: %s [options]\n"
        "  --seconds N    how long to run        (default 86400 = 24 h)\n"
        "  --cpu N        which core to pin to   (default 3)\n"
        "  --prio N       SCHED_FIFO priority    (default 80)\n"
        "  --work N       FIR repeats per block  (default 2)\n"
        "  --pressure MB  working-set size in MB (default 8)\n"
        "  --out FILE     write histogram CSV to FILE\n", me);
}

int main(int argc, char **argv)
{
    long   secs        = 24 * 3600;
    int    cpu         = 3;
    int    prio        = 80;
    int    pressure_mb = 8;
    const char *outpath = NULL;

    for (int i = 1; i < argc; i++) {
        if      (!strcmp(argv[i], "--seconds")  && i + 1 < argc) secs        = atol(argv[++i]);
        else if (!strcmp(argv[i], "--cpu")      && i + 1 < argc) cpu         = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--prio")     && i + 1 < argc) prio        = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--work")     && i + 1 < argc) work_reps   = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--pressure") && i + 1 < argc) pressure_mb = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--out")      && i + 1 < argc) outpath     = argv[++i];
        else { usage(argv[0]); return 2; }
    }

    signal(SIGINT,  on_signal);
    signal(SIGTERM, on_signal);

    /* Allocate first. FFTW_MEASURE scribbles on its buffers while planning,
     * so plans are created BEFORE the filter kernel and taps are filled in. */
    X = fftwf_alloc_complex(NBLK);
    Y = fftwf_alloc_complex(NBLK);
    H = fftwf_alloc_complex(NBLK);
    fir_taps = fftwf_alloc_real(NTAPS);
    outbuf   = fftwf_alloc_real(NBLK);
    if (!X || !Y || !H || !fir_taps || !outbuf) {
        fprintf(stderr, "allocation failed\n");
        return 1;
    }

    pressure_floats = (size_t)pressure_mb * 1024 * 1024 / sizeof(float);
    pressure = pressure_floats ? calloc(pressure_floats, sizeof(float)) : NULL;
    if (pressure_floats && !pressure) {
        fprintf(stderr, "pressure buffer allocation failed\n");
        return 1;
    }

    fprintf(stderr, "planning FFTs (this takes a few seconds)...\n");
    p_fwd = fftwf_plan_dft_1d(NBLK, X, Y, FFTW_FORWARD,  FFTW_MEASURE);
    p_inv = fftwf_plan_dft_1d(NBLK, Y, X, FFTW_BACKWARD, FFTW_MEASURE);
    if (!p_fwd || !p_inv) {
        fprintf(stderr, "FFTW planning failed\n");
        return 1;
    }

    for (int i = 0; i < NTAPS; i++)
        fir_taps[i] = 1.0f / (float)NTAPS;
    for (int i = 0; i < NBLK; i++) {      /* a gentle low-pass-ish kernel */
        float g = (i < NBLK / 4 || i > 3 * NBLK / 4) ? 1.0f : 0.05f;
        H[i][0] = g;
        H[i][1] = 0.0f;
    }

    /* Lock every page down so a page fault can never show up as jitter. */
    if (mlockall(MCL_CURRENT | MCL_FUTURE) != 0)
        perror("mlockall (continuing, but results will be less trustworthy)");

    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(cpu, &set);
    if (sched_setaffinity(0, sizeof(set), &set) != 0)
        perror("sched_setaffinity (continuing on an unpinned core)");

    struct sched_param sp;
    memset(&sp, 0, sizeof(sp));
    sp.sched_priority = prio;
    if (sched_setscheduler(0, SCHED_FIFO, &sp) != 0)
        perror("sched_setscheduler (are you running under sudo?)");

    /* Warm up: touch every page and let the caches settle. Not measured. */
    fprintf(stderr, "warming up...\n");
    for (int i = 0; i < 200; i++)
        dsp_block(0.001f * (float)i, (uint64_t)i);

    uint64_t nblocks = (uint64_t)(((double)secs * 1e9) / (double)PERIOD_NS);
    fprintf(stderr,
        "running: %ld s, %llu blocks, period %lld ns, cpu %d, prio %d, "
        "work %d, pressure %d MB\n",
        secs, (unsigned long long)nblocks, (long long)PERIOD_NS,
        cpu, prio, work_reps, pressure_mb);
    fprintf(stderr, "gate: p99.9 block time must be under %lld ms\n\n",
            (long long)(GATE_NS / 1000000));

    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    int64_t t0 = ts_ns(&now);

    int64_t  worst = 0;
    uint64_t worst_at = 0, over_gate = 0, done_blocks = 0;
    int64_t  next_report = t0 + 300LL * 1000000000LL;   /* every 5 minutes */

    for (uint64_t n = 0; n < nblocks && !g_stop; n++) {
        int64_t target = t0 + (int64_t)(n + 1) * PERIOD_NS;
        struct timespec ts;
        ns_ts(target, &ts);
        while (clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, NULL) == EINTR)
            ;

        dsp_block(0.0001f * (float)n, n);

        clock_gettime(CLOCK_MONOTONIC, &now);
        int64_t block_ns = ts_ns(&now) - target;
        if (block_ns < 0) block_ns = 0;

        int bin = (int)(block_ns / BIN_NS);
        if (bin > HIST_BINS) bin = HIST_BINS;
        g_hist[bin]++;
        done_blocks++;

        if (block_ns > worst) { worst = block_ns; worst_at = n; }
        if (block_ns >= GATE_NS) over_gate++;

        if (ts_ns(&now) >= next_report) {
            next_report += 300LL * 1000000000LL;
            fprintf(stderr,
                "  %6.2f h  blocks=%llu  p99.9=%.3f ms  max=%.3f ms  over=%llu\n",
                (double)(ts_ns(&now) - t0) / 3.6e12,
                (unsigned long long)done_blocks,
                percentile(done_blocks, 0.999) / 1e6,
                worst / 1e6,
                (unsigned long long)over_gate);
        }
    }

    int64_t p50  = percentile(done_blocks, 0.50);
    int64_t p99  = percentile(done_blocks, 0.99);
    int64_t p999 = percentile(done_blocks, 0.999);
    int64_t p9999= percentile(done_blocks, 0.9999);

    printf("\n=========== Kestrel Stage A — Phase 0 jitter gate ===========\n");
    printf("blocks completed : %llu\n", (unsigned long long)done_blocks);
    printf("block period     : %.4f ms\n", (double)PERIOD_NS / 1e6);
    printf("p50              : %.3f ms\n", p50   / 1e6);
    printf("p99              : %.3f ms\n", p99   / 1e6);
    printf("p99.9            : %.3f ms   <-- the gate number\n", p999  / 1e6);
    printf("p99.99           : %.3f ms\n", p9999 / 1e6);
    printf("worst            : %.3f ms (block %llu)\n",
           worst / 1e6, (unsigned long long)worst_at);
    printf("blocks >= %lld ms  : %llu (%.6f%%)\n",
           (long long)(GATE_NS / 1000000), (unsigned long long)over_gate,
           done_blocks ? 100.0 * (double)over_gate / (double)done_blocks : 0.0);
    printf("------------------------------------------------------------\n");
    if (p999 < GATE_NS)
        printf("VERDICT: PASS — p99.9 is under the %lld ms gate.\n",
               (long long)(GATE_NS / 1000000));
    else
        printf("VERDICT: FAIL — p99.9 is at or over the %lld ms gate.\n",
               (long long)(GATE_NS / 1000000));
    printf("============================================================\n");
    if (g_stop)
        printf("NOTE: run was interrupted early; a short run is not the gate.\n");

    if (outpath) {
        FILE *f = fopen(outpath, "w");
        if (f) {
            fprintf(f, "bin_low_us,bin_high_us,count\n");
            for (int i = 0; i <= HIST_BINS; i++)
                if (g_hist[i])
                    fprintf(f, "%d,%d,%llu\n",
                            i * (BIN_NS / 1000),
                            (i + 1) * (BIN_NS / 1000),
                            (unsigned long long)g_hist[i]);
            fclose(f);
            printf("histogram written to %s\n", outpath);
        } else {
            perror("could not write histogram");
        }
    }

    return (p999 < GATE_NS) ? 0 : 1;
}
